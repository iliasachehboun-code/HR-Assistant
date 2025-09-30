import os
import smtplib
import ssl
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 465  # SSL
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_APP_PASSWORD = os.getenv("SENDER_APP_PASSWORD")
APP_NAME = os.getenv("APP_NAME", "HR Assistant")

def send_email(to_email: str, subject: str, html: str, text: str | None = None):
    if not (SENDER_EMAIL and SENDER_APP_PASSWORD):
        raise RuntimeError("SENDER_EMAIL ou SENDER_APP_PASSWORD manquant dans .env")

    msg = EmailMessage()
    msg["From"] = f"{APP_NAME} <{SENDER_EMAIL}>"
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.set_content(text or " ")
    msg.add_alternative(html, subtype="html")

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, context=context) as server:
        server.login(SENDER_EMAIL, SENDER_APP_PASSWORD)
        server.send_message(msg)

def send_approval_request_email(hr_email: str, employee_name: str, employee_id: str,
                                days: int, remaining: int, approval_url: str):
    subject = f"[Leave Request] {employee_name} ({employee_id}) requests {days} day(s)"
    html = f"""
    <h2>Holiday Request Approval</h2>
    <p><b>Employee:</b> {employee_name} ({employee_id})</p>
    <p><b>Requested days:</b> {days}</p>
    <p><b>Remaining balance:</b> {remaining}</p>
    <p>Please review and approve/disapprove here:<br>
       <a href="{approval_url}">{approval_url}</a></p>
    """
    send_email(hr_email, subject, html)

def send_employee_result_email(employee_email: str, employee_name: str,
                               status: str, days: int, remaining: int):
    subject = f"[Leave Request] {status.capitalize()}"
    html = f"""
    <h2>Your holiday request</h2>
    <p>Hi {employee_name},</p>
    <p>Your request for <b>{days} day(s)</b> has been <b>{status}</b>.</p>
    <p><b>Remaining balance:</b> {remaining}</p>
    <p>Regards,<br>{APP_NAME}</p>
    """
    send_email(employee_email, subject, html)
