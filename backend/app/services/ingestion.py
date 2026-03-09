"""
RegSentry — Document Ingestion Service
Parses PDF and DOCX files to extract raw text.
"""
import pdfplumber
from docx import Document as DocxDocument


def parse_document(file_path: str, doc_type: str) -> tuple[str, int]:
    """
    Parse a document file and return (raw_text, page_count).
    
    Args:
        file_path: Path to the document file
        doc_type: "pdf" or "docx"
    
    Returns:
        Tuple of (extracted text, page count)
    """
    if doc_type == "pdf":
        return _parse_pdf(file_path)
    elif doc_type == "docx":
        return _parse_docx(file_path)
    else:
        raise ValueError(f"Unsupported document type: {doc_type}")


def _parse_pdf(file_path: str) -> tuple[str, int]:
    """Extract text from PDF using pdfplumber."""
    text_parts = []
    page_count = 0

    with pdfplumber.open(file_path) as pdf:
        page_count = len(pdf.pages)
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                # Clean up common noise
                lines = page_text.split("\n")
                cleaned_lines = []
                for line in lines:
                    stripped = line.strip()
                    # Skip likely headers/footers (very short lines at start/end)
                    if stripped and len(stripped) > 2:
                        cleaned_lines.append(stripped)
                text_parts.append("\n".join(cleaned_lines))

    raw_text = "\n\n".join(text_parts)
    return raw_text, page_count


def _parse_docx(file_path: str) -> tuple[str, int]:
    """Extract text from DOCX using python-docx."""
    doc = DocxDocument(file_path)
    paragraphs = []

    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            paragraphs.append(text)

    raw_text = "\n\n".join(paragraphs)
    # DOCX doesn't have a direct "page count" — estimate from content
    page_count = max(1, len(raw_text) // 3000)
    return raw_text, page_count
