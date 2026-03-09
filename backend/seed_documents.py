"""
Generate two versions of a regulatory document (DOCX) and upload them via API.
Version 2 has material + cosmetic changes to test the diff engine.
"""
import os
import httpx
from docx import Document

# ─── Configuration ──────────────────────────────────────
API = "http://localhost:8000"
EMAIL = "john@acmefinancial.com"
PASSWORD = "demo123456"
DOC_NAME = "Capital Adequacy Framework 2026"
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "test_docs")
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ─── Version 1: Original Regulation ─────────────────────
V1_TEXT = """CAPITAL ADEQUACY FRAMEWORK 2026
Issued by: Financial Regulatory Authority
Effective Date: 1 January 2026
Document Reference: CAF/2026/001

PART 1 — SCOPE AND APPLICATION

1.1 This framework applies to all licensed banks, credit institutions, and investment firms operating within the jurisdiction.

1.2 Firms must maintain a minimum Common Equity Tier 1 (CET1) capital ratio of 4.5% of risk-weighted assets at all times.

1.3 The total capital ratio requirement is 8.0% of risk-weighted assets, comprising CET1, Additional Tier 1, and Tier 2 capital.

1.4 Institutions with total assets exceeding USD 50 billion are classified as systemically important and are subject to additional capital buffers.

PART 2 — RISK WEIGHTING

2.1 Residential mortgage exposures shall carry a risk weight of 35%, subject to a maximum loan-to-value ratio of 80%.

2.2 Exposures to sovereign governments rated AA- or above by an approved credit rating agency shall carry a risk weight of 0%.

2.3 Corporate exposures shall be risk-weighted according to the standardised approach, ranging from 20% to 150% depending on the external credit rating.

2.4 Operational risk capital shall be calculated using the Basic Indicator Approach, set at 15% of the average gross income over the preceding three years.

PART 3 — DISCLOSURE AND REPORTING

3.1 Institutions shall submit quarterly capital adequacy reports to the Authority within 30 calendar days of the end of each quarter.

3.2 Annual disclosures must include a comprehensive breakdown of capital components, risk-weighted assets, and the institution's internal capital adequacy assessment.

3.3 The Authority reserves the right to conduct on-site inspections with a notice period of not less than 14 calendar days.

PART 4 — ENFORCEMENT

4.1 Non-compliance with minimum capital requirements may result in administrative penalties of up to USD 500,000 per violation.

4.2 Systematic non-compliance may result in the revocation of the institution's banking licence.

4.3 Institutions shall notify the Authority within 5 business days if their capital ratio falls below the minimum requirement.
"""


# ─── Version 2: Updated Regulation (with changes) ───────
V2_TEXT = """CAPITAL ADEQUACY FRAMEWORK 2026 (REVISED)
Issued by: Financial Regulatory Authority
Effective Date: 1 July 2026
Document Reference: CAF/2026/002

PART 1 — SCOPE AND APPLICATION

1.1 This framework applies to all licensed banks, credit institutions, investment firms, and digital asset service providers operating within the jurisdiction.

1.2 Firms must maintain a minimum Common Equity Tier 1 (CET1) capital ratio of 6.0% of risk-weighted assets at all times.

1.3 The total capital ratio requirement is 10.5% of risk-weighted assets, comprising CET1, Additional Tier 1, and Tier 2 capital, inclusive of a mandatory capital conservation buffer of 2.5%.

1.4 Institutions with total assets exceeding USD 30 billion are classified as systemically important and are subject to additional capital buffers.

1.5 Newly licensed institutions shall comply with transitional capital requirements within 18 months of receiving their licence.

PART 2 — RISK WEIGHTING

2.1 Residential mortgage exposures shall carry a risk weight of 40%, subject to a maximum loan-to-value ratio of 75%.

2.2 Exposures to sovereign governments rated AA- or above by an approved credit rating agency shall carry a risk weight of 0%.

2.3 Corporate exposures shall be risk-weighted according to the standardised approach, ranging from 20% to 150% depending on the external credit rating.

2.4 Operational risk capital shall be calculated using the Standardised Measurement Approach (SMA), replacing the Basic Indicator Approach.

2.5 Crypto-asset exposures shall carry a risk weight of 1250% for unbacked crypto-assets, and 100% for regulated stablecoins backed by high-quality liquid assets.

PART 3 — DISCLOSURE AND REPORTING

3.1 Institutions shall submit quarterly capital adequacy reports to the Authority within 20 calendar days of the end of each quarter.

3.2 Annual disclosures must include a comprehensive breakdown of capital components, risk-weighted assets, stress testing results, and the institution's internal capital adequacy assessment.

3.3 The Authority reserves the right to conduct on-site inspections without prior notice where there is reasonable suspicion of non-compliance.

3.4 All reports must be submitted electronically through the Authority's Regulatory Reporting Portal (RRP).

PART 4 — ENFORCEMENT

4.1 Non-compliance with minimum capital requirements may result in administrative penalties of up to USD 2,000,000 per violation.

4.2 Systematic non-compliance may result in the revocation of the institution's banking licence.

4.3 Institutions shall notify the Authority within 2 business days if their capital ratio falls below the minimum requirement.

4.4 The Authority may appoint a special administrator to oversee the affairs of a non-compliant institution.
"""


