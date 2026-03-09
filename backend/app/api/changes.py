"""
RegSentry — Changes API
View change history, details, and manage reviews.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from app.core.dependencies import get_current_user, get_current_tenant_id
from app.db.database import get_db
from app.db.models import Change, ChangeDetail, Document, User, AuditLog

router = APIRouter(prefix="/api/changes", tags=["Changes"])


class ChangeOut(BaseModel):
    id: int
    document_id: int
    document_name: str
    from_version_id: int
    to_version_id: int
    classification: str
    severity: str
    summary: str | None
    total_clauses_changed: int
    material_changes_count: int
    cosmetic_changes_count: int
    detected_at: str
    reviewed: bool


class ChangeDetailOut(BaseModel):
    id: int
    clause_ref: str | None
    old_text: str | None
    new_text: str | None
    change_type: str
    classification: str
    severity: str
    explanation: str | None
    similarity_score: float | None


@router.get("/", response_model=list[ChangeOut])
async def list_changes(
    db: AsyncSession = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    document_id: int | None = None,
    classification: str | None = None,
):
    """List all detected changes, optionally filtered by document or classification."""
    query = (
        select(Change, Document.name)
        .join(Document, Change.document_id == Document.id)
        .where(Document.tenant_id == tenant_id)
    )

    if document_id:
        query = query.where(Change.document_id == document_id)
    if classification:
        query = query.where(Change.classification == classification)

    query = query.order_by(Change.detected_at.desc())
    result = await db.execute(query)
    rows = result.all()

    return [
        ChangeOut(
            id=change.id,
            document_id=change.document_id,
            document_name=doc_name,
            from_version_id=change.from_version_id,
            to_version_id=change.to_version_id,
            classification=change.classification.value,
            severity=change.severity.value,
            summary=change.summary,
            total_clauses_changed=change.total_clauses_changed,
            material_changes_count=change.material_changes_count,
            cosmetic_changes_count=change.cosmetic_changes_count,
            detected_at=change.detected_at.isoformat(),
            reviewed=change.reviewed,
        )
        for change, doc_name in rows
    ]


@router.get("/{change_id}")
async def get_change_detail(
    change_id: int,
    db: AsyncSession = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
):
    """Get detailed change report with clause-level breakdown."""
    result = await db.execute(
        select(Change, Document.name)
        .join(Document, Change.document_id == Document.id)
        .where(Change.id == change_id, Document.tenant_id == tenant_id)
    )
    row = result.one_or_none()
    if not row:
        raise HTTPException(status_code=404, detail="Change not found")

    change, doc_name = row

    # Load details
    detail_result = await db.execute(
        select(ChangeDetail).where(ChangeDetail.change_id == change_id)
    )
    details = detail_result.scalars().all()

    return {
        "id": change.id,
        "document_id": change.document_id,
        "document_name": doc_name,
        "from_version_id": change.from_version_id,
        "to_version_id": change.to_version_id,
        "classification": change.classification.value,
        "severity": change.severity.value,
        "summary": change.summary,
        "total_clauses_changed": change.total_clauses_changed,
        "material_changes_count": change.material_changes_count,
        "cosmetic_changes_count": change.cosmetic_changes_count,
        "detected_at": change.detected_at.isoformat(),
        "reviewed": change.reviewed,
        "details": [
            {
                "id": d.id,
                "clause_ref": d.clause_ref,
                "old_text": d.old_text,
                "new_text": d.new_text,
                "change_type": d.change_type.value,
                "classification": d.classification.value,
                "severity": d.severity.value,
                "explanation": d.explanation,
                "similarity_score": d.similarity_score,
            }
            for d in details
        ],
    }


@router.patch("/{change_id}/review")
async def mark_reviewed(
    change_id: int,
    db: AsyncSession = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
):
    """Mark a change as reviewed."""
    result = await db.execute(
        select(Change)
        .join(Document, Change.document_id == Document.id)
        .where(Change.id == change_id, Document.tenant_id == tenant_id)
    )
    change = result.scalar_one_or_none()
    if not change:
        raise HTTPException(status_code=404, detail="Change not found")

    change.reviewed = True
    change.reviewed_by = current_user.id

    db.add(AuditLog(
        tenant_id=tenant_id, user_id=current_user.id,
        action="change.review", entity_type="change", entity_id=change.id,
    ))
    await db.commit()
    return {"status": "reviewed"}
