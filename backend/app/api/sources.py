"""
RegSentry — Sources API
Manage regulatory source URLs to monitor for changes.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from app.core.dependencies import get_current_user, get_current_tenant_id
from app.db.database import get_db
from app.db.models import Source, User, AuditLog

router = APIRouter(prefix="/api/sources", tags=["Sources"])


class SourceCreate(BaseModel):
    name: str
    url: str
    document_id: int | None = None
    poll_interval_hours: int = 24


class SourceUpdate(BaseModel):
    name: str | None = None
    url: str | None = None
    poll_interval_hours: int | None = None
    is_active: bool | None = None


class SourceOut(BaseModel):
    id: int
    name: str
    url: str
    document_id: int | None
    poll_interval_hours: int
    is_active: bool
    last_checked_at: str | None
    created_at: str


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=SourceOut)
async def create_source(
    body: SourceCreate,
    db: AsyncSession = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
):
    source = Source(
        tenant_id=tenant_id,
        name=body.name,
        url=body.url,
        document_id=body.document_id,
        poll_interval_hours=body.poll_interval_hours,
    )
    db.add(source)
    db.add(AuditLog(
        tenant_id=tenant_id, user_id=current_user.id,
        action="source.create", entity_type="source", details={"url": body.url},
    ))
    await db.commit()
    await db.refresh(source)

    return SourceOut(
        id=source.id, name=source.name, url=source.url,
        document_id=source.document_id, poll_interval_hours=source.poll_interval_hours,
        is_active=source.is_active,
        last_checked_at=source.last_checked_at.isoformat() if source.last_checked_at else None,
        created_at=source.created_at.isoformat(),
    )


@router.get("/", response_model=list[SourceOut])
async def list_sources(
    db: AsyncSession = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
):
    result = await db.execute(
        select(Source).where(Source.tenant_id == tenant_id).order_by(Source.created_at.desc())
    )
    sources = result.scalars().all()
    return [
        SourceOut(
            id=s.id, name=s.name, url=s.url, document_id=s.document_id,
            poll_interval_hours=s.poll_interval_hours, is_active=s.is_active,
            last_checked_at=s.last_checked_at.isoformat() if s.last_checked_at else None,
            created_at=s.created_at.isoformat(),
        )
        for s in sources
    ]


@router.patch("/{source_id}", response_model=SourceOut)
async def update_source(
    source_id: int,
    body: SourceUpdate,
    db: AsyncSession = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Source).where(Source.id == source_id, Source.tenant_id == tenant_id)
    )
    source = result.scalar_one_or_none()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(source, field, value)

    db.add(AuditLog(
        tenant_id=tenant_id, user_id=current_user.id,
        action="source.update", entity_type="source", entity_id=source.id,
    ))
    await db.commit()
    await db.refresh(source)

    return SourceOut(
        id=source.id, name=source.name, url=source.url, document_id=source.document_id,
        poll_interval_hours=source.poll_interval_hours, is_active=source.is_active,
        last_checked_at=source.last_checked_at.isoformat() if source.last_checked_at else None,
        created_at=source.created_at.isoformat(),
    )


@router.delete("/{source_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_source(
    source_id: int,
    db: AsyncSession = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Source).where(Source.id == source_id, Source.tenant_id == tenant_id)
    )
    source = result.scalar_one_or_none()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")

    await db.delete(source)
    db.add(AuditLog(
        tenant_id=tenant_id, user_id=current_user.id,
        action="source.delete", entity_type="source", entity_id=source_id,
    ))
    await db.commit()
