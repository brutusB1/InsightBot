from typing import List, Dict, Any, Optional
import httpx
from msal import ConfidentialClientApplication
from ...core.config import settings
import logging

logger = logging.getLogger(__name__)


class OutlookClient:
    """Outlook/Microsoft 365 API Client using Microsoft Graph."""

    GRAPH_API_ENDPOINT = "https://graph.microsoft.com/v1.0"

    def __init__(self):
        self.access_token = None

    def _initialize_with_token(self, access_token: str):
        """Initialize with access token."""
        self.access_token = access_token

    async def get_recent_emails(self, limit: int = 10, access_token: str = None) -> List[Dict[str, Any]]:
        """Fetch recent emails from Outlook."""
        if access_token:
            self._initialize_with_token(access_token)

        if not self.access_token:
            logger.error("Outlook client not initialized. Need OAuth access token.")
            return []

        try:
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }

            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.GRAPH_API_ENDPOINT}/me/messages",
                    headers=headers,
                    params={
                        "$top": limit,
                        "$orderby": "receivedDateTime DESC",
                        "$select": "id,subject,bodyPreview,body,from,receivedDateTime,isRead"
                    }
                )
                response.raise_for_status()
                data = response.json()

                emails = []
                for message in data.get("value", []):
                    emails.append(self._format_email(message))

                return emails
        except Exception as e:
            logger.error(f"Outlook fetch error: {str(e)}")
            return []

    def _format_email(self, raw_message: Dict[str, Any]) -> Dict[str, Any]:
        """Format Outlook message to standard format."""
        from_info = raw_message.get("from", {}).get("emailAddress", {})
        body_content = raw_message.get("body", {})

        return {
            "external_id": raw_message.get("id"),
            "email_provider": "outlook",
            "sender_email": from_info.get("address"),
            "sender_name": from_info.get("name"),
            "subject": raw_message.get("subject"),
            "body_text": body_content.get("content") if body_content.get("contentType") == "text" else raw_message.get("bodyPreview"),
            "body_html": body_content.get("content") if body_content.get("contentType") == "html" else "",
            "received_at": raw_message.get("receivedDateTime"),
            "is_read": raw_message.get("isRead", False),
            "raw_data": raw_message
        }

    async def send_email(self, to: str, subject: str, body: str, access_token: str = None) -> bool:
        """Send an email via Outlook."""
        if access_token:
            self._initialize_with_token(access_token)

        if not self.access_token:
            logger.error("Outlook client not initialized. Need OAuth access token.")
            return False

        try:
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }

            message = {
                "message": {
                    "subject": subject,
                    "body": {
                        "contentType": "Text",
                        "content": body
                    },
                    "toRecipients": [
                        {
                            "emailAddress": {
                                "address": to
                            }
                        }
                    ]
                }
            }

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.GRAPH_API_ENDPOINT}/me/sendMail",
                    headers=headers,
                    json=message
                )
                response.raise_for_status()

                logger.info(f"Email sent successfully to {to}")
                return True
        except Exception as e:
            logger.error(f"Outlook send error: {str(e)}")
            return False

    async def mark_as_read(self, message_id: str, access_token: str = None) -> bool:
        """Mark email as read."""
        if access_token:
            self._initialize_with_token(access_token)

        if not self.access_token:
            return False

        try:
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }

            async with httpx.AsyncClient() as client:
                response = await client.patch(
                    f"{self.GRAPH_API_ENDPOINT}/me/messages/{message_id}",
                    headers=headers,
                    json={"isRead": True}
                )
                response.raise_for_status()
                return True
        except Exception as e:
            logger.error(f"Outlook mark as read error: {str(e)}")
            return False

    async def move_to_folder(self, message_id: str, folder_name: str, access_token: str = None) -> bool:
        """Move email to a folder."""
        if access_token:
            self._initialize_with_token(access_token)

        if not self.access_token:
            return False

        try:
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }

            # First, find the folder ID
            async with httpx.AsyncClient() as client:
                # Get folders
                folder_response = await client.get(
                    f"{self.GRAPH_API_ENDPOINT}/me/mailFolders",
                    headers=headers
                )
                folder_response.raise_for_status()
                folders = folder_response.json().get("value", [])

                folder_id = None
                for folder in folders:
                    if folder.get("displayName", "").lower() == folder_name.lower():
                        folder_id = folder.get("id")
                        break

                if not folder_id:
                    logger.error(f"Folder {folder_name} not found")
                    return False

                # Move message
                move_response = await client.post(
                    f"{self.GRAPH_API_ENDPOINT}/me/messages/{message_id}/move",
                    headers=headers,
                    json={"destinationId": folder_id}
                )
                move_response.raise_for_status()
                return True
        except Exception as e:
            logger.error(f"Outlook move email error: {str(e)}")
            return False
