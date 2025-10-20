from typing import List, Dict, Any, Optional
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
import base64
import email
from email.mime.text import MIMEText
from ...core.config import settings
import logging

logger = logging.getLogger(__name__)


class GmailClient:
    """Gmail API Client."""

    def __init__(self):
        self.credentials = None
        self.service = None

    def _initialize_service(self, credentials_dict: Dict[str, Any]):
        """Initialize Gmail API service with credentials."""
        try:
            self.credentials = Credentials(
                token=credentials_dict.get("access_token"),
                refresh_token=credentials_dict.get("refresh_token"),
                token_uri="https://oauth2.googleapis.com/token",
                client_id=settings.GMAIL_CLIENT_ID,
                client_secret=settings.GMAIL_CLIENT_SECRET
            )

            # Refresh token if expired
            if self.credentials.expired and self.credentials.refresh_token:
                self.credentials.refresh(Request())

            self.service = build('gmail', 'v1', credentials=self.credentials)
        except Exception as e:
            logger.error(f"Gmail initialization error: {str(e)}")
            raise

    async def get_recent_emails(self, limit: int = 10, credentials: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Fetch recent emails from Gmail."""
        if credentials:
            self._initialize_service(credentials)

        if not self.service:
            logger.error("Gmail service not initialized. Need OAuth credentials.")
            return []

        try:
            # List messages
            results = self.service.users().messages().list(
                userId='me',
                maxResults=limit,
                labelIds=['INBOX']
            ).execute()

            messages = results.get('messages', [])
            emails = []

            for msg in messages:
                # Get full message details
                message = self.service.users().messages().get(
                    userId='me',
                    id=msg['id'],
                    format='full'
                ).execute()

                emails.append(self._format_email(message))

            return emails
        except Exception as e:
            logger.error(f"Gmail fetch error: {str(e)}")
            return []

    def _format_email(self, raw_message: Dict[str, Any]) -> Dict[str, Any]:
        """Format Gmail message to standard format."""
        headers = raw_message.get('payload', {}).get('headers', [])

        # Extract headers
        subject = ""
        sender_email = ""
        sender_name = ""
        date = ""

        for header in headers:
            name = header.get('name', '').lower()
            value = header.get('value', '')

            if name == 'subject':
                subject = value
            elif name == 'from':
                # Parse sender name and email
                if '<' in value and '>' in value:
                    sender_name = value.split('<')[0].strip().strip('"')
                    sender_email = value.split('<')[1].split('>')[0].strip()
                else:
                    sender_email = value
            elif name == 'date':
                date = value

        # Extract body
        body_text = ""
        body_html = ""

        payload = raw_message.get('payload', {})

        # Check if it's a simple message
        if 'body' in payload and payload['body'].get('data'):
            body_text = base64.urlsafe_b64decode(payload['body']['data']).decode('utf-8')
        # Check for multipart
        elif 'parts' in payload:
            for part in payload['parts']:
                mime_type = part.get('mimeType', '')
                if mime_type == 'text/plain' and part.get('body', {}).get('data'):
                    body_text = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
                elif mime_type == 'text/html' and part.get('body', {}).get('data'):
                    body_html = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')

        return {
            "external_id": raw_message.get('id'),
            "email_provider": "gmail",
            "sender_email": sender_email,
            "sender_name": sender_name,
            "subject": subject,
            "body_text": body_text,
            "body_html": body_html,
            "received_at": date,
            "raw_data": raw_message
        }

    async def send_email(self, to: str, subject: str, body: str, credentials: Dict[str, Any] = None) -> bool:
        """Send an email via Gmail."""
        if credentials:
            self._initialize_service(credentials)

        if not self.service:
            logger.error("Gmail service not initialized. Need OAuth credentials.")
            return False

        try:
            message = MIMEText(body)
            message['to'] = to
            message['subject'] = subject

            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')

            self.service.users().messages().send(
                userId='me',
                body={'raw': raw_message}
            ).execute()

            logger.info(f"Email sent successfully to {to}")
            return True
        except Exception as e:
            logger.error(f"Gmail send error: {str(e)}")
            return False

    async def mark_as_read(self, message_id: str, credentials: Dict[str, Any] = None) -> bool:
        """Mark email as read."""
        if credentials:
            self._initialize_service(credentials)

        if not self.service:
            return False

        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
            return True
        except Exception as e:
            logger.error(f"Gmail mark as read error: {str(e)}")
            return False

    async def archive_email(self, message_id: str, credentials: Dict[str, Any] = None) -> bool:
        """Archive email (remove from inbox)."""
        if credentials:
            self._initialize_service(credentials)

        if not self.service:
            return False

        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'removeLabelIds': ['INBOX']}
            ).execute()
            return True
        except Exception as e:
            logger.error(f"Gmail archive error: {str(e)}")
            return False
