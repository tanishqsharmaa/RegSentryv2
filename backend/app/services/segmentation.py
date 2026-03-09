"""
RegSentry — Clause Segmentation Service
Splits raw document text into structured clauses with IDs.
"""
import re
from typing import TypedDict


class Clause(TypedDict):
    id: str
    text: str
    section: str
    level: int


# Regex patterns for common regulatory numbering schemes
PATTERNS = [
    # "1." "2." "3." — top-level numbered sections
    (r"^(\d+)\.\s+", 1),
    # "1.1" "1.2" "2.3" — subsections
    (r"^(\d+\.\d+)\s+", 2),
    # "1.1.1" "1.2.3" — sub-subsections
    (r"^(\d+\.\d+\.\d+)\s+", 3),
    # "(a)" "(b)" "(c)" — lettered sub-clauses
    (r"^\(([a-z])\)\s+", 3),
    # "(i)" "(ii)" "(iii)" — roman numeral sub-clauses
    (r"^\(([ivxlcdm]+)\)\s+", 4),
    # "Section 1" "Article 2" "Regulation 3"
    (r"^(?:Section|Article|Regulation|Rule|Part|Chapter)\s+(\d+)", 1),
    # "Schedule A" "Appendix B"
    (r"^(?:Schedule|Appendix|Annex)\s+([A-Z0-9]+)", 1),
]


def segment_clauses(raw_text: str) -> list[dict]:
    """
    Segment raw document text into clauses.
    
    Returns a list of clause dicts:
    [{"id": "§1.2", "text": "...", "section": "1.2", "level": 2}, ...]
    """
    if not raw_text or not raw_text.strip():
        return []

    lines = raw_text.split("\n")
    clauses = []
    current_clause_lines = []
    current_section = "preamble"
    current_level = 0
    clause_counter = 0

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue

        # Check if this line starts a new clause
        new_section = None
        new_level = None

        for pattern, level in PATTERNS:
            match = re.match(pattern, stripped)
            if match:
                new_section = match.group(1)
                new_level = level
                break

        if new_section is not None:
            # Save previous clause
            if current_clause_lines:
                clause_counter += 1
                clause_text = " ".join(current_clause_lines).strip()
                if clause_text:
                    clauses.append({
                        "id": f"§{current_section}",
                        "text": clause_text,
                        "section": current_section,
                        "level": current_level,
                    })

            current_section = new_section
            current_level = new_level
            current_clause_lines = [stripped]
        else:
            current_clause_lines.append(stripped)

    # Don't forget the last clause
    if current_clause_lines:
        clause_text = " ".join(current_clause_lines).strip()
        if clause_text:
            clauses.append({
                "id": f"§{current_section}",
                "text": clause_text,
                "section": current_section,
                "level": current_level,
            })

    # If no patterns matched, treat paragraphs as clauses
    if not clauses:
        paragraphs = raw_text.split("\n\n")
        for i, para in enumerate(paragraphs, 1):
            text = para.strip()
            if text and len(text) > 20:  # Skip very short fragments
                clauses.append({
                    "id": f"§{i}",
                    "text": text,
                    "section": str(i),
                    "level": 1,
                })

    return clauses
