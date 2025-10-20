from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any
import logging

from ...integrations.email.gmail import GmailClient
from ...integrations.email.outlook import OutlookClient

logger = logging.getLogger(__name__)

router = APIRouter()


class EmailQuery(BaseModel):
    provider: str  # gmail or outlook
    limit: Optional[int] = 10
    credentials: Optional[Dict[str, Any]] = None


class SendEmailRequest(BaseModel):
    provider: str
    to: str
    subject: str
    body: str
    credentials: Optional[Dict[str, Any]] = None


@router.post("/fetch")
async def fetch_emails(query: EmailQuery):
    """Fetch recent emails from provider."""
    try:
        if query.provider.lower() == "gmail":
            client = GmailClient()
            emails = await client.get_recent_emails(
                limit=query.limit,
                credentials=query.credentials
            )
            return {
                "provider": "gmail",
                "emails": emails,
                "count": len(emails)
            }

        elif query.provider.lower() == "outlook":
            client = OutlookClient()
            access_token = query.credentials.get("access_token") if query.credentials else None
            emails = await client.get_recent_emails(
                limit=query.limit,
                access_token=access_token
            )
            return {
                "provider": "outlook",
                "emails": emails,
                "count": len(emails)
            }

        else:
            raise HTTPException(status_code=400, detail=f"Unsupported provider: {query.provider}")

    except Exception as e:
        logger.error(f"Error fetching emails: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/send")
async def send_email(request: SendEmailRequest):
    """Send an email via provider."""
    try:
        if request.provider.lower() == "gmail":
            client = GmailClient()
            success = await client.send_email(
                to=request.to,
                subject=request.subject,
                body=request.body,
                credentials=request.credentials
            )
            return {
                "provider": "gmail",
                "success": success,
                "message": "Email sent successfully" if success else "Failed to send email"
            }

        elif request.provider.lower() == "outlook":
            client = OutlookClient()
            access_token = request.credentials.get("access_token") if request.credentials else None
            success = await client.send_email(
                to=request.to,
                subject=request.subject,
                body=request.body,
                access_token=access_token
            )
            return {
                "provider": "outlook",
                "success": success,
                "message": "Email sent successfully" if success else "Failed to send email"
            }

        else:
            raise HTTPException(status_code=400, detail=f"Unsupported provider: {request.provider}")

    except Exception as e:
        logger.error(f"Error sending email: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/providers")
async def get_email_providers():
    """Get list of supported email providers."""
    return {
        "providers": [
            {
                "name": "Gmail",
                "id": "gmail",
                "status": "active",
                "auth_type": "OAuth2"
            },
            {
                "name": "Outlook / Microsoft 365",
                "id": "outlook",
                "status": "active",
                "auth_type": "OAuth2"
            }
        ]
    }
