"""Email service for sending contact form notifications to admin."""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

from app.core.config import settings
from app.core.logging_config import get_logger

logger = get_logger(__name__)


def send_contact_notification(
    name: str, email: str, phone: str, service: str, message: str
) -> bool:
    """Send contact form notification to admin. Returns True on success."""
    if not (settings.SMTP_USER and settings.SMTP_PASSWORD):
        logger.warning(
            "SMTP not configured — contact form data not emailed (logged only). "
            f"From: {name} <{email}>"
        )
        return False

    try:
        subject = f"[ClearValue] New Contact: {name}"
        html_body = f"""
        <html><body style="font-family: Arial, sans-serif; color: #333;">
          <div style="max-width: 600px; margin: auto; padding: 20px;
                      border: 1px solid #ddd; border-radius: 8px;">
            <h2 style="color: #f47920; border-bottom: 2px solid #0d2255;
                       padding-bottom: 10px;">New Contact Form Submission</h2>
            <table style="width: 100%; border-collapse: collapse;">
              <tr><td style="padding: 8px; font-weight: bold; width: 120px;">Name:</td>
                  <td style="padding: 8px;">{name}</td></tr>
              <tr style="background: #faf8f4;"><td style="padding: 8px; font-weight: bold;">Email:</td>
                  <td style="padding: 8px;"><a href="mailto:{email}">{email}</a></td></tr>
              <tr><td style="padding: 8px; font-weight: bold;">Phone:</td>
                  <td style="padding: 8px;">{phone or 'Not provided'}</td></tr>
              <tr style="background: #faf8f4;"><td style="padding: 8px; font-weight: bold;">Service:</td>
                  <td style="padding: 8px;">{service or 'General Inquiry'}</td></tr>
              <tr><td style="padding: 8px; font-weight: bold; vertical-align: top;">Message:</td>
                  <td style="padding: 8px; white-space: pre-wrap;">{message}</td></tr>
              <tr style="background: #faf8f4;"><td style="padding: 8px; font-weight: bold;">Received:</td>
                  <td style="padding: 8px;">{datetime.now().strftime('%B %d, %Y at %I:%M %p')}</td></tr>
            </table>
          </div></body></html>
        """

        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"]    = settings.SMTP_FROM
        msg["To"]      = settings.ADMIN_EMAIL
        msg["Reply-To"]= email
        msg.attach(MIMEText(html_body, "html"))

        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as smtp:
            smtp.starttls()
            smtp.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            smtp.send_message(msg)

        logger.info(f"Contact notification email sent for {name} <{email}>")
        return True

    except smtplib.SMTPAuthenticationError as e:
        logger.critical(f"SMTP auth failed: {e}", exc_info=True)
        return False
    except smtplib.SMTPException as e:
        logger.error(f"SMTP error sending contact email: {e}", exc_info=True)
        return False
    except Exception as e:
        logger.critical(f"Unexpected error sending contact email: {e}", exc_info=True)
        return False
