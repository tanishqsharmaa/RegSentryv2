"""
RegSentry — Document API
Upload, list, view, and manage regulatory documents.
"""
import os
import tempfile
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel

from app.core.dependencies import get_current_user, get_current_tenant_id
from app.db.database import get_db
from app.db.models import (
    Document, DocumentVersion, Change, User, AuditLog,
    ChangeClassification, Severity
)
from app.services.ingestion import parse_document
from app.services.segmentation import segment_clauses
from app.services.versioning import create_version_and_detect_changes

router = APIRouter(prefix="/api/documents", tags=["Documents"])


# ─── Schemas ───────────────────────────────────────────

class DocumentOut(BaseModel):
    id: int
    name: str
    description: str | None
    doc_type: str
    source_url: str | None
    is_archived: bool
    version_count: int
    latest_version: int | None
    created_at: str
    updated_at: str


class DocumentDetailOut(BaseModel):
    id: int
    name: str
    description: str | None
    doc_type: str
    source_url: str | None
    is_archived: bool
    versions: list[dict]
    changes: list[dict]
    created_at: str


class VersionOut(BaseModel):
    id: int
    version_num: int
    file_name: str | None
    file_size: int | None
    page_count: int | None
    clause_count: int
    uploaded_at: str


# ─── Endpoints ─────────────────────────────────────────

@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    name: str = Form(None),
    description: str = Form(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    tenant_id: int = Depends(get_current_tenant_id),
):
    """Upload a new document or a new version of an existing document."""
    # Validate file type
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in (".pdf", ".docx"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF and DOCX files are supported",
        )

    doc_type = ext.replace(".", "")
    doc_name = name or file.filename or "Untitled Document"

    # Read file content
    content = await file.read()

    # Save to temp file for parsing
    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
        tmp.write(content)
        tmp_path = tmp.name

    try:
        # Parse document
        raw_text, page_count = parse_document(tmp_path, doc_type)

        # Segment into clauses
        clauses = segment_clauses(raw_text)

        # Check if document with same name already exists for this tenant
        existing = await db.execute(
            select(Document).where(
                Document.tenant_id == tenant_id,
                Document.name == doc_name,
                Document.is_archived == False,
            )
        )
        document = existing.scalar_one_or_none()

        if document is None:
            # Create new document
            document = Document(
                tenant_id=tenant_id,
                name=doc_name,
                description=description,
                doc_type=doc_type,
            )
            db.add(document)
            await db.flush()

        # Create version and detect changes
        result = await create_version_and_detect_changes(
            db=db,
            document=document,
            raw_text=raw_text,
            clauses=clauses,
            file_name=file.filename,
            file_size=len(content),
            page_count=page_count,
            tenant_id=tenant_id,
        )

        # Audit log
        db.add(AuditLog(
            tenant_id=tenant_id,
            user_id=current_user.id,
            action="document.upload",
            entity_type="document",
            entity_id=document.id,
            details={"file_name": file.filename, "version": result["version_num"]},
        ))

        await db.commit()
    finally:
        os.unlink(tmp_path)

    return result


@router.get("/", response_model=list[DocumentOut])
async def list_documents(
    db: AsyncSession = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    archived: bool = False,
):
    """List all documents for the current tenant."""
    result = await db.execute(
        select(Document).where(
            Document.tenant_id == tenant_id,
            Document.is_archived == archived,
        ).order_by(Document.updated_at.desc())
    )
    documents = result.scalars().all()

    response = []
    for doc in documents:
        # Count versions
        ver_result = await db.execute(
            select(func.count(DocumentVersion.id), func.max(DocumentVersion.version_num))
            .where(DocumentVersion.document_id == doc.id)
        )
        version_count, latest_version = ver_result.one()

        response.append(DocumentOut(
            id=doc.id,
            name=doc.name,
            description=doc.description,
            doc_type=doc.doc_type,
            source_url=doc.source_url,
            is_archived=doc.is_archived,
            version_count=version_count,
            latest_version=latest_version,
            created_at=doc.created_at.isoformat(),
            updated_at=doc.updated_at.isoformat(),
        ))

    return response


@router.get("/{document_id}")
async def get_document(
    document_id: int,
    db: AsyncSession = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
):
    """Get document details with versions and changes."""
    result = await db.execute(
        select(Document).where(
            Document.id == document_id,
            Document.tenant_id == tenant_id,
        )
    )
    document = result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    # Load versions
    ver_result = await db.execute(
        select(DocumentVersion)
        .where(DocumentVersion.document_id == document_id)
        .order_by(DocumentVersion.version_num.desc())
    )
    versions = ver_result.scalars().all()

    # Load changes
    change_result = await db.execute(
        select(Change)
        .where(Change.document_id == document_id)
        .order_by(Change.detected_at.desc())
    )
    changes = change_result.scalars().all()

    return {
        "id": document.id,
        "name": document.name,
        "description": document.description,
        "doc_type": document.doc_type,
        "source_url": document.source_url,
        "is_archived": document.is_archived,
        "created_at": document.created_at.isoformat(),
        "versions": [
            {
                "id": v.id,
                "version_num": v.version_num,
                "file_name": v.file_name,
                "file_size": v.file_size,
                "page_count": v.page_count,
                "clause_count": len(v.clauses_json) if v.clauses_json else 0,
                "uploaded_at": v.uploaded_at.isoformat(),
            }
            for v in versions
        ],
        "changes": [
            {
                "id": c.id,
                "from_version": c.from_version_id,
                "to_version": c.to_version_id,
                "classification": c.classification.value,
                "severity": c.severity.value,
                "summary": c.summary,
                "total_clauses_changed": c.total_clauses_changed,
                "material_changes_count": c.material_changes_count,
                "cosmetic_changes_count": c.cosmetic_changes_count,
                "detected_at": c.detected_at.isoformat(),
                "reviewed": c.reviewed,
            }
            for c in changes
        ],
    }


@router.patch("/{document_id}/archive")
async def archive_document(
    document_id: int,
    db: AsyncSession = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
):
    """Archive/unarchive a document."""
    result = await db.execute(
        select(Document).where(Document.id == document_id, Document.tenant_id == tenant_id)
    )
    document = result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    document.is_archived = not document.is_archived
    db.add(AuditLog(
        tenant_id=tenant_id,
        user_id=current_user.id,
        action="document.archive" if document.is_archived else "document.unarchive",
        entity_type="document",
        entity_id=document.id,
    ))
    await db.commit()
    return {"status": "archived" if document.is_archived else "active"}
