from dotenv import load_dotenv
import os
import re
import requests
import base64
from flask import Flask, render_template, request, send_file
import pdfplumber
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mailjet_rest import Client
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm

app = Flask(__name__)

# ---------------- CONFIG ----------------
load_dotenv()
MAILJET_API_KEY = os.getenv("MAILJET_API_KEY")
MAILJET_SECRET_KEY = os.getenv("MAILJET_SECRET_KEY")
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_NAME = os.getenv("SENDER_NAME")

UPLOAD_FOLDER = "uploads"
STATIC_FOLDER = "static"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(STATIC_FOLDER, exist_ok=True)

TECH_SKILLS = {
    "python","java","javascript","react","angular","vue","html","css","node","express",
    "flask","django","sql","mysql","postgres","mongodb","redis","api","rest","graphql",
    "aws","azure","gcp","docker","kubernetes","git","c","c++","csharp","php","ruby",
    "typescript","pandas","numpy","tensorflow","keras","ml","machine","learning","nlp",
    "data","excel","powerbi","tableau","spark","hadoop","etl","devops","linux","bash",
    "shell","selenium","pytest","unittest","ci","cd","reactjs","nextjs","spring","hibernate"
}

# ---------------- HELPERS ----------------
def extract_text_from_pdf(path):
    text = ""
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text.strip()

def extract_email_from_text(text):
    m = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    return m.group(0) if m else None

def extract_email_from_filename(filename):
    m = re.search(r"([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})", filename)
    return m.group(0) if m else None

def tokenize(text):
    return re.findall(r"[A-Za-z\+\#\d]+", (text or "").lower())

def pick_job_skills(tokens):
    skills = [t for t in tokens if t in TECH_SKILLS]
    if not skills:
        skills = [t for t in tokens if len(t) > 2][:20]
    return skills

def clean_list(tokens):
    stopwords = {"and","or","in","for","with","the","to","of","a","an"}
    seen = set()
    cleaned = []
    for t in tokens:
        if len(t) > 1 and t not in stopwords and t not in seen:
            cleaned.append(t.capitalize())
            seen.add(t)
    return cleaned

# ---------------- Improved Resume Generator ----------------
def generate_professional_improved_resume(candidate_name, candidate_email, title,
                                          orig_summary, orig_skills, orig_experience,
                                          orig_education, missing_skills, out_path):
    styles = getSampleStyleSheet()
    h_style = ParagraphStyle("h_style", parent=styles["Heading2"], spaceAfter=6, fontSize=12)
    normal = styles["Normal"]
    normal.spaceAfter = 6

    doc = SimpleDocTemplate(out_path, pagesize=A4,
                            rightMargin=20*mm, leftMargin=20*mm,
                            topMargin=20*mm, bottomMargin=20*mm)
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
    skills_table_data, row = [], []
    for i, sk in enumerate(combined_skills, 1):
        row.append(Paragraph(sk, normal))
        if i % 4 == 0:
            skills_table_data.append(row)
            row = []
    if row:
        skills_table_data.append(row)
    if skills_table_data:
        t = Table(skills_table_data, hAlign="LEFT")
        t.setStyle(TableStyle([("VALIGN", (0,0), (-1,-1), "MIDDLE")]))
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

# ---------------- Chart ----------------
def generate_chart(results):
    names = [r["name"] for r in results]
    scores = [r["score"] for r in results]

    # ✅ Red for Not Selected (<70), Green for Selected
    colors = ['#28a745' if r["score"] >= 70 else '#dc3545' for r in results]

    plt.figure(figsize=(7, 3.6))
    bars = plt.barh(names, scores, color=colors, edgecolor="black")
    plt.xlabel("Score (%)")
    plt.xlim(0, 100)
    plt.title("Resume Ranking Chart")

    for bar, score in zip(bars, scores):
        plt.text(score + 1, bar.get_y() + bar.get_height()/2,
                 f"{score}%", va="center", fontsize=9)
    chart_path = os.path.join(STATIC_FOLDER, "ranking_chart.png")
    plt.tight_layout()
    plt.savefig(chart_path, bbox_inches="tight")
    plt.close()
    return "/static/ranking_chart.png"

# ---------------- YouTube Helper ----------------
def youtube_links_for_skills(missing_skills):
    links = []
    for skill in missing_skills[:3]:
        query = skill.replace(" ", "+") + "+tutorial"
        try:
            html = requests.get("https://www.youtube.com/results?search_query=" + query,
                                headers={"User-Agent": "Mozilla/5.0"}, timeout=6).text
            video_ids = re.findall(r"watch\?v=([A-Za-z0-9_\-]{11})", html)
            if video_ids:
                links.append("https://www.youtube.com/watch?v=" + video_ids[0])
        except Exception:
            continue
    return links

