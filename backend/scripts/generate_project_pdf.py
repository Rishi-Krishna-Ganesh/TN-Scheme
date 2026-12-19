"""
Copies the 6 live browser screenshots into `docs/screenshots/` and generates
a polished, shareable multi-page Project Showcase PDF.
"""
import shutil
from pathlib import Path

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT_DIR = Path(r"d:\Projects\Scheme TN")
SCREENSHOTS_DIR = ROOT_DIR / "docs" / "screenshots"
SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)

EVIDENCE_DIR = Path(
    r"C:\Users\rishi\.gemini\antigravity\brain\da4afa42-b172-42a8-bf68-3e9b4051158b\browser_evidence\358091af-f4e1-4832-90d9-766e3ea5d80e"
)

SCREENSHOT_SPECS = [
    {
        "src": EVIDENCE_DIR / "final_step_6.png",
        "dest_name": "01_landing_page_and_pillars.png",
        "section_tag": "SCREEN 01 • PUBLIC DIGITAL GOVERNANCE PORTAL",
        "title": "Landing Page, Bilingual Navigation & 1-Click Demo Access",
        "highlights": [
            "Accessible White & Dark-Blue (#0B2545) Digital Governance interface with prominent non-government prototype disclaimer banner.",
            "Instant English / Tamil Unicode language toggle in the sticky header using Tamil-friendly Noto Sans Tamil + Inter typography.",
            "Covers all 38 Tamil Nadu districts and 70+ verified State & Central welfare schemes across 18 socio-economic categories.",
            "Includes a no-login Instant Eligibility Simulator and 1-Click Demo Citizen & Administrator quick-access buttons for live demonstrations.",
        ],
    },
    {
        "src": EVIDENCE_DIR / "final_step_16.png",
        "dest_name": "02_citizen_xai_recommendation_dashboard.png",
        "section_tag": "SCREEN 02 • HYBRID AI/ML & EXPLAINABLE AI (XAI) ENGINE",
        "title": "Personalized Citizen Recommendations with Expanded XAI Rule Proofs",
        "highlights": [
            "Mandatory Deterministic Statutory Rule Gate classifies schemes into Eligible (27), Potentially Eligible (2), Missing Info, or Ineligible.",
            "Machine learning scores NEVER override failed statutory rules — ensuring 0.00% false-positive statutory eligibility violations.",
            "Expanded XAI Inspector reveals exact Passed Statutory Conditions (5/5), Tailored Required Documents with issuing authorities, and live Model Telemetry (100% Rule Match, 91.7% TF-IDF Cosine Similarity, 83.6% Random Forest/Decision Tree Priority).",
        ],
    },
    {
        "src": EVIDENCE_DIR / "final_step_28.png",
        "dest_name": "03_family_welfare_intelligence.png",
        "section_tag": "SCREEN 03 • HOUSEHOLD-LEVEL WELFARE ANALYTICS",
        "title": "Family Welfare Intelligence — Multi-Member Household Matrix",
        "highlights": [
            "Evaluates all 5 household members together (Farmer head, Homemaker/SHG spouse, Govt-school college daughter, Primary-school son, Widowed senior mother).",
            "Unlocks 24 unique qualifying schemes worth an estimated Rs. 21,03,500 consolidated household benefit pool.",
            "Automatically groups qualifying schemes across Farmers (9), Women (20), Children (3), Students (11), and Senior Citizens (8), plus a deduplicated family document folder.",
        ],
    },
    {
        "src": EVIDENCE_DIR / "final_step_36.png",
        "dest_name": "04_tamil_ui_and_grounded_rag_chatbot.png",
        "section_tag": "SCREEN 04 • MULTILINGUAL NLP & GROUNDED RAG ASSISTANT",
        "title": "Full Tamil Unicode UI & Zero-Hallucination RAG Scheme Chatbot",
        "highlights": [
            "Demonstrates full Tamil localization alongside natural-language Retrieval-Augmented Generation (Tamil Unicode, English, and optional Hindi).",
            "Custom Indic-safe TF-IDF tokenizer ([\\w\\u0B80-\\u0BFF\\u0900-\\u097F]{2,}) preserves Tamil vowel signs and retrieves verified farmer schemes (PM-KISAN, KAVIADP, PMFBY, Cauvery Delta Package).",
            "Strict anti-fabrication guardrails answer exclusively from verified database records with clickable official portal & G.O. citations and Web Speech voice input.",
        ],
    },
    {
        "src": EVIDENCE_DIR / "final_step_50.png",
        "dest_name": "05_admin_analytics_and_ml_telemetry.png",
        "section_tag": "SCREEN 05 • GOVERNANCE ANALYTICS & MODEL EVALUATION",
        "title": "Administrator Dashboard — 38-District Recharts & ML Evaluation Telemetry",
        "highlights": [
            "Role-Based Access Control (RBAC) protects administrative analytics, scheme CRUD, G.O. document uploads, and user management.",
            "Interactive Recharts visualizations track District-Wise Eligible/Potential Welfare Matches, Verification Status Breakdown, and 18-Sector Coverage.",
            "Displays live Scikit-Learn evaluation benchmarks on 8,000 citizen-scheme pairs: Random Forest Ensemble achieves 92.70% Accuracy, 92.77% Recall, 80.84% F1-Score, and 0.9761 ROC-AUC.",
        ],
    },
    {
        "src": EVIDENCE_DIR / "final_step_59.png",
        "dest_name": "06_source_monitor_and_diff_approval_queue.png",
        "section_tag": "SCREEN 06 • SOURCE VERIFICATION & HUMAN-IN-THE-LOOP GOVERNANCE",
        "title": "8-Portal Official Source Monitor & Side-by-Side Diff Approval Queue",
        "highlights": [
            "Monitors 8 authentic portals (tn.gov.in, myscheme.gov.in, tnagrisnet, tahdco.com, tnsocialwelfare, tnadw, data.gov.in, stationeryprinting.tn.gov.in) while honoring robots.txt and never bypassing CAPTCHAs.",
            "Supports PDF Government Order extraction (pypdf), scanned circular OCR (pytesseract), and structured CSV/JSON uploads.",
            "Blocks automatic publication of material eligibility or subsidy changes — presenting side-by-side Current vs. Proposed diffs for human Administrator approval and version archiving.",
        ],
    },
]

