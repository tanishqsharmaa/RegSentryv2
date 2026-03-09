"""
RegSentry — Recipients API
Manage email notification recipients.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, EmailStr

from app.core.dependencies import get_current_user, get_current_tenant_id
from app.db.database import get_db
from app.db.models import Recipient, Document, User, AuditLog, recipient_document

router = APIRouter(prefix="/api/recipients", tags=["Recipients"])


class RecipientCreate(BaseModel):
    email: EmailStr
    name: str | None = None
    document_ids: list[int] = []


class RecipientUpdate(BaseModel):
    name: str | None = None
    is_active: bool | None = None
    document_ids: list[int] | None = None


class RecipientOut(BaseModel):
    id: int
    email: str
    name: str | None
    is_active: bool
    document_ids: list[int]
    created_at: str


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=RecipientOut)
async def create_recipient(
    body: RecipientCreate,
    db: AsyncSession = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
):
    recipient = Recipient(
        tenant_id=tenant_id,
        email=body.email,
        name=body.name,
    )
    db.add(recipient)
    await db.flush()

    # Link to documents
    if body.document_ids:
        doc_result = await db.execute(
            select(Document).where(
                Document.id.in_(body.document_ids),
                Document.tenant_id == tenant_id,
            )
        )
        docs = doc_result.scalars().all()
        recipient.documents = list(docs)

    db.add(AuditLog(
        tenant_id=tenant_id, user_id=current_user.id,
        action="recipient.create", entity_type="recipient",
        details={"email": body.email},
    ))
    await db.commit()
    await db.refresh(recipient)

    return RecipientOut(
        id=recipient.id, email=recipient.email, name=recipient.name,
        is_active=recipient.is_active,
        document_ids=[d.id for d in recipient.documents] if recipient.documents else [],
        created_at=recipient.created_at.isoformat(),
    )


@router.get("/", response_model=list[RecipientOut])
async def list_recipients(
    db: AsyncSession = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
):
    result = await db.execute(
        select(Recipient).where(Recipient.tenant_id == tenant_id).order_by(Recipient.created_at.desc())
    )
    recipients = result.scalars().all()

    response = []
    for r in recipients:
        # Load linked document IDs
        doc_result = await db.execute(
            select(recipient_document.c.document_id).where(
                recipient_document.c.recipient_id == r.id
            )
        )
        doc_ids = [row[0] for row in doc_result.fetchall()]

        response.append(RecipientOut(
            id=r.id, email=r.email, name=r.name, is_active=r.is_active,
            document_ids=doc_ids, created_at=r.created_at.isoformat(),
        ))
    return response


@router.patch("/{recipient_id}", response_model=RecipientOut)
async def update_recipient(
    recipient_id: int,
    body: RecipientUpdate,
    db: AsyncSession = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Recipient).where(Recipient.id == recipient_id, Recipient.tenant_id == tenant_id)
    )
    recipient = result.scalar_one_or_none()
    if not recipient:
        raise HTTPException(status_code=404, detail="Recipient not found")

    if body.name is not None:
        recipient.name = body.name
    if body.is_active is not None:
        recipient.is_active = body.is_active
    if body.document_ids is not None:
        doc_result = await db.execute(
            select(Document).where(
                Document.id.in_(body.document_ids), Document.tenant_id == tenant_id
            )
        )
        recipient.documents = list(doc_result.scalars().all())

    db.add(AuditLog(
        tenant_id=tenant_id, user_id=current_user.id,
        action="recipient.update", entity_type="recipient", entity_id=recipient.id,
    ))
    await db.commit()
    await db.refresh(recipient)

    doc_result = await db.execute(
        select(recipient_document.c.document_id).where(recipient_document.c.recipient_id == recipient.id)
    )
    doc_ids = [row[0] for row in doc_result.fetchall()]

    return RecipientOut(
        id=recipient.id, email=recipient.email, name=recipient.name,
        is_active=recipient.is_active, document_ids=doc_ids,
        created_at=recipient.created_at.isoformat(),
    )


@router.delete("/{recipient_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_recipient(
    recipient_id: int,
    db: AsyncSession = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Recipient).where(Recipient.id == recipient_id, Recipient.tenant_id == tenant_id)
    )
    recipient = result.scalar_one_or_none()
    if not recipient:
        raise HTTPException(status_code=404, detail="Recipient not found")

    await db.delete(recipient)
    db.add(AuditLog(
        tenant_id=tenant_id, user_id=current_user.id,
        action="recipient.delete", entity_type="recipient", entity_id=recipient_id,
    ))
    await db.commit()
