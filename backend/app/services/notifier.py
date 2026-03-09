"""
RegSentry — Email Notifier
Sends structured change alert emails via Resend.
"""
import logging
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.config import settings
from app.db.models import (
    Document, Change, Recipient, Notification,
    NotificationStatus, recipient_document,
)

logger = logging.getLogger(__name__)


async def send_change_notifications(
    db: AsyncSession,
    document: Document,
    change: Change,
    tenant_id: int,
):
    """Send email notifications to all active recipients for this document."""
    # Find recipients linked to this document
    result = await db.execute(
        select(Recipient)
        .join(recipient_document, Recipient.id == recipient_document.c.recipient_id)
        .where(
            recipient_document.c.document_id == document.id,
            Recipient.tenant_id == tenant_id,
            Recipient.is_active == True,
        )
    )
    recipients = result.scalars().all()

    if not recipients:
        # Also check for recipients not linked to specific documents (global)
        result = await db.execute(
            select(Recipient).where(
                Recipient.tenant_id == tenant_id,
                Recipient.is_active == True,
            )
        )
        all_recipients = result.scalars().all()
        # Use recipients who have no document links (global recipients)
        for r in all_recipients:
            doc_result = await db.execute(
                select(recipient_document.c.document_id).where(
                    recipient_document.c.recipient_id == r.id
                )
            )
            if not doc_result.fetchall():
                recipients.append(r)

    if not recipients:
        logger.info(f"No recipients configured for document {document.id}")
        return

    for recipient in recipients:
        notification = Notification(
            change_id=change.id,
            recipient_id=recipient.id,
            status=NotificationStatus.PENDING,
        )
        db.add(notification)
        await db.flush()

        try:
            await _send_email(
                to_email=recipient.email,
                to_name=recipient.name,
                document_name=document.name,
                change=change,
            )
            notification.status = NotificationStatus.SENT
            notification.sent_at = datetime.now(timezone.utc)
        except Exception as e:
            notification.status = NotificationStatus.FAILED
            notification.error_message = str(e)
            logger.error(f"Failed to send email to {recipient.email}: {e}")


async def _send_email(
    to_email: str,
    to_name: str | None,
    document_name: str,
    change: Change,
):
    """Send a single change alert email."""
    severity_emoji = {
        "low": "🟢",
        "medium": "🟡",
        "high": "🟠",
        "critical": "🔴",
    }
    severity = change.severity.value
    emoji = severity_emoji.get(severity, "⚪")

    dashboard_url = f"{settings.FRONTEND_URL}/dashboard/changes/{change.id}"

    subject = f"{emoji} RegSentry Alert: {severity.upper()} changes detected in {document_name}"

    html_body = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 0; background-color: #f8fafc; }}
            .container {{ max-width: 600px; margin: 40px auto; background: white; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.07); }}
            .header {{ background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); padding: 32px; text-align: center; }}
            .header h1 {{ color: white; margin: 0; font-size: 24px; font-weight: 600; }}
            .header .subtitle {{ color: #94a3b8; font-size: 14px; margin-top: 8px; }}
            .severity-badge {{ display: inline-block; padding: 6px 16px; border-radius: 20px; font-weight: 600; font-size: 13px; text-transform: uppercase; letter-spacing: 0.5px; }}
            .severity-low {{ background: #dcfce7; color: #166534; }}
            .severity-medium {{ background: #fef9c3; color: #854d0e; }}
            .severity-high {{ background: #ffedd5; color: #9a3412; }}
            .severity-critical {{ background: #fecdd3; color: #9f1239; }}
            .body {{ padding: 32px; }}
            .stat-row {{ display: flex; gap: 16px; margin: 24px 0; }}
            .stat {{ flex: 1; background: #f1f5f9; border-radius: 8px; padding: 16px; text-align: center; }}
            .stat-value {{ font-size: 28px; font-weight: 700; color: #0f172a; }}
            .stat-label {{ font-size: 12px; color: #64748b; margin-top: 4px; text-transform: uppercase; letter-spacing: 0.5px; }}
            .summary {{ background: #f8fafc; border-left: 4px solid #3b82f6; padding: 16px; margin: 24px 0; border-radius: 0 8px 8px 0; line-height: 1.6; color: #334155; }}
            .cta {{ display: block; text-align: center; background: linear-gradient(135deg, #3b82f6, #2563eb); color: white; padding: 14px 32px; border-radius: 8px; text-decoration: none; font-weight: 600; margin: 32px auto; max-width: 250px; }}
            .footer {{ text-align: center; padding: 24px; color: #94a3b8; font-size: 12px; border-top: 1px solid #e2e8f0; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🛡️ RegSentry</h1>
                <div class="subtitle">Regulatory Change Alert</div>
            </div>
            <div class="body">
                <h2 style="color: #0f172a; margin-top: 0;">Changes Detected</h2>
                <p style="color: #64748b;">in <strong style="color: #0f172a;">{document_name}</strong></p>
                
                <div style="text-align: center; margin: 20px 0;">
                    <span class="severity-badge severity-{severity}">{emoji} {severity} severity</span>
                </div>

                <div class="stat-row">
                    <div class="stat">
                        <div class="stat-value">{change.total_clauses_changed}</div>
                        <div class="stat-label">Total Changes</div>
                    </div>
                    <div class="stat">
                        <div class="stat-value" style="color: #dc2626;">{change.material_changes_count}</div>
                        <div class="stat-label">Material</div>
                    </div>
                    <div class="stat">
                        <div class="stat-value" style="color: #16a34a;">{change.cosmetic_changes_count}</div>
                        <div class="stat-label">Cosmetic</div>
                    </div>
                </div>

                <div class="summary">
                    <strong>Summary:</strong><br>
                    {change.summary or "Change details are available in the dashboard."}
                </div>

                <a href="{dashboard_url}" class="cta">View Full Report →</a>
            </div>
            <div class="footer">
                <p>You're receiving this because you're subscribed to change alerts for this document.</p>
                <p>© RegSentry — Guarding your regulatory compliance</p>
            </div>
        </div>
    </body>
    </html>
    """

    if settings.RESEND_API_KEY:
        import resend
        resend.api_key = settings.RESEND_API_KEY

        resend.Emails.send({
            "from": settings.FROM_EMAIL,
            "to": [to_email],
            "subject": subject,
            "html": html_body,
        })
        logger.info(f"Email sent to {to_email}")
    else:
        # Log the email for development
        logger.info(f"[DEV MODE] Would send email to {to_email}: {subject}")
        logger.debug(f"Email body preview: {change.summary}")
