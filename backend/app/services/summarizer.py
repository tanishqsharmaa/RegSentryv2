"""
RegSentry — Change Summarizer
Generates human-readable summaries of detected changes.
Uses OpenAI GPT-4o-mini if available, otherwise falls back to template-based summaries.
"""
import logging
from typing import Optional

from app.core.config import settings

logger = logging.getLogger(__name__)


async def summarize_changes(
    document_name: str,
    change_details: list[dict],
    material_count: int,
    cosmetic_count: int,
) -> str:
    """
    Generate a change summary.
    Uses LLM if API key is available, otherwise generates template-based summary.
    """
    if settings.OPENAI_API_KEY:
        try:
            return await _llm_summarize(document_name, change_details, material_count, cosmetic_count)
        except Exception as e:
            logger.warning(f"LLM summarization failed, falling back to template: {e}")

    return _template_summarize(document_name, change_details, material_count, cosmetic_count)


async def _llm_summarize(
    document_name: str,
    change_details: list[dict],
    material_count: int,
    cosmetic_count: int,
) -> str:
    """Use OpenAI to generate a concise, engaging summary."""
    from openai import AsyncOpenAI

    client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    # Build context from change details
    changes_text = ""
    for i, detail in enumerate(change_details[:15], 1):  # Cap at 15 to fit context
        clause = detail.get("clause_ref", "Unknown")
        ctype = detail.get("change_type", "modified")
        classification = detail.get("classification", "unknown")

        if ctype == "added":
            changes_text += f"\n{i}. [ADDED] Clause {clause}: {(detail.get('new_text') or '')[:200]}"
        elif ctype == "removed":
            changes_text += f"\n{i}. [REMOVED] Clause {clause}: {(detail.get('old_text') or '')[:200]}"
        elif ctype == "modified":
            old = (detail.get("old_text") or "")[:150]
            new = (detail.get("new_text") or "")[:150]
            changes_text += f"\n{i}. [MODIFIED - {classification.upper()}] Clause {clause}:"
            changes_text += f"\n   Before: {old}"
            changes_text += f"\n   After: {new}"

    prompt = f"""You are a regulatory compliance analyst. Summarize the following changes detected in the document "{document_name}".

Changes detected: {material_count} material, {cosmetic_count} cosmetic.

Detailed changes:{changes_text}

Write a brief, professional summary (2-4 sentences) that:
1. States the key material changes and their potential impact
2. Notes the scope of cosmetic changes if any
3. Is written for a compliance officer who needs to quickly understand what matters

Be concise but specific. Use professional language."""

    response = await client.chat.completions.create(
        model=settings.OPENAI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=300,
        temperature=0.3,
    )

    return response.choices[0].message.content.strip()


def _template_summarize(
    document_name: str,
    change_details: list[dict],
    material_count: int,
    cosmetic_count: int,
) -> str:
    """Generate a template-based summary without LLM."""
    total = material_count + cosmetic_count

    if material_count == 0:
        summary = (
            f"Analysis of '{document_name}' detected {total} change(s), "
            f"all classified as cosmetic. No material regulatory impact identified. "
            f"Changes include minor formatting or editorial adjustments."
        )
    else:
        # Find the most significant changes
        significant = [
            d for d in change_details
            if d.get("classification") == "material"
        ]

        affected_clauses = [d.get("clause_ref", "N/A") for d in significant[:5]]
        clause_list = ", ".join(affected_clauses)

        severity_counts = {}
        for d in significant:
            sev = d.get("severity", "medium")
            severity_counts[sev] = severity_counts.get(sev, 0) + 1

        severity_summary = ", ".join(
            f"{count} {sev}" for sev, count in sorted(severity_counts.items(), reverse=True)
        )

        summary = (
            f"Analysis of '{document_name}' detected {total} change(s): "
            f"{material_count} material ({severity_summary}) and "
            f"{cosmetic_count} cosmetic. "
            f"Material changes affect clause(s) {clause_list}. "
            f"Review recommended for regulatory compliance assessment."
        )

    return summary