# ---------------- Mailjet ----------------
def send_email_mailjet(recipient, subject, plain_text, html_part=None, attachment_path=None):
    try:
        client = Client(auth=(MAILJET_API_KEY, MAILJET_SECRET_KEY), version="v3.1")

        message = {
            "From": {"Email": SENDER_EMAIL, "Name": SENDER_NAME},
            "ReplyTo": {"Email": "careerhub_team@outlook.com", "Name": "CareerHub AI"},
            "To": [{"Email": recipient}],
            "Subject": subject,
            "TextPart": plain_text,
        }

        if html_part:
            message["HTMLPart"] = html_part

        if attachment_path and os.path.exists(attachment_path):
            with open(attachment_path, "rb") as f:
                data = f.read()
            encoded = base64.b64encode(data).decode("ascii")
            message["Attachments"] = [{
                "ContentType": "application/pdf",
                "Filename": os.path.basename(attachment_path),
                "Base64Content": encoded
            }]

        data = {"Messages": [message]}
        res = client.send.create(data=data)
        print(f"MailJet response ({recipient}):", res.status_code, res.json())

        if res.status_code in (200, 201):
            if res.json()["Messages"][0]["Status"] == "success":
                return True
        return False
    except Exception as e:
        print("Mail sending error:", e)
        return False

# ---------------- ROUTES ----------------
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    job_desc = request.form.get("job_description", "")
    resumes = request.files.getlist("resumes")

    job_tokens = tokenize(job_desc)
    job_skills = pick_job_skills(job_tokens)
    results = []
    combined_missing = []

    for file in resumes:
        filename = file.filename
        name = os.path.splitext(filename)[0]
        path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(path)

        try:
            text = extract_text_from_pdf(path)
            email = extract_email_from_text(text) or extract_email_from_filename(filename)
        except Exception:
            text = ""
            email = extract_email_from_filename(filename)
        if not email:
            email = "kusumabhajantri350@gmail.com"

        resume_tokens = tokenize(text)
        matched = [s for s in job_skills if s in resume_tokens]
        missing = [s for s in job_skills if s not in resume_tokens]
        score = round((len(matched)/len(job_skills)*100), 2) if job_skills else 0.0

        results.append({
            "name": name,
            "score": score,
            "matched": clean_list(matched),
            "missing": clean_list(missing),
            "email": email,
            "improved_filename": None,
            "email_status": {"sent": False, "message": "Pending"}
        })

    results.sort(key=lambda x: x["score"], reverse=True)

    for r in results:
        if r["score"] >= 70:
            subject = "🎉 Congratulations! Your Resume Has Been Selected"
            body = (f"Dear {r['name']},\n\n"
                    "Congratulations — your resume has been shortlisted!\n"
                    "Your skills match our job description very well.\n\n"
                    "Best regards,\nCareerHub AI Team")
            ok = send_email_mailjet(r["email"], subject, body)
            r["email_status"] = {"sent": ok, "message": "Sent" if ok else "Failed"}
        else:
            improved_filename = f"improved_{r['name']}.pdf"
            improved_path = os.path.join(UPLOAD_FOLDER, improved_filename)
            generate_professional_improved_resume(
                candidate_name=r["name"], candidate_email=r["email"], title="",
                orig_summary="", orig_skills=r["matched"], orig_experience=[],
                orig_education="", missing_skills=r["missing"], out_path=improved_path
            )
            r["improved_filename"] = improved_filename

            yt_links = youtube_links_for_skills(r["missing"])
            combined_missing += r["missing"]

            html_links = "".join([f'<p><a href="{l}" target="_blank">{l}</a></p>' for l in yt_links])
            html_body = f"""
            <p>Dear {r['name']},</p>
            <p>Thank you for applying. After review, your resume was not selected this time.</p>
            <p><b>Skill gaps identified:</b> {', '.join(r['missing']) if r['missing'] else 'None'}</p>
            <p>We’ve attached an improved resume PDF for your reference.</p>
            <p><b>Recommended YouTube tutorials:</b><br>{html_links}</p>
            <p>Best of luck,<br>CareerHub AI Team</p>
            """
            plain_body = re.sub("<[^<]+?>", "", html_body)
            ok = send_email_mailjet(
                r["email"],
                "Resume Feedback & Improvement Suggestions",
                plain_body,
                html_part=html_body,
                attachment_path=improved_path
            )
            r["email_status"] = {"sent": ok, "message": "Sent" if ok else "Failed"}

    youtube_links = youtube_links_for_skills(list(dict.fromkeys(combined_missing)))
    chart_path = generate_chart(results)
    return render_template("dashboard.html", results=results, chart_path=chart_path,
                           youtube_links=youtube_links, job_desc=job_desc)

@app.route("/download/<filename>")
def download(filename):
    path = os.path.join(UPLOAD_FOLDER, filename)
    if os.path.exists(path):
        return send_file(path, as_attachment=True)
    return "File not found", 404

if __name__ == "__main__":
    app.run(debug=True)  