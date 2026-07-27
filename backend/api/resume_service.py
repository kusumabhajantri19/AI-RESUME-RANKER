

from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm

# ---------------- Improved Resume Generator ----------------
def generate_professional_improved_resume(candidate_name, candidate_email, title,
                                          orig_summary, orig_skills, orig_experience,
                                          orig_education, missing_skills, out_path):
    styles = getSampleStyleSheet()
    h_style = ParagraphStyle("h_style", parent=styles["Heading2"], spaceAfter=6, fontSize=12)
    normal = styles["Normal"]
    normal.spaceAfter = 6

    doc = SimpleDocTemplate(
        out_path,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm
    )

    elems = []

    header_text = f"<b>{candidate_name}</b><br/>{title or ''}<br/>{candidate_email or ''}"
    elems.append(Paragraph(header_text, styles["Title"]))
    elems.append(Spacer(1, 6))

    summary = orig_summary.strip() if orig_summary else ""
    if not summary:
        summary = "Motivated professional with strong fundamentals and quick learning ability."

    if missing_skills:
        summary += " Focus areas added: " + ", ".join(missing_skills[:6]) + "."

    elems.append(Paragraph("Professional Summary", h_style))
    elems.append(Paragraph(summary, normal))

    combined_skills = list(dict.fromkeys((orig_skills or []) + (missing_skills or [])))

    elems.append(Paragraph("Key Skills", h_style))

    skills_table_data = []
    row = []

    for i, sk in enumerate(combined_skills, 1):
        row.append(Paragraph(sk, normal))
        if i % 4 == 0:
            skills_table_data.append(row)
            row = []

    if row:
        skills_table_data.append(row)

    if skills_table_data:
        t = Table(skills_table_data, hAlign="LEFT")
        t.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
        ]))
        elems.append(t)

    elems.append(Spacer(1, 6))

    elems.append(Paragraph("Education", h_style))
    elems.append(Paragraph(orig_education or "Degree in relevant field", normal))

    elems.append(Spacer(1, 6))

    elems.append(Paragraph("What We Improved", h_style))

    if missing_skills:
        elems.append(Paragraph("Added skills: " + ", ".join(missing_skills), normal))
    else:
        elems.append(Paragraph("Polished and formatted for better presentation.", normal))

    doc.build(elems)

    return out_path