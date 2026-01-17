
import smtplib
from email.message import EmailMessage
from datetime import datetime

def send_email_alert(smtp_server, smtp_port, smtp_user, smtp_pass, to_addr, subject, body, log_file=None):
    try:
        msg = EmailMessage()
        msg["From"] = smtp_user
        msg["To"] = to_addr
        msg["Subject"] = subject
        msg.set_content(body)
        with smtplib.SMTP(smtp_server, smtp_port) as s:
            s.starttls()
            s.login(smtp_user, smtp_pass)
            s.send_message(msg)
        line = f"{datetime.utcnow().isoformat()} | SENT | {subject}\n"
    except Exception as e:
        line = f"{datetime.utcnow().isoformat()} | ERROR | {subject} | {e}\n"
    if log_file:
        with open(log_file, "a") as f: f.write(line)
    return line