def create_docx(text: str, filepath: str):
    """Create a DOCX file from text content."""
    doc = Document()
    for line in text.strip().split("\n"):
        line = line.strip()
        if not line:
            continue
        # Use heading style for PART lines and the title
        if line.startswith("PART ") or line == line.upper():
            doc.add_heading(line, level=1 if "CAPITAL" in line else 2)
        elif line.startswith(("Issued by", "Effective Date", "Document Reference")):
            doc.add_paragraph(line).italic = True
        else:
            doc.add_paragraph(line)
    doc.save(filepath)
    print(f"  Created: {filepath} ({os.path.getsize(filepath):,} bytes)")


def main():
    print("=" * 60)
    print("RegSentry — Test Document Generator & Uploader")
    print("=" * 60)

    # Create DOCX files
    v1_path = os.path.join(OUTPUT_DIR, "CAF_2026_v1.docx")
    v2_path = os.path.join(OUTPUT_DIR, "CAF_2026_v2.docx")

    print("\n1. Generating documents...")
    create_docx(V1_TEXT, v1_path)
    create_docx(V2_TEXT, v2_path)

    # Login to get token
    print("\n2. Logging in as john@acmefinancial.com...")
    client = httpx.Client(timeout=30)
    r = client.post(f"{API}/api/auth/login", json={"email": EMAIL, "password": PASSWORD})
    if r.status_code != 200:
        print(f"   Login FAILED: {r.status_code} — {r.text[:200]}")
        return
    token = r.json()["access_token"]
    print(f"   Token: {token[:25]}...")

    headers = {"Authorization": f"Bearer {token}"}

    # Upload Version 1
    print(f"\n3. Uploading Version 1: {DOC_NAME}...")
    with open(v1_path, "rb") as f:
        r = client.post(
            f"{API}/api/documents/upload",
            files={"file": ("CAF_2026_v1.docx", f, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
            data={"name": DOC_NAME, "description": "Capital Adequacy Framework issued by FRA"},
            headers=headers,
        )
    if r.status_code in (200, 201):
        data = r.json()
        print(f"   OK — Document ID: {data.get('document_id')}, Version: {data.get('version_num')}")
        print(f"   Clauses detected: {data.get('clause_count', 'N/A')}")
    else:
        print(f"   FAILED: {r.status_code} — {r.text[:300]}")
        return

    # Upload Version 2 (same name triggers version comparison)
    print(f"\n4. Uploading Version 2: {DOC_NAME} (triggers change detection)...")
    with open(v2_path, "rb") as f:
        r = client.post(
            f"{API}/api/documents/upload",
            files={"file": ("CAF_2026_v2.docx", f, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
            data={"name": DOC_NAME},
            headers=headers,
        )
    if r.status_code in (200, 201):
        data = r.json()
        print(f"   OK — Version: {data.get('version_num')}")
        print(f"   Clauses detected: {data.get('clause_count', 'N/A')}")
        print(f"   Changes found: {data.get('changes_detected', 'N/A')}")
        if data.get("change_id"):
            print(f"   Change ID: {data['change_id']}")
            print(f"   Classification: {data.get('classification', 'N/A')}")
            print(f"   Severity: {data.get('severity', 'N/A')}")
    else:
        print(f"   FAILED: {r.status_code} — {r.text[:300]}")
        return

    print("\n" + "=" * 60)
    print("DONE! Open http://localhost:3000/dashboard to see the results:")
    print("  - Documents page: shows the uploaded document with 2 versions")
    print("  - Changes page: shows detected regulatory changes")
    print("  - Click a change to see clause-by-clause diff")
    print("=" * 60)


if __name__ == "__main__":
    main()
