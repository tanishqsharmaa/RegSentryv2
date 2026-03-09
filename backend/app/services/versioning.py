"""
RegSentry — Versioning Service
Manages document versions and orchestrates change detection pipeline.
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.db.models import (
    DocumentVersion, Document, Change, ChangeDetail,
    ChangeClassification, Severity, ChangeType,
)
from app.services.diff_engine import generate_diff_report
from app.services.classifier import classify_change, classify_overall
from app.services.summarizer import summarize_changes
from app.services.notifier import send_change_notifications


async def create_version_and_detect_changes(
    db: AsyncSession,
    document: Document,
    raw_text: str,
    clauses: list[dict],
    file_name: str | None,
    file_size: int | None,
    page_count: int | None,
    tenant_id: int,
) -> dict:
    """
    Create a new document version.
    If a previous version exists, run the full change detection pipeline.
    
    Pipeline: Parse → Segment → Version → Diff → Classify → Summarize → Notify
    """
    # Get current max version
    result = await db.execute(
        select(func.max(DocumentVersion.version_num))
        .where(DocumentVersion.document_id == document.id)
    )
    max_version = result.scalar() or 0
    new_version_num = max_version + 1

    # Create version
    version = DocumentVersion(
        document_id=document.id,
        version_num=new_version_num,
        file_name=file_name,
        file_size=file_size,
        raw_text=raw_text,
        clauses_json=clauses,
        page_count=page_count,
    )
    db.add(version)
    await db.flush()

    response = {
        "document_id": document.id,
        "document_name": document.name,
        "version_id": version.id,
        "version_num": new_version_num,
        "page_count": page_count,
        "clause_count": len(clauses),
        "changes": None,
    }

    # If this is version 2+, detect changes
    if new_version_num >= 2:
        prev_result = await db.execute(
            select(DocumentVersion)
            .where(
                DocumentVersion.document_id == document.id,
                DocumentVersion.version_num == new_version_num - 1,
            )
        )
        prev_version = prev_result.scalar_one_or_none()

        if prev_version and prev_version.clauses_json:
            # Run diff pipeline
            diff_report = generate_diff_report(
                prev_version.clauses_json, clauses
            )

            # Classify each change
            classified_details = []
            material_count = 0
            cosmetic_count = 0
            max_severity = Severity.LOW

            for detail in diff_report:
                classification, severity, explanation = classify_change(
                    old_text=detail.get("old_text"),
                    new_text=detail.get("new_text"),
                    change_type=detail["change_type"],
                    similarity_score=detail.get("similarity_score", 0),
                )

                if classification == ChangeClassification.MATERIAL:
                    material_count += 1
                else:
                    cosmetic_count += 1

                if _severity_rank(severity) > _severity_rank(max_severity):
                    max_severity = severity

                classified_details.append({
                    **detail,
                    "classification": classification.value,
                    "severity": severity.value,
                    "explanation": explanation,
                })

            # Overall classification
            overall_class, overall_severity = classify_overall(
                material_count, cosmetic_count, max_severity
            )

            # Generate summary
            summary = await summarize_changes(
                document.name, classified_details, material_count, cosmetic_count
            )

            # Create Change record
            change = Change(
                document_id=document.id,
                from_version_id=prev_version.id,
                to_version_id=version.id,
                classification=overall_class,
                severity=overall_severity,
                summary=summary,
                total_clauses_changed=len(classified_details),
                material_changes_count=material_count,
                cosmetic_changes_count=cosmetic_count,
            )
            db.add(change)
            await db.flush()

            # Create ChangeDetail records
            for detail in classified_details:
                change_detail = ChangeDetail(
                    change_id=change.id,
                    clause_ref=detail.get("clause_ref"),
                    old_text=detail.get("old_text"),
                    new_text=detail.get("new_text"),
                    change_type=ChangeType(detail["change_type"]),
                    classification=ChangeClassification(detail["classification"]),
                    severity=Severity(detail["severity"]),
                    explanation=detail.get("explanation"),
                    similarity_score=detail.get("similarity_score"),
                )
                db.add(change_detail)

            response["changes"] = {
                "change_id": change.id,
                "classification": overall_class.value,
                "severity": overall_severity.value,
                "summary": summary,
                "total_clauses_changed": len(classified_details),
                "material_changes_count": material_count,
                "cosmetic_changes_count": cosmetic_count,
            }

            # Send notifications if material changes detected
            if material_count > 0:
                try:
                    await send_change_notifications(
                        db=db,
                        document=document,
                        change=change,
                        tenant_id=tenant_id,
                    )
                except Exception as e:
                    # Don't fail the upload if notifications fail
                    import logging
                    logging.getLogger(__name__).error(f"Notification failed: {e}")

    return response


def _severity_rank(severity: Severity) -> int:
    ranks = {Severity.LOW: 0, Severity.MEDIUM: 1, Severity.HIGH: 2, Severity.CRITICAL: 3}
    return ranks.get(severity, 0)
