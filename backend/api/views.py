import os
import re
import requests

from django.conf import settings
from django.shortcuts import render
from django.http import HttpResponse, FileResponse, Http404, JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .parser import (
    extract_text_from_pdf,
    extract_email_from_text,
    extract_email_from_filename,
    tokenize,
    pick_job_skills,
    clean_list,
)
from .chart_service import generate_chart
from .resume_service import generate_professional_improved_resume
from .email_service import send_email_mailjet
from .mongo_service import save_analysis

UPLOAD_FOLDER = os.path.join(settings.BASE_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def youtube_links_for_skills(missing_skills):
    cards = []
    for skill in missing_skills[:3]:
        query = skill.replace(" ", "+") + "+tutorial"
        try:
            html = requests.get(
                "https://www.youtube.com/results?search_query=" + query,
                headers={"User-Agent": "Mozilla/5.0"}, timeout=6,
            ).text
            video_ids = re.findall(r"watch\?v=([A-Za-z0-9_\-]{11})", html)
            if video_ids:
                vid = video_ids[0]
                cards.append({
                    "skill": skill,
                    "watch": "https://www.youtube.com/watch?v=" + vid,
                    "thumbnail": "https://img.youtube.com/vi/" + vid + "/hqdefault.jpg",
                })
        except Exception:
            continue
    return cards

def home(request):
    return render(request, "index.html")

def react_home(request):
    return render(request, "react_app.html")


def analyze(request):
    if request.method != "POST":
        return HttpResponse("Invalid Request")

    job_desc = request.POST.get("job_description", "")
    resumes = request.FILES.getlist("resumes")

    job_tokens = tokenize(job_desc)
    job_skills = pick_job_skills(job_tokens)
    results = []
    combined_missing = []

    for f in resumes:
        filename = f.name
        name = os.path.splitext(filename)[0]
        path = os.path.join(UPLOAD_FOLDER, filename)

        with open(path, "wb+") as dest:
            for chunk in f.chunks():
                dest.write(chunk)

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
        score = round((len(matched) / len(job_skills) * 100), 2) if job_skills else 0.0

        results.append({
            "name": name,
            "score": score,
            "matched": clean_list(matched),
            "missing": clean_list(missing),
            "email": email,
            "improved_filename": None,
            "email_status": {"sent": False, "message": "Pending"},
        })

    results.sort(key=lambda x: x["score"], reverse=True)

    for r in results:
        if r["score"] >= 70:
            subject = "🎉 Congratulations! Your Resume Has Been Selected"
            body = (
                f"Dear {r['name']},\n\n"
                "Congratulations — your resume has been shortlisted!\n"
                "Your skills match our job description very well.\n\n"
                "Best regards,\nCareerHub AI Team"
            )
            ok = send_email_mailjet(r["email"], subject, body)
            r["email_status"] = {"sent": ok, "message": "Sent" if ok else "Failed"}
        else:
            improved_filename = f"improved_{r['name']}.pdf"
            improved_path = os.path.join(UPLOAD_FOLDER, improved_filename)
            generate_professional_improved_resume(
                candidate_name=r["name"], candidate_email=r["email"], title="",
                orig_summary="", orig_skills=r["matched"], orig_experience=[],
                orig_education="", missing_skills=r["missing"], out_path=improved_path,
            )
            r["improved_filename"] = improved_filename

            yt_links = youtube_links_for_skills(r["missing"])
            combined_missing += r["missing"]

            html_links = "".join(
                [f'<p><a href="{l}" target="_blank">{l}</a></p>' for l in yt_links]
            )
            html_body = f"""
            <p>Dear {r['name']},</p>
            <p>Thank you for applying. After review, your resume was not selected this time.</p>
            <p><b>Skill gaps identified:</b> {', '.join(r['missing']) if r['missing'] else 'None'}</p>
            <p>We've attached an improved resume PDF for your reference.</p>
            <p><b>Recommended YouTube tutorials:</b><br>{html_links}</p>
            <p>Best of luck,<br>CareerHub AI Team</p>
            """
            plain_body = re.sub("<[^<]+?>", "", html_body)
            ok = send_email_mailjet(
                r["email"], "Resume Feedback & Improvement Suggestions",
                plain_body, html_part=html_body, attachment_path=improved_path,
            )
            r["email_status"] = {"sent": ok, "message": "Sent" if ok else "Failed"}

    youtube_cards = youtube_links_for_skills(list(dict.fromkeys(combined_missing)))

    chart_path = generate_chart(results)

    selected_resumes = [r for r in results if r["score"] >= 70]
    unselected_resumes = [r for r in results if r["score"] < 70]
    save_analysis(job_desc, results)

    return render(request, "dashboard.html", {
        "results": results,
        "chart_path": chart_path,
        "youtube_links": youtube_cards,
        "job_desc": job_desc,
        "selected_resumes": selected_resumes,
        "unselected_resumes": unselected_resumes,
    })


def download_resume(request, filename):
    path = os.path.join(UPLOAD_FOLDER, filename)
    if os.path.exists(path):
        return FileResponse(open(path, "rb"), as_attachment=True, filename=filename)
    raise Http404("File not found")


@csrf_exempt
def analyze_api(request):
    if request.method != "POST":
        return JsonResponse({"error": "Invalid Request"}, status=400)

    job_desc = request.POST.get("job_description", "")
    resumes = request.FILES.getlist("resumes")

    job_tokens = tokenize(job_desc)
    job_skills = pick_job_skills(job_tokens)
    results = []
    combined_missing = []

    for f in resumes:
        filename = f.name
        name = os.path.splitext(filename)[0]
        path = os.path.join(UPLOAD_FOLDER, filename)

        with open(path, "wb+") as dest:
            for chunk in f.chunks():
                dest.write(chunk)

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
        score = round((len(matched) / len(job_skills) * 100), 2) if job_skills else 0.0

        results.append({
            "name": name,
            "score": score,
            "matched": clean_list(matched),
            "missing": clean_list(missing),
            "email": email,
            "improved_filename": None,
            "email_status": {"sent": False, "message": "Pending"},
        })

    results.sort(key=lambda x: x["score"], reverse=True)

    for r in results:
        if r["score"] >= 70:
            subject = "🎉 Congratulations! Your Resume Has Been Selected"
            body = (
                f"Dear {r['name']},\n\n"
                "Congratulations — your resume has been shortlisted!\n"
                "Your skills match our job description very well.\n\n"
                "Best regards,\nCareerHub AI Team"
            )
            ok = send_email_mailjet(r["email"], subject, body)
            r["email_status"] = {"sent": ok, "message": "Sent" if ok else "Failed"}
        else:
            improved_filename = f"improved_{r['name']}.pdf"
            improved_path = os.path.join(UPLOAD_FOLDER, improved_filename)
            generate_professional_improved_resume(
                candidate_name=r["name"], candidate_email=r["email"], title="",
                orig_summary="", orig_skills=r["matched"], orig_experience=[],
                orig_education="", missing_skills=r["missing"], out_path=improved_path,
            )
            r["improved_filename"] = improved_filename

            yt_links = youtube_links_for_skills(r["missing"])
            combined_missing += r["missing"]

            html_links = "".join(
                [f'<p><a href="{l}" target="_blank">{l}</a></p>' for l in yt_links]
            )
            html_body = f"""
            <p>Dear {r['name']},</p>
            <p>Thank you for applying. After review, your resume was not selected this time.</p>
            <p><b>Skill gaps identified:</b> {', '.join(r['missing']) if r['missing'] else 'None'}</p>
            <p>We've attached an improved resume PDF for your reference.</p>
            <p><b>Recommended YouTube tutorials:</b><br>{html_links}</p>
            <p>Best of luck,<br>CareerHub AI Team</p>
            """
            plain_body = re.sub("<[^<]+?>", "", html_body)
            ok = send_email_mailjet(
                r["email"], "Resume Feedback & Improvement Suggestions",
                plain_body, html_part=html_body, attachment_path=improved_path,
            )
            r["email_status"] = {"sent": ok, "message": "Sent" if ok else "Failed"}

    youtube_cards = youtube_links_for_skills(list(dict.fromkeys(combined_missing)))

    chart_path = generate_chart(results)
    save_analysis(job_desc, results)

    return JsonResponse({
        "results": results,
        "chart_path": chart_path,
        "youtube_links": youtube_cards,
        "job_desc": job_desc,
    })