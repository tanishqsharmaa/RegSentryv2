"""
RegSentry — Materiality Classifier
Classifies changes as Material or Cosmetic with severity scoring.
"""
import re
from app.db.models import ChangeClassification, Severity


# ─── Classification Rules ──────────────────────────────

# Patterns that indicate MATERIAL changes
MATERIAL_INDICATORS = [
    # Obligation keywords
    r"\b(shall|must|required|obligat|mandatory|compulsory)\b",
    # Deadline / time changes
    r"\b(deadline|by\s+\w+\s+\d{4}|within\s+\d+\s+days|effective\s+date|commencement)\b",
    # Financial / penalty
    r"\b(penalty|fine|fee|charge|cost|price|rate|interest|compensation)\b",
    # Scope / applicability
    r"\b(scope|applicab|applies\s+to|exempt|exclusion|inclusion|cover)\b",
    # Definitions
    r"\b(means|defined\s+as|definition|interpret)\b",
    # Thresholds and limits
    r"\b(threshold|limit|maximum|minimum|cap|floor|ceiling)\b",
    # Reporting / disclosure
    r"\b(report|disclos|notif|inform|submit|file|register)\b",
    # Rights and permissions
    r"\b(right|permission|authoriz|licens|permit|consent|approv)\b",
    # Prohibitions
    r"\b(prohibit|restrict|forbid|ban|not\s+permitted|shall\s+not)\b",
    # New requirements
    r"\b(new\s+requirement|additional|furthermore|in\s+addition)\b",
]

# Patterns that indicate COSMETIC changes
COSMETIC_INDICATORS = [
    # Formatting
    r"^\s+$",  # whitespace only
    r"\b(renumber|reformat|restyle|typograph)\b",
    # Minor wording
    r"\b(clarif|editorial|minor|typo|spelling|grammar)\b",
    # Cross-reference updates
    r"\b(see\s+section|refer\s+to|cross-?reference|as\s+amended)\b",
]


def classify_change(
    old_text: str | None,
    new_text: str | None,
    change_type: str,
    similarity_score: float,
) -> tuple[ChangeClassification, Severity, str]:
    """
    Classify a single clause change as Material or Cosmetic.
    
    Returns:
        (classification, severity, explanation)
    """
    # Added or removed clauses are always material
    if change_type == "added":
        severity = _assess_text_severity(new_text or "")
        return (
            ChangeClassification.MATERIAL,
            severity,
            f"New clause added. Severity: {severity.value}.",
        )

    if change_type == "removed":
        severity = _assess_text_severity(old_text or "")
        return (
            ChangeClassification.MATERIAL,
            Severity.HIGH if severity in (Severity.HIGH, Severity.CRITICAL) else Severity.MEDIUM,
            f"Clause removed entirely. This may indicate a change in obligations or requirements.",
        )

    # For modified clauses, analyze the changes
    if not old_text or not new_text:
        return ChangeClassification.COSMETIC, Severity.LOW, "Unable to compare — missing text."

    # Very high similarity = likely cosmetic
    if similarity_score > 0.95:
        return (
            ChangeClassification.COSMETIC,
            Severity.LOW,
            "Very minor wording change with no substantive impact.",
        )

    # Check what changed
    old_lower = old_text.lower()
    new_lower = new_text.lower()

    # Score material indicators
    material_score = 0
    material_reasons = []

    for pattern in MATERIAL_INDICATORS:
        old_matches = len(re.findall(pattern, old_lower))
        new_matches = len(re.findall(pattern, new_lower))

        if old_matches != new_matches:
            material_score += 2
            keyword = re.search(pattern, new_lower if new_matches > old_matches else old_lower)
            if keyword:
                material_reasons.append(f"Change in '{keyword.group()}'-related language")
        elif new_matches > 0 and similarity_score < 0.85:
            material_score += 1

    # Score cosmetic indicators
    cosmetic_score = 0
    for pattern in COSMETIC_INDICATORS:
        if re.search(pattern, new_lower):
            cosmetic_score += 1

    # Check for number/date changes (strong material signal)
    old_numbers = set(re.findall(r"\b\d+(?:\.\d+)?%?\b", old_text))
    new_numbers = set(re.findall(r"\b\d+(?:\.\d+)?%?\b", new_text))
    if old_numbers != new_numbers:
        material_score += 3
        material_reasons.append(f"Numerical values changed: {old_numbers.symmetric_difference(new_numbers)}")

    # Decision
    if material_score >= 3:
        severity = _severity_from_score(material_score, similarity_score)
        explanation = "Material change detected. " + "; ".join(material_reasons[:3])
        return ChangeClassification.MATERIAL, severity, explanation
    elif material_score >= 1 and similarity_score < 0.8:
        explanation = "Potentially material change. " + "; ".join(material_reasons[:2])
        return ChangeClassification.MATERIAL, Severity.MEDIUM, explanation
    else:
        return (
            ChangeClassification.COSMETIC,
            Severity.LOW,
            "Change appears cosmetic — no impact on obligations, deadlines, or scope.",
        )


def _assess_text_severity(text: str) -> Severity:
    """Assess severity based on the content of a clause."""
    text_lower = text.lower()
    score = 0
    for pattern in MATERIAL_INDICATORS:
        if re.search(pattern, text_lower):
            score += 1

    if score >= 4:
        return Severity.CRITICAL
    elif score >= 3:
        return Severity.HIGH
    elif score >= 1:
        return Severity.MEDIUM
    return Severity.LOW


def _severity_from_score(material_score: int, similarity: float) -> Severity:
    """Map material score and similarity to severity level."""
    if material_score >= 6 or similarity < 0.4:
        return Severity.CRITICAL
    elif material_score >= 4 or similarity < 0.6:
        return Severity.HIGH
    elif material_score >= 2:
        return Severity.MEDIUM
    return Severity.LOW


def classify_overall(
    material_count: int, cosmetic_count: int, max_severity: Severity
) -> tuple[ChangeClassification, Severity]:
    """Classify the overall change set."""
    if material_count == 0:
        return ChangeClassification.COSMETIC, Severity.LOW
    return ChangeClassification.MATERIAL, max_severity
