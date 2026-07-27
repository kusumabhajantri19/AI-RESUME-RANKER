
import re
TECH_SKILLS = {
    "python","java","javascript","react","angular","vue","html","css","node","express",
    "flask","django","sql","mysql","postgres","mongodb","redis","api","rest","graphql",
    "aws","azure","gcp","docker","kubernetes","git","c","c++","csharp","php","ruby",
    "typescript","pandas","numpy","tensorflow","keras","ml","machine","learning","nlp",
    "data","excel","powerbi","tableau","spark","hadoop","etl","devops","linux","bash",
    "shell","selenium","pytest","unittest","ci","cd","reactjs","nextjs","spring","hibernate"
}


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