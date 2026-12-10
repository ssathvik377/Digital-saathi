"""Certificate eligibility checking, issuance, and ReportLab Landscape A4 PDF generation."""

import io
import secrets
from datetime import datetime

import qrcode
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

from services import get_modules_with_progress

COURSE_NAME = "Digital Literacy for Senior Citizens"
PASSING_SCORE_PCT = 70


def evaluate_certificate_eligibility(conn, learner_id):
    """Verify all 3 server-side completion rules: 6 categories, all lessons, and >=70% assessment."""
    modules = get_modules_with_progress(conn, learner_id, lang="en")
    total_categories = len(modules)
    completed_categories = sum(1 for m in modules if m["total_lessons"] > 0 and m["completed_lessons"] == m["total_lessons"])
    total_lessons = sum(m["total_lessons"] for m in modules)
    completed_lessons = sum(m["completed_lessons"] for m in modules)

    best_row = conn.execute(
        "SELECT MAX(percentage) AS best_pct FROM assessment_attempts WHERE learner_id = ?",
        (learner_id,),
    ).fetchone()
    best_assessment_pct = int(best_row["best_pct"]) if (best_row and best_row["best_pct"] is not None) else 0

    all_categories_done = total_categories >= 6 and completed_categories == total_categories
    all_lessons_done = total_lessons > 0 and completed_lessons == total_lessons
    passed_assessment = best_assessment_pct >= PASSING_SCORE_PCT

    eligible = bool(all_categories_done and all_lessons_done and passed_assessment)

    existing_cert = conn.execute(
        "SELECT * FROM certificates WHERE learner_id = ?",
        (learner_id,),
    ).fetchone()

    return {
        "eligible": eligible,
        "all_categories_done": all_categories_done,
        "all_lessons_done": all_lessons_done,
        "passed_assessment": passed_assessment,
        "total_categories": total_categories,
        "completed_categories": completed_categories,
        "total_lessons": total_lessons,
        "completed_lessons": completed_lessons,
        "best_assessment_pct": best_assessment_pct,
        "passing_score_pct": PASSING_SCORE_PCT,
        "certificate": dict(existing_cert) if existing_cert else None,
    }


