"""
RegSentry — Subscription API
Trial status and subscription management.
"""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from app.core.dependencies import get_current_user, get_current_tenant_id
from app.db.database import get_db
from app.db.models import Tenant, User, PlanType

router = APIRouter(prefix="/api/subscription", tags=["Subscription"])


class SubscriptionStatus(BaseModel):
    plan: str
    is_trial: bool
    trial_expires_at: str | None
    days_remaining: int | None
    is_expired: bool
    is_active: bool


@router.get("/status", response_model=SubscriptionStatus)
async def get_subscription_status(
    db: AsyncSession = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
):
    """Get current subscription/trial status."""
    result = await db.execute(select(Tenant).where(Tenant.id == tenant_id))
    tenant = result.scalar_one()

    is_trial = tenant.plan == PlanType.TRIAL
    now = datetime.now(timezone.utc)
    is_expired = False
    days_remaining = None

    if is_trial and tenant.trial_expires_at:
        days_remaining = max(0, (tenant.trial_expires_at - now).days)
        is_expired = days_remaining <= 0

    return SubscriptionStatus(
        plan=tenant.plan.value,
        is_trial=is_trial,
        trial_expires_at=tenant.trial_expires_at.isoformat() if tenant.trial_expires_at else None,
        days_remaining=days_remaining,
        is_expired=is_expired,
        is_active=tenant.is_active and not is_expired,
    )


@router.post("/upgrade")
async def upgrade_to_pro(
    db: AsyncSession = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
):
    """
    Upgrade tenant to Pro plan.
    In production, this would verify Stripe payment first.
    For MVP, this is a direct upgrade endpoint.
    """
    result = await db.execute(select(Tenant).where(Tenant.id == tenant_id))
    tenant = result.scalar_one()

    tenant.plan = PlanType.PRO
    tenant.trial_expires_at = None  # No longer on trial
    await db.commit()

    return {"status": "upgraded", "plan": "pro"}
