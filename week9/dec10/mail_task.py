from celery_app import celery
import smtplib
import time
from email.message import EmailMessage

# MailHog catches every email sent to it (nothing leaves your machine).
# SMTP port 1025 -> receives mail, http://localhost:8025 -> web inbox to view it
SMTP_HOST = 'localhost'
SMTP_PORT = 1025


@celery.task
def send_email(to, subject, body):
    time.sleep(5)  # Pretend the mail server is slow

    msg = EmailMessage()
    msg['From'] = 'noreply@mad2demo.com'
    msg['To'] = to
    msg['Subject'] = subject
    msg.set_content(body)

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
        server.send_message(msg)

    return f"Email sent to {to}"
