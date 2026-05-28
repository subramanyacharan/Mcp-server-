import logging
import base64
from email.mime.text import MIMEText
from datetime import datetime
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from auth import get_creds

# ---------------- LOGGING SETUP ---------------- #
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# ---------------- MESSAGE BUILDER ---------------- #
def create_message(to: str, subject: str, body: str):
    """
    Creates a base64 encoded email message.
    """

    try:
        message = MIMEText(body)
        message["to"] = to
        message["subject"] = subject

        raw = base64.urlsafe_b64encode(message.as_bytes()).decode()

        return {"raw": raw}

    except Exception as e:
        logger.error(f"Error creating message: {e}")
        raise


# ---------------- MAIN FUNCTION ---------------- #
def create_email_draft(to: str, subject: str, body: str):
    """
    Creates a Gmail draft.

    Args:
        to (str): Recipient email
        subject (str): Email subject
        body (str): Email body

    Returns:
        dict: status + message
    """

    try:
        logger.info("Starting create_email_draft")

        # -------- INPUT VALIDATION -------- #
        if not to or not subject or not body:
            logger.error("Missing required email fields")

            return {
                "status": "error",
                "message": "to, subject, and body are required"
            }

        # -------- FORMAT BODY -------- #
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        formatted_body = f"""
[{timestamp}]

{body}
"""

        # -------- AUTH -------- #
        creds = get_creds()
        logger.info("Credentials loaded")

        # -------- INIT SERVICE -------- #
        service = build("gmail", "v1", credentials=creds)
        logger.info("Gmail service initialized")

        # -------- CREATE MESSAGE -------- #
        message = create_message(to, subject, formatted_body)

        # -------- EXECUTE API CALL -------- #
        try:
            draft = service.users().drafts().create(
                userId="me",
                body={"message": message}
            ).execute()

            logger.info("Email draft created successfully")

            return {
                "status": "success",
                "message": "Draft created",
                "draft_id": draft.get("id")
            }

        except HttpError as e:
            logger.error(f"Gmail API error: {e}")

            return {
                "status": "error",
                "message": "Gmail API error",
                "details": str(e)
            }

        except Exception as e:
            logger.error(f"Execution error: {e}")

            return {
                "status": "error",
                "message": "Failed during draft creation",
                "details": str(e)
            }

    # -------- FALLBACK ERROR -------- #
    except Exception as e:
        logger.error(f"Unexpected error: {e}")

        return {
            "status": "error",
            "message": "Unexpected error occurred",
            "details": str(e)
        }

from email.mime.multipart import MIMEMultipart

def draft_pulse_email(recipient: str, subject: str, body_text: str, doc_link: str):
    """Creates an HTML Gmail draft with a Google Doc link."""
    try:
        logger.info("Starting draft_pulse_email")
        if not recipient or not subject or not body_text or not doc_link:
            return {"status": "error", "message": "recipient, subject, body_text, and doc_link are required"}
        
        creds = get_creds()
        service = build("gmail", "v1", credentials=creds)
        
        message = MIMEMultipart("alternative")
        message["to"] = recipient
        message["subject"] = subject
        
        html_body = f"""
        <html>
          <body>
            <h2>Weekly Pulse Summary</h2>
            <p>Here is the latest pulse note:</p>
            <pre style="font-family: sans-serif; white-space: pre-wrap;">{body_text}</pre>
            <br>
            <p><strong><a href="{doc_link}">Click here to view the full Google Doc</a></strong></p>
          </body>
        </html>
        """
        message.attach(MIMEText(html_body, "html"))
        
        raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
        
        draft = service.users().drafts().create(
            userId="me",
            body={"message": {"raw": raw}}
        ).execute()
        
        logger.info("Pulse email draft created successfully")
        return {
            "status": "success",
            "message": "Pulse draft created",
            "draft_id": draft.get("id")
        }
    except Exception as e:
        logger.error(f"Error in draft_pulse_email: {e}")
        return {"status": "error", "message": "Failed to create pulse draft", "details": str(e)}