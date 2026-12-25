import os
import smtplib
from email.message import EmailMessage

SETTINGS = ("SMTP_USER", "SMTP_PASSWORD")


def write_invitation(candidate, company: str, position: str, sender: str) -> EmailMessage:
    message = EmailMessage()
    message["To"] = candidate.email
    message["Subject"] = f"Interview for {position} at {company}"
    message.set_content(f"""Dear {candidate.name},

Thank you for your interest in {company}. We would like to invite you to an interview.

Position: {position}
Date: {candidate.interview:%A, %d %B %Y}
Time: {candidate.interview:%H:%M}

Please reply to this email if the time does not suit you.

Best regards,
{sender}
{company}
""")
    return message


def send_emails(messages: list[EmailMessage]) -> list[str]:
    """Send everything over one connection. Returns the addresses that failed."""
    missing = [name for name in SETTINGS if not os.getenv(name)]
    if missing:
        raise ValueError(f"Set {' and '.join(missing)} before sending. See README.md.")
    user, password = (os.environ[name] for name in SETTINGS)
    failed = []
    with smtplib.SMTP(os.getenv("SMTP_SERVER", "smtp.gmail.com"), int(os.getenv("SMTP_PORT", "587")), timeout=30) as server:
        server.starttls()
        server.login(user, password)
        for message in messages:
            message["From"] = user
            try:
                server.send_message(message)
            except smtplib.SMTPException:
                failed.append(message["To"])
    return failed
