"""
RegSentry — Diff Engine
Hybrid syntactic + semantic comparison of document clauses.
"""
import difflib
import re
from typing import Optional


def compute_syntactic_diff(old_text: str, new_text: str) -> dict:
    """
    Compute token-level syntactic diff between two text strings.
    
    Returns:
        {
            "ratio": float (0-1 similarity),
            "added": list[str],
            "removed": list[str],
            "changed_tokens": int,
            "total_tokens": int,
        }
    """
    old_tokens = old_text.split()
    new_tokens = new_text.split()

    matcher = difflib.SequenceMatcher(None, old_tokens, new_tokens)
    ratio = matcher.ratio()

    added = []
    removed = []
    changed_tokens = 0

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "insert":
            added.extend(new_tokens[j1:j2])
            changed_tokens += j2 - j1
        elif tag == "delete":
            removed.extend(old_tokens[i1:i2])
            changed_tokens += i2 - i1
        elif tag == "replace":
            removed.extend(old_tokens[i1:i2])
            added.extend(new_tokens[j1:j2])
            changed_tokens += max(i2 - i1, j2 - j1)

    return {
        "ratio": ratio,
        "added": added,
        "removed": removed,
        "changed_tokens": changed_tokens,
        "total_tokens": max(len(old_tokens), len(new_tokens)),
    }


def align_clauses(
    old_clauses: list[dict], new_clauses: list[dict]
) -> list[dict]:
    """
    Align clauses between two versions of a document.
    Uses section IDs for exact match, then falls back to text similarity.
    
    Returns a list of aligned pairs:
    [
        {
            "old_clause": {...} or None,
            "new_clause": {...} or None,
            "change_type": "unchanged" | "modified" | "added" | "removed" | "moved",
            "similarity": float,
        }
    ]
    """
    aligned = []
    used_new = set()

    # Phase 1: Match by section ID
    new_by_section = {}
    for i, clause in enumerate(new_clauses):
        section = clause.get("section", "")
        if section not in new_by_section:
            new_by_section[section] = (i, clause)

    for old_clause in old_clauses:
        old_section = old_clause.get("section", "")
        if old_section in new_by_section:
            new_idx, new_clause = new_by_section[old_section]
            if new_idx not in used_new:
                sim = difflib.SequenceMatcher(
                    None, old_clause["text"].split(), new_clause["text"].split()
                ).ratio()

                if sim > 0.98:
                    change_type = "unchanged"
                elif sim > 0.3:
                    change_type = "modified"
                else:
                    change_type = "modified"

                aligned.append({
                    "old_clause": old_clause,
                    "new_clause": new_clause,
                    "change_type": change_type,
                    "similarity": sim,
                })
                used_new.add(new_idx)
                continue

    # Phase 2: Find unmatched old clauses — check if moved or removed
    matched_old_sections = {a["old_clause"]["section"] for a in aligned if a["old_clause"]}
    for old_clause in old_clauses:
        if old_clause["section"] in matched_old_sections:
            continue

        # Try to find best text match in remaining new clauses
        best_sim = 0
        best_idx = None
        best_new = None
        for i, new_clause in enumerate(new_clauses):
            if i in used_new:
                continue
            sim = difflib.SequenceMatcher(
                None, old_clause["text"].split(), new_clause["text"].split()
            ).ratio()
            if sim > best_sim:
                best_sim = sim
                best_idx = i
                best_new = new_clause

        if best_sim > 0.6 and best_idx is not None:
            aligned.append({
                "old_clause": old_clause,
                "new_clause": best_new,
                "change_type": "moved" if best_sim > 0.8 else "modified",
                "similarity": best_sim,
            })
            used_new.add(best_idx)
        else:
            aligned.append({
                "old_clause": old_clause,
                "new_clause": None,
                "change_type": "removed",
                "similarity": 0.0,
            })

    # Phase 3: Remaining new clauses are additions
    for i, new_clause in enumerate(new_clauses):
        if i not in used_new:
            aligned.append({
                "old_clause": None,
                "new_clause": new_clause,
                "change_type": "added",
                "similarity": 0.0,
            })

    return aligned


def generate_diff_report(old_clauses: list[dict], new_clauses: list[dict]) -> list[dict]:
    """
    Full diff report: align clauses and compute detailed diffs.
    
    Returns list of change details ready for storage.
    """
    alignments = align_clauses(old_clauses, new_clauses)
    report = []

    for alignment in alignments:
        old = alignment["old_clause"]
        new = alignment["new_clause"]
        change_type = alignment["change_type"]

        if change_type == "unchanged":
            continue  # Skip unchanged clauses

        detail = {
            "clause_ref": (old or new or {}).get("id", "unknown"),
            "old_text": old["text"] if old else None,
            "new_text": new["text"] if new else None,
            "change_type": change_type,
            "similarity_score": alignment["similarity"],
        }

        # Compute token diff for modified clauses
        if change_type == "modified" and old and new:
            diff = compute_syntactic_diff(old["text"], new["text"])
            detail["diff_detail"] = diff

        report.append(detail)

    return report
