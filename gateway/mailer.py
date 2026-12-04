import smtplib
import threading
from email.message import EmailMessage

import config
from arcade import setting
from logs import log_event


def mail_enabled():
    return bool(setting("SMTP_HOST", ""))


def reset_link(token):
    return f"{setting('SITE_URL', config.SITE_URL)}/reset#token={token}"


def send_reset_link(to_address, token):
    if not mail_enabled():
        return False
    message = EmailMessage()
    message["Subject"] = "Reset your AI Arcade password"
    message["From"] = setting("MAIL_FROM", "arcade@localhost")
    message["To"] = to_address
    message.set_content(
        "Someone asked to reset the password of your AI Arcade account.\n\n"
        f"Open this link to choose a new password:\n{reset_link(token)}\n\n"
        f"The link works once and expires in {config.RESET_MINUTES} minutes.\n"
        "If it was not you, ignore this email: your password stays the same.\n"
    )
    user = setting("SMTP_USER", "")
    with smtplib.SMTP(setting("SMTP_HOST"), int(setting("SMTP_PORT", "1025")), timeout=10) as server:
        if user:
            server.starttls()
            server.login(user, setting("SMTP_PASSWORD"))
        server.send_message(message)
    return True


def _send_quietly(to_address, token):
    try:
        send_reset_link(to_address, token)
    except Exception as error:
        log_event("error", "reset_mail_failed", None, reason=type(error).__name__)


def send_reset_link_later(to_address, token):
    threading.Thread(target=_send_quietly, args=(to_address, token), daemon=True).start()
