
import os
import base64
from dotenv import load_dotenv
from mailjet_rest import Client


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