NAVY = colors.HexColor("#0B2545")
ROYAL = colors.HexColor("#1E5AA8")
LIGHT_BG = colors.HexColor("#EBF2FA")
SLATE = colors.HexColor("#334155")
MUTED = colors.HexColor("#64748B")
BORDER = colors.HexColor("#CBD5E1")
AMBER_BG = colors.HexColor("#FEF3C7")
AMBER_TXT = colors.HexColor("#92400E")


def draw_page_chrome(canvas, doc):
    """Draws consistent Digital Governance header rule and footer with page number."""
    canvas.saveState()
    w, h = A4

    # Top accent bar
    canvas.setFillColor(NAVY)
    canvas.rect(0, h - 8 * mm, w, 8 * mm, stroke=0, fill=1)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 7.5)
    canvas.drawString(
        15 * mm,
        h - 5.3 * mm,
        "TN RURAL GOVERNMENT SCHEME AI RECOMMENDER  |  PROJECT SHOWCASE",
    )
    canvas.drawRightString(w - 15 * mm, h - 5.3 * mm, "ALL 38 TN DISTRICTS  |  70+ VERIFIED SCHEMES")

    # Footer bar
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.5)
    canvas.line(15 * mm, 12 * mm, w - 15 * mm, 12 * mm)
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 7.5)
    canvas.drawString(
        15 * mm,
        7.5 * mm,
        "Independent Informational Engineering Prototype — Not an Official Government Portal",
    )
    canvas.drawRightString(w - 15 * mm, 7.5 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build_scaled_image(img_path: Path, max_w_pt: float, max_h_pt: float) -> Table:
    with PILImage.open(img_path) as im:
        px_w, px_h = im.size
    scale = min(max_w_pt / px_w, max_h_pt / px_h)
    disp_w = px_w * scale
    disp_h = px_h * scale
    rl_img = Image(str(img_path), width=disp_w, height=disp_h)

    framed = Table([[rl_img]], colWidths=[disp_w + 4])
    framed.setStyle(
        TableStyle([
            ("BOX", (0, 0), (-1, -1), 0.9, BORDER),
            ("BACKGROUND", (0, 0), (-1, -1), colors.white),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 2),
            ("RIGHTPADDING", (0, 0), (-1, -1), 2),
            ("TOPPADDING", (0, 0), (-1, -1), 2),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ])
    )
    return framed


