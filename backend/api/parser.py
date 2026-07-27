
import pdfplumber
import re

TECH_SKILLS = {
    "python","java","javascript","react","angular","vue","html","css","node","express",
    "flask","django","sql","mysql","postgres","mongodb","redis","api","rest","graphql",
    "aws","azure","gcp","docker","kubernetes","git","c","c++","csharp","php","ruby",
    "typescript","pandas","numpy","tensorflow","keras","ml","machine","learning","nlp",
    "data","excel","powerbi","tableau","spark","hadoop","etl","devops","linux","bash",
    "shell","selenium","pytest","unittest","ci","cd","reactjs","nextjs","spring","hibernate"
}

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