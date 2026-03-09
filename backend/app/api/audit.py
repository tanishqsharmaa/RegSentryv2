"""
RegSentry — Audit Log API
View system audit trail.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from app.core.dependencies import get_current_tenant_id
from app.db.database import get_db
from app.db.models import AuditLog, User

router = APIRouter(prefix="/api/audit", tags=["Audit"])


class AuditLogOut(BaseModel):
    id: int
    action: str
    entity_type: str | None
    entity_id: int | None
    user_email: str | None
    details: dict | None
    timestamp: str


@router.get("/", response_model=list[AuditLogOut])
async def list_audit_logs(
    db: AsyncSession = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    limit: int = 100,
    offset: int = 0,
    action: str | None = None,
):
    """List audit logs for the current tenant."""
    query = (
        select(AuditLog, User.email)
        .outerjoin(User, AuditLog.user_id == User.id)
        .where(AuditLog.tenant_id == tenant_id)
    )

    if action:
        query = query.where(AuditLog.action.contains(action))

    query = query.order_by(AuditLog.timestamp.desc()).limit(limit).offset(offset)
    result = await db.execute(query)
    rows = result.all()

    return [
        AuditLogOut(
            id=log.id,
            action=log.action,
            entity_type=log.entity_type,
            entity_id=log.entity_id,
            user_email=email,
            details=log.details,
            timestamp=log.timestamp.isoformat(),
        )
        for log, email in rows
    ]
