"""Email utility module implementing robust SMTP sending with dev-friendly fallbacks.

If SMTP env vars are not configured, we store emails to disk and log them.
"""

import logging
import os
import smtplib
import ssl
from datetime import datetime, timezone
from email.mime.text import MIMEText
from email.utils import formataddr
from app.core.config import settings

logger = logging.getLogger(__name__)


def _can_send_real_email() -> bool:
    """Check if we have enough config to attempt real SMTP.

    Do not require MAIL_FROM explicitly; default to MAIL_USERNAME as the envelope sender if missing.
    """
    return all([
        bool(settings.MAIL_SERVER),
        bool(settings.MAIL_PORT),
        bool(settings.MAIL_USERNAME),
        bool(settings.MAIL_PASSWORD),
    ])


def _store_email_locally(to: str, subject: str, body: str) -> None:
    """Persist an email to logs/emails for local/dev inspection."""
    try:
        out_dir = os.path.join("logs", "emails")
        os.makedirs(out_dir, exist_ok=True)
        ts = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%f")
        safe_to = (to or "unknown").replace("@", "_at_")
        fname = os.path.join(out_dir, f"email_{ts}_{safe_to}.eml")
        with open(fname, "w", encoding="utf-8") as f:
            f.write(f"To: {to}\nSubject: {subject}\n\n{body}")
        logger.info("[EMAIL-STORED] %s", fname)
    except Exception:
        logger.exception("Failed to store email locally")


def send_email(to: str, subject: str, body: str, subtype: str = "plain") -> None:
    """Send an email using SMTP, or store to disk + log if not configured.

    Args:
        to: Recipient email address.
        subject: Email subject line.
        body: Email body content.
        subtype: MIME subtype (plain or html).
    """
    if not to:
        logger.warning("Email not sent (missing recipient). Subject=%s", subject)
        return

    # Build message
    envelope_from = settings.MAIL_FROM or settings.MAIL_USERNAME or "no-reply@example.com"
    display_from = formataddr((settings.MAIL_FROM_NAME or settings.APP_NAME, envelope_from))

    msg = MIMEText(body, _subtype=subtype, _charset="utf-8")
    msg["From"] = display_from
    msg["To"] = to
    msg["Subject"] = subject

    if not _can_send_real_email():
        logger.info("[EMAIL-FAKE] To=%s Subject=%s Body=%s", to, subject, body)
        _store_email_locally(to, subject, body)
        return

    try:
        if settings.MAIL_USE_SSL:
            server = smtplib.SMTP_SSL(settings.MAIL_SERVER, settings.MAIL_PORT, timeout=20)
            context = None
        else:
            server = smtplib.SMTP(settings.MAIL_SERVER, settings.MAIL_PORT, timeout=20)
            context = ssl.create_default_context()

        with server as smtp:
            smtp.ehlo()
            if settings.MAIL_USE_TLS and not settings.MAIL_USE_SSL:
                try:
                    smtp.starttls(context=context)
                    smtp.ehlo()
                except Exception:  # pragma: no cover - best effort TLS
                    logger.exception("Failed to start TLS; proceeding without it")
            if settings.MAIL_USERNAME and settings.MAIL_PASSWORD:
                smtp.login(settings.MAIL_USERNAME, settings.MAIL_PASSWORD)
            smtp.send_message(msg, from_addr=envelope_from, to_addrs=[to])
            logger.info("Email sent: To=%s Subject=%s", to, subject)
    except Exception as e:  # pragma: no cover - network errors
        logger.exception("Failed to send email: %s", e)
        logger.warning("Falling back to local store for %s (%s)", to, subject)
        _store_email_locally(to, subject, body)