def generate_pdf(output_path: Path):
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "HeroTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=25,
        textColor=colors.white,
        alignment=0,
    )
    sub_hero_style = ParagraphStyle(
        "HeroSub",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#DBEAFE"),
    )
    h1_style = ParagraphStyle(
        "SecH1",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=18,
        textColor=NAVY,
        spaceBefore=4,
        spaceAfter=4,
    )
    tag_style = ParagraphStyle(
        "TagStyle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10,
        textColor=ROYAL,
    )
    body_style = ParagraphStyle(
        "BodyClean",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.3,
        leading=13.2,
        textColor=SLATE,
    )
    bullet_style = ParagraphStyle(
        "BulletClean",
        parent=body_style,
        leftIndent=10,
        spaceBefore=2,
        spaceAfter=2,
    )
    disclaimer_style = ParagraphStyle(
        "Disclaimer",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.2,
        leading=11.5,
        textColor=AMBER_TXT,
    )

    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        leftMargin=15 * mm,
        rightMargin=15 * mm,
        topMargin=14 * mm,
        bottomMargin=16 * mm,
        title="AI-Based Tamil Nadu Rural Government Scheme Recommender System - Project Showcase",
        author="Senior AI/ML & Full-Stack Engineering Prototype",
    )

    usable_w = A4[0] - 30 * mm
    story = []

    # ==================== PAGE 1: COVER & PROJECT DETAILS ====================
    hero_box = Table(
        [
            [Paragraph("AI-Based Tamil Nadu Rural Government<br/>Scheme Recommender System", title_style)],
            [
                Paragraph(
                    "Bilingual (English &amp; Tamil) Hybrid Deterministic + Explainable AI Digital Governance Platform "
                    "Helping Rural and Urban Citizens Across All 38 Districts Discover Verified State &amp; Central Welfare Schemes",
                    sub_hero_style,
                )
            ],
        ],
        colWidths=[usable_w],
    )
    hero_box.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), NAVY),
            ("LEFTPADDING", (0, 0), (-1, -1), 16),
            ("RIGHTPADDING", (0, 0), (-1, -1), 16),
            ("TOPPADDING", (0, 0), (0, 0), 16),
            ("BOTTOMPADDING", (0, -1), (-1, -1), 16),
        ])
    )
    story.append(hero_box)
    story.append(Spacer(1, 5 * mm))

    # KPI Strip
    kpi_cells = [
        ["38 Districts", "70 Verified Schemes", "18 Welfare Sectors", "0.9761 ROC-AUC", "14 / 14 Tests"],
        ["Taluk/Block/Village", "State & Central (EN+TA)", "Agri to Social Security", "Random Forest Ranker", "Unit, API & Security"],
    ]
    kpi_tbl = Table(kpi_cells, colWidths=[usable_w / 5.0] * 5)
    kpi_tbl.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
            ("BOX", (0, 0), (-1, -1), 0.8, ROYAL),
            ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 10.5),
            ("TEXTCOLOR", (0, 0), (-1, 0), NAVY),
            ("FONTNAME", (0, 1), (-1, 1), "Helvetica"),
            ("FONTSIZE", (0, 1), (-1, 1), 7.8),
            ("TEXTCOLOR", (0, 1), (-1, 1), SLATE),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ])
    )
    story.append(kpi_tbl)
    story.append(Spacer(1, 5 * mm))

    story.append(Paragraph("1. Project Executive Overview", h1_style))
    story.append(
        Paragraph(
            "Citizens across rural and urban Tamil Nadu often miss critical welfare schemes due to fragmented portals, "
            "complex statutory eligibility rules, and language barriers. This full-stack AI platform combines a "
            "<b>100% deterministic statutory eligibility rule engine</b> with <b>Explainable AI (XAI)</b>, "
            "<b>Indic TF-IDF + Random Forest/Decision Tree ranking</b>, <b>Family Welfare Intelligence</b>, a "
            "<b>Smart Document Checklist Generator</b>, a <b>Grounded Tamil/English/Hindi RAG Chatbot</b>, and a "
            "<b>Human-in-the-Loop Source Verification &amp; Scheduled Monitoring Engine</b>.",
            body_style,
        )
    )
    story.append(Spacer(1, 4 * mm))

    story.append(Paragraph("2. Full-Stack & AI/ML Technology Architecture", h1_style))
    th_style = ParagraphStyle(
        "TblHead", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.4, leading=11, textColor=colors.white
    )
    td_key_style = ParagraphStyle(
        "TblKey", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.2, leading=11.2, textColor=NAVY
    )
    td_val_style = ParagraphStyle(
        "TblVal", parent=styles["Normal"], fontName="Helvetica", fontSize=8.2, leading=11.4, textColor=SLATE
    )
    stack_raw = [
        ("Frontend &amp; UX", "React 18, Vite, Tailwind CSS (White &amp; Dark-Blue Digital Governance Theme), Recharts, Noto Sans Tamil, Bilingual EN/TA Switcher, Web Speech Voice Input (15 Responsive Pages)"),
        ("Backend REST API", "Python 3.12, FastAPI, Pydantic v2 Validation, OpenAPI/Swagger, Role-Based Access Control (Citizen / Verifier / Admin)"),
        ("Database Architecture", "PostgreSQL 16 Relational Schema (11 Normalized Tables, GIN JSONB Indexes, Version Snapshots, Audit Logs) + Zero-Setup Windows SQLite Compatibility"),
        ("Hybrid AI/ML Engine", "Mandatory Deterministic Rule Gate + Indic-Safe TF-IDF Cosine Similarity + Scikit-Learn Random Forest (92.70% Acc, 0.9761 ROC-AUC) &amp; Decision Tree + Bilingual XAI Proofs"),
        ("Multilingual Chatbot", "Grounded Retrieval-Augmented Generation (RAG) in Tamil Unicode, English &amp; Hindi with Concept Bridge &amp; Zero-Fabrication Guardrails"),
        ("Data Governance", "Compliant Scraper (Requests/BS4 + robots.txt, Zero CAPTCHA Bypass), data.gov.in OGD Client, PDF G.O. Parser (pypdf), OCR (pytesseract), APScheduler Monitor &amp; Diff Approval Queue"),
        ("Privacy &amp; Security", "260k-Iteration PBKDF2-HMAC-SHA256 Hashing, JWT Auth, Fernet AES PII Encryption at Rest, Automatic 12-Digit Aadhaar Rejection Guard"),
    ]
    stack_rows = [[Paragraph("Architectural Layer", th_style), Paragraph("Technologies &amp; Engineering Implementation", th_style)]] + [
        [Paragraph(k, td_key_style), Paragraph(v, td_val_style)] for k, v in stack_raw
    ]
    stack_tbl = Table(stack_rows, colWidths=[38 * mm, usable_w - 38 * mm])
    stack_tbl.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8.3),
            ("LEADING", (0, 0), (-1, -1), 11.5),
            ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
            ("TEXTCOLOR", (0, 1), (0, -1), NAVY),
            ("TEXTCOLOR", (1, 1), (1, -1), SLATE),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
            ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ])
    )
    story.append(stack_tbl)
    story.append(Spacer(1, 5 * mm))

    story.append(Paragraph("3. Supervised ML Evaluation Summary (8,000 Citizen-Scheme Pairs)", h1_style))
    ml_rows = [
        ["Model", "Accuracy", "Precision", "Recall", "F1-Score", "ROC-AUC", "Statutory Rule Override"],
        ["Decision Tree Classifier", "89.45%", "71.38%", "60.84%", "65.69%", "0.9109", "0.00% (Hard-Gated)"],
        ["Random Forest Ensemble", "92.70%", "71.63%", "92.77%", "80.84%", "0.9761", "0.00% (Hard-Gated)"],
    ]
    ml_tbl = Table(ml_rows, colWidths=[42 * mm, 20 * mm, 20 * mm, 19 * mm, 20 * mm, 20 * mm, usable_w - 141 * mm])
    ml_tbl.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), ROYAL),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, 2), (-1, 2), "Helvetica-Bold"),
            ("BACKGROUND", (0, 2), (-1, 2), colors.HexColor("#ECFDF5")),
            ("FONTSIZE", (0, 0), (-1, -1), 8.2),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ])
    )
    story.append(ml_tbl)
    story.append(Spacer(1, 5 * mm))

    disc_tbl = Table(
        [[
            Paragraph(
                "IMPORTANT PROTOTYPE NOTICE: This application is an independent informational and academic engineering "
                "prototype and is NOT an official Tamil Nadu or Government of India portal. No Aadhaar numbers are collected. "
                "Final scheme eligibility and benefit approval rest solely with the respective government department.",
                disclaimer_style,
            )
        ]],
        colWidths=[usable_w],
    )
    disc_tbl.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), AMBER_BG),
            ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor("#F59E0B")),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ])
    )
    story.append(disc_tbl)

    # ==================== PAGES 2–7: LIVE WEBSITE PHOTOS ====================
    for spec in SCREENSHOT_SPECS:
        dest_img = SCREENSHOTS_DIR / spec["dest_name"]
        shutil.copy2(spec["src"], dest_img)

        story.append(PageBreak())
        story.append(Paragraph(spec["section_tag"], tag_style))
        story.append(Paragraph(spec["title"], h1_style))
        story.append(Spacer(1, 2 * mm))

        # Fit screenshot cleanly on A4 while leaving comfortable room for feature callouts below
        img_table = build_scaled_image(dest_img, max_w_pt=usable_w - 6, max_h_pt=155 * mm)
        story.append(img_table)
        story.append(Spacer(1, 4 * mm))

        bullet_rows = [[Paragraph("<b>Key Engineering &amp; UI Highlights Shown Above:</b>", body_style)]]
        for hl in spec["highlights"]:
            bullet_rows.append([Paragraph(f"&bull; {hl}", bullet_style)])

        callout = Table(bullet_rows, colWidths=[usable_w])
        callout.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
                ("BOX", (0, 0), (-1, -1), 0.6, BORDER),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (0, 0), 7),
                ("BOTTOMPADDING", (0, -1), (-1, -1), 7),
            ])
        )
        story.append(callout)

    doc.build(story, onFirstPage=draw_page_chrome, onLaterPages=draw_page_chrome)


def main():
    root_pdf = ROOT_DIR / "TN_Scheme_Recommender_Project_Showcase.pdf"
    docs_pdf = ROOT_DIR / "docs" / "TN_Scheme_Recommender_Project_Showcase.pdf"
    generate_pdf(root_pdf)
    shutil.copy2(root_pdf, docs_pdf)
    print(f"Generated PDF: {root_pdf} ({root_pdf.stat().st_size:,} bytes)")
    print(f"Copied PDF to: {docs_pdf}")
    print(f"Saved 6 PNG screenshots in: {SCREENSHOTS_DIR}")


if __name__ == "__main__":
    main()
