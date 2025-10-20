from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
import logging

from ...integrations.crm.hubspot import HubSpotClient
from ...integrations.crm.attio import AttioClient
from ...core.database import get_db

logger = logging.getLogger(__name__)

router = APIRouter()


class ContactQuery(BaseModel):
    email: Optional[str] = None
    crm: Optional[str] = None  # hubspot, attio, salesforce


class SyncRequest(BaseModel):
    crm: Optional[str] = None  # If None, sync all CRMs


@router.get("/contacts")
async def get_contacts(
    crm: Optional[str] = None,
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    """Get recent contacts from CRM."""
    try:
        if crm and crm.lower() == "hubspot":
            client = HubSpotClient()
            contacts = await client.get_recent_contacts(limit)
            return {"crm": "hubspot", "contacts": contacts, "count": len(contacts)}

        elif crm and crm.lower() == "attio":
            client = AttioClient()
            contacts = await client.get_recent_contacts(limit)
            return {"crm": "attio", "contacts": contacts, "count": len(contacts)}

        else:
            # Get from all CRMs
            hubspot_client = HubSpotClient()
            attio_client = AttioClient()

            hubspot_contacts = await hubspot_client.get_recent_contacts(limit // 2)
            attio_contacts = await attio_client.get_recent_contacts(limit // 2)

            all_contacts = hubspot_contacts + attio_contacts

            return {
                "crm": "all",
                "contacts": all_contacts,
                "count": len(all_contacts),
                "sources": {
                    "hubspot": len(hubspot_contacts),
                    "attio": len(attio_contacts)
                }
            }

    except Exception as e:
        logger.error(f"Error fetching contacts: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/contacts/search")
async def search_contact(query: ContactQuery):
    """Search for a contact by email."""
    try:
        if not query.email:
            raise HTTPException(status_code=400, detail="Email is required")

        if query.crm:
            # Search specific CRM
            if query.crm.lower() == "hubspot":
                client = HubSpotClient()
                contact = await client.get_contact_by_email(query.email)
            elif query.crm.lower() == "attio":
                client = AttioClient()
                contact = await client.get_contact_by_email(query.email)
            else:
                raise HTTPException(status_code=400, detail=f"Unsupported CRM: {query.crm}")

            return {"contact": contact, "crm": query.crm}

        else:
            # Search all CRMs
            hubspot = HubSpotClient()
            attio = AttioClient()

            hubspot_contact = await hubspot.get_contact_by_email(query.email)
            if hubspot_contact:
                return {"contact": hubspot_contact, "crm": "hubspot"}

            attio_contact = await attio.get_contact_by_email(query.email)
            if attio_contact:
                return {"contact": attio_contact, "crm": "attio"}

            return {"contact": None, "message": "Contact not found"}

    except Exception as e:
        logger.error(f"Error searching contact: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/sync")
async def sync_crm(request: SyncRequest):
    """Sync contacts from CRM(s) to local database."""
    try:
        results = []

        if request.crm:
            # Sync specific CRM
            if request.crm.lower() == "hubspot":
                client = HubSpotClient()
                contacts = await client.sync_all_contacts()
                results.append({
                    "crm": "hubspot",
                    "synced": len(contacts),
                    "status": "success"
                })
            elif request.crm.lower() == "attio":
                client = AttioClient()
                contacts = await client.sync_all_contacts()
                results.append({
                    "crm": "attio",
                    "synced": len(contacts),
                    "status": "success"
                })
        else:
            # Sync all CRMs
            hubspot = HubSpotClient()
            attio = AttioClient()

            hubspot_contacts = await hubspot.sync_all_contacts()
            results.append({
                "crm": "hubspot",
                "synced": len(hubspot_contacts),
                "status": "success"
            })

            attio_contacts = await attio.sync_all_contacts()
            results.append({
                "crm": "attio",
                "synced": len(attio_contacts),
                "status": "success"
            })

        total_synced = sum(r["synced"] for r in results)

        return {
            "total_synced": total_synced,
            "results": results,
            "status": "completed"
        }

    except Exception as e:
        logger.error(f"Error syncing CRM: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/providers")
async def get_crm_providers():
    """Get list of supported CRM providers."""
    return {
        "providers": [
            {
                "name": "HubSpot",
                "id": "hubspot",
                "status": "active",
                "features": ["contacts", "companies", "deals"]
            },
            {
                "name": "Attio",
                "id": "attio",
                "status": "active",
                "features": ["contacts", "companies"]
            },
            {
                "name": "Salesforce",
                "id": "salesforce",
                "status": "coming_soon",
                "features": ["contacts", "accounts", "opportunities"]
            }
        ]
    }
