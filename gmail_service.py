import imaplib
import email
from email.header import decode_header
from typing import Optional, Tuple
import config
from email_parser import NetflixEmailParser


def connect_gmail() -> imaplib.IMAP4_SSL:
    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    mail.login(config.GMAIL_EMAIL, config.GMAIL_APP_PASSWORD)
    return mail


def get_latest_netflix_email(mail: imaplib.IMAP4_SSL, search_subject: str = "Netflix") -> Optional[str]:
    mail.select("inbox")
    status, messages = mail.search(None, f'(FROM "netflix.com" SUBJECT "{search_subject}")')
    if status != "OK" or not messages[0]:
        # Broader search
        status, messages = mail.search(None, '(FROM "netflix.com")')
        if status != "OK" or not messages[0]:
            return None

    msg_ids = messages[0].split()
    latest_id = msg_ids[-1]

    status, msg_data = mail.fetch(latest_id, "(RFC822)")
    if status != "OK":
        return None

    raw_email = msg_data[0][1]
    msg = email.message_from_bytes(raw_email)

    body = ""
    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            if content_type in ("text/plain", "text/html"):
                try:
                    payload = part.get_payload(decode=True)
                    if payload:
                        body += payload.decode("utf-8", errors="replace")
                except Exception:
                    pass
    else:
        try:
            payload = msg.get_payload(decode=True)
            if payload:
                body = payload.decode("utf-8", errors="replace")
        except Exception:
            pass

    return body


def fetch_code(code_type: str) -> Tuple[bool, str, Optional[str]]:
    try:
        mail = connect_gmail()
    except Exception as e:
        return False, f"Gmail connection failed: {str(e)}", None

    try:
        if code_type == "household":
            subjects = ["household", "TV", "update", "Netflix"]
        else:
            subjects = ["sign in", "sign-in", "verification", "code", "Netflix"]

        for subject in subjects:
            body = get_latest_netflix_email(mail, subject)
            if not body:
                continue

            if code_type == "household":
                code = NetflixEmailParser.parse_household_code(body)
            else:
                code = NetflixEmailParser.parse_signin_code(body)

            if code:
                return True, "Code retrieved successfully", code

        return False, f"No {code_type} code found in recent Netflix emails", None
    finally:
        try:
            mail.logout()
        except Exception:
            pass


def fetch_link(link_type: str) -> Tuple[bool, str, Optional[str]]:
    try:
        mail = connect_gmail()
    except Exception as e:
        return False, f"Gmail connection failed: {str(e)}", None

    try:
        if link_type == "household":
            subjects = ["household", "update", "travel", "temporary", "Netflix"]
        else:
            subjects = ["password", "reset", "Netflix"]

        for subject in subjects:
            body = get_latest_netflix_email(mail, subject)
            if not body:
                continue

            if link_type == "household":
                link = NetflixEmailParser.parse_household_link(body)
            else:
                link = NetflixEmailParser.parse_reset_link(body)

            if link:
                return True, "Link retrieved successfully", link

        return False, f"No {link_type} link found in recent Netflix emails", None
    finally:
        try:
            mail.logout()
        except Exception:
            pass
