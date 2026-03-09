"""
RegSentry — Scheduler Service
Polls regulatory source URLs on schedule to detect document updates.
"""
import hashlib
import logging
import tempfile
import os

import httpx
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy import select
from datetime import datetime, timezone

from app.db.database import async_session
from app.db.models import Source, Document, DocumentVersion, AuditLog
from app.services.ingestion import parse_document
from app.services.segmentation import segment_clauses
from app.services.versioning import create_version_and_detect_changes

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()


def start_scheduler():
    """Start the background polling scheduler."""
    scheduler.add_job(
        poll_all_sources,
        'interval',
        hours=1,  # Check every hour, individual sources have their own intervals
        id='poll_sources',
        replace_existing=True,
    )
    scheduler.start()
    logger.info("Scheduler started — polling sources every hour")


def stop_scheduler():
    """Stop the scheduler gracefully."""
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Scheduler stopped")


async def poll_all_sources():
    """Check all active sources that are due for polling."""
    async with async_session() as db:
        result = await db.execute(
            select(Source).where(Source.is_active == True)
        )
        sources = result.scalars().all()

        for source in sources:
            try:
                now = datetime.now(timezone.utc)

                # Check if enough time has passed since last check
                if source.last_checked_at:
                    hours_since = (now - source.last_checked_at).total_seconds() / 3600
                    if hours_since < source.poll_interval_hours:
                        continue

                await poll_single_source(db, source)
            except Exception as e:
                logger.error(f"Error polling source {source.id} ({source.url}): {e}")

        await db.commit()


async def poll_single_source(db, source: Source):
    """Download and check a single source URL for changes."""
    logger.info(f"Polling source: {source.name} ({source.url})")

    try:
        async with httpx.AsyncClient(timeout=60, follow_redirects=True) as client:
            response = await client.get(source.url)
            response.raise_for_status()
    except Exception as e:
        logger.error(f"Failed to download {source.url}: {e}")
        source.last_checked_at = datetime.now(timezone.utc)
        return

    content = response.content
    content_hash = hashlib.sha256(content).hexdigest()

    # Update last checked
    source.last_checked_at = datetime.now(timezone.utc)

    # Check if content changed
    if source.last_hash == content_hash:
        logger.info(f"No changes detected for source: {source.name}")
        return

    logger.info(f"Changes detected for source: {source.name}")

    # Determine file type from URL or content-type
    content_type = response.headers.get("content-type", "")
    url_lower = source.url.lower()

    if "pdf" in content_type or url_lower.endswith(".pdf"):
        doc_type = "pdf"
        ext = ".pdf"
    elif "word" in content_type or url_lower.endswith(".docx"):
        doc_type = "docx"
        ext = ".docx"
    else:
        logger.warning(f"Unsupported content type for {source.url}: {content_type}")
        return

    # Save to temp file and process
    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
        tmp.write(content)
        tmp_path = tmp.name

    try:
        raw_text, page_count = parse_document(tmp_path, doc_type)
        clauses = segment_clauses(raw_text)

        # Get or create linked document
        if source.document_id:
            doc_result = await db.execute(
                select(Document).where(Document.id == source.document_id)
            )
            document = doc_result.scalar_one_or_none()
        else:
            document = None

        if not document:
            document = Document(
                tenant_id=source.tenant_id,
                name=source.name,
                doc_type=doc_type,
                source_url=source.url,
            )
            db.add(document)
            await db.flush()
            source.document_id = document.id

        # Create version and detect changes
        await create_version_and_detect_changes(
            db=db,
            document=document,
            raw_text=raw_text,
            clauses=clauses,
            file_name=f"{source.name}{ext}",
            file_size=len(content),
            page_count=page_count,
            tenant_id=source.tenant_id,
        )

        # Update hash
        source.last_hash = content_hash

        # Audit log
        db.add(AuditLog(
            tenant_id=source.tenant_id,
            action="source.poll_detected_change",
            entity_type="source",
            entity_id=source.id,
            details={"url": source.url, "hash": content_hash},
        ))

    finally:
        os.unlink(tmp_path)