def issue_or_get_certificate(conn, learner_id):
    """Issue a unique certificate once all conditions are met (idempotent: max 1 per user)."""
    status = evaluate_certificate_eligibility(conn, learner_id)
    if not status["eligible"]:
        return None, status

    if status["certificate"]:
        return status["certificate"], status

    learner = conn.execute("SELECT id, name FROM learners WHERE id = ?", (learner_id,)).fetchone()
    if not learner:
        return None, status

    year = datetime.utcnow().year
    cert_id = f"DS-{year}-{secrets.token_hex(4).upper()}"
    download_token = secrets.token_urlsafe(24)

    conn.execute(
        """
        INSERT INTO certificates (learner_id, certificate_id, download_token, student_name, course_name, final_score)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            learner_id,
            cert_id,
            download_token,
            learner["name"],
            COURSE_NAME,
            status["best_assessment_pct"],
        ),
    )
    conn.commit()
    issued = conn.execute("SELECT * FROM certificates WHERE learner_id = ?", (learner_id,)).fetchone()
    status["certificate"] = dict(issued)
    return status["certificate"], status


def generate_qr_image(url):
    """Generate an in-memory PNG QR code image for the verification URL."""
    qr = qrcode.QRCode(version=2, box_size=8, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0A3D8F", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf


def generate_certificate_pdf(cert_record, verify_url):
    """Render a Landscape A4 blue-and-gold PDF certificate with ReportLab + QR code."""
    buffer = io.BytesIO()
    width, height = landscape(A4)  # 841.89 x 595.27 pts
    c = canvas.Canvas(buffer, pagesize=landscape(A4))

    royal_blue = colors.HexColor("#0A3D8F")
    navy_dark = colors.HexColor("#072657")
    rich_gold = colors.HexColor("#C59B27")
    soft_cream = colors.HexColor("#FAF8F2")
    charcoal = colors.HexColor("#1A1F2B")
    muted_gray = colors.HexColor("#4B5563")

    # Background Cream Canvas
    c.setFillColor(soft_cream)
    c.rect(0, 0, width, height, fill=1, stroke=0)

    # Outer Royal Blue Border + Inner Gold Border
    c.setStrokeColor(royal_blue)
    c.setLineWidth(8)
    c.rect(24, 24, width - 48, height - 48, fill=0, stroke=1)

    c.setStrokeColor(rich_gold)
    c.setLineWidth(2.5)
    c.rect(38, 38, width - 76, height - 76, fill=0, stroke=1)

    # Decorative Corner Gold Squares
    for cx, cy in [(38, 38), (width - 52, 38), (38, height - 52), (width - 52, height - 52)]:
        c.setFillColor(rich_gold)
        c.rect(cx, cy, 14, 14, fill=1, stroke=0)

    # Top Blue Header Ribbon & Vector Digital Saathi Logo
    c.setFillColor(royal_blue)
    c.roundRect(width / 2 - 155, height - 108, 310, 44, 10, fill=1, stroke=0)

    # Vector Emblem Circle on Ribbon
    logo_x = width / 2 - 122
    logo_y = height - 86
    c.setFillColor(rich_gold)
    c.circle(logo_x, logo_y, 14, fill=1, stroke=0)
    c.setFillColor(royal_blue)
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(logo_x, logo_y - 4, "DS")

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 15)
    c.drawString(logo_x + 24, logo_y - 5, "DIGITAL SAATHI")

    # Certificate Title
    c.setFillColor(navy_dark)
    c.setFont("Helvetica-Bold", 30)
    c.drawCentredString(width / 2, height - 160, "CERTIFICATE OF COMPLETION")

    # Gold Accent Divider
    c.setStrokeColor(rich_gold)
    c.setLineWidth(2.2)
    c.line(width / 2 - 190, height - 174, width / 2 + 190, height - 174)

    # Presentation Line
    c.setFillColor(muted_gray)
    c.setFont("Helvetica", 15)
    c.drawCentredString(width / 2, height - 210, "This certificate is proudly presented to")

    # Student Full Name
    student_name = str(cert_record["student_name"]).strip()
    c.setFillColor(royal_blue)
    c.setFont("Helvetica-Bold", 32)
    c.drawCentredString(width / 2, height - 256, student_name)

    # Name Underline
    c.setStrokeColor(rich_gold)
    c.setLineWidth(1.5)
    c.line(width / 2 - 210, height - 268, width / 2 + 210, height - 268)

    # Program Completion Text
    c.setFillColor(charcoal)
    c.setFont("Helvetica", 14)
    c.drawCentredString(
        width / 2,
        height - 302,
        "For successfully completing the Digital Literacy for Senior Citizens program through Digital Saathi.",
    )

    # Course & Score Highlight Box
    c.setFillColor(colors.white)
    c.setStrokeColor(royal_blue)
    c.setLineWidth(1.2)
    c.roundRect(width / 2 - 265, height - 372, 530, 48, 8, fill=1, stroke=1)

    c.setFillColor(navy_dark)
    c.setFont("Helvetica-Bold", 12)
    c.drawCentredString(
        width / 2,
        height - 344,
        f"Course: {cert_record['course_name']}   |   Final Assessment Score: {cert_record['final_score']}%",
    )
    issued_str = str(cert_record["issued_at"])[:10]
    c.setFillColor(muted_gray)
    c.setFont("Helvetica", 11)
    c.drawCentredString(
        width / 2,
        height - 362,
        f"Certificate ID: {cert_record['certificate_id']}   |   Completion Date: {issued_str}",
    )

    # Bottom Left: Gold Seal + Authorized Signature
    sig_x = 165
    sig_y = 115
    c.setFillColor(rich_gold)
    c.circle(92, sig_y + 10, 26, fill=1, stroke=0)
    c.setFillColor(royal_blue)
    c.circle(92, sig_y + 10, 20, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 8)
    c.drawCentredString(92, sig_y + 12, "VERIFIED")
    c.drawCentredString(92, sig_y + 3, "SAATHI")

    c.setFillColor(navy_dark)
    c.setFont("Helvetica-BoldOblique", 14)
    c.drawCentredString(sig_x + 95, sig_y + 16, "Dr. Ananya Rao")
    c.setStrokeColor(charcoal)
    c.setLineWidth(1)
    c.line(sig_x + 20, sig_y + 8, sig_x + 170, sig_y + 8)
    c.setFillColor(muted_gray)
    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(sig_x + 95, sig_y - 8, "Authorized Signature")
    c.setFont("Helvetica", 9)
    c.drawCentredString(sig_x + 95, sig_y - 21, "Program Director, Digital Saathi")

    # Bottom Right: Verification QR Code
    qr_buf = generate_qr_image(verify_url)
    qr_reader = ImageReader(qr_buf)
    qr_size = 92
    qr_x = width - 165
    qr_y = 78
    c.drawImage(qr_reader, qr_x, qr_y, width=qr_size, height=qr_size)
    c.setFillColor(muted_gray)
    c.setFont("Helvetica", 8.5)
    c.drawCentredString(qr_x + qr_size / 2, qr_y - 12, "Scan to Verify Authenticity")

    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer
