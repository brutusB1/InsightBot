from typing import List, Dict, Any, Optional
import httpx
from ...core.config import settings
import logging

logger = logging.getLogger(__name__)


class HubSpotClient:
    """HubSpot CRM API Client."""

    BASE_URL = "https://api.hubapi.com"

    def __init__(self):
        self.api_key = settings.HUBSPOT_API_KEY
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    async def get_recent_contacts(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Fetch recent contacts from HubSpot."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.BASE_URL}/crm/v3/objects/contacts",
                    headers=self.headers,
                    params={
                        "limit": limit,
                        "properties": "email,firstname,lastname,company,jobtitle,phone,linkedinbio,website",
                        "archived": False
                    }
                )
                response.raise_for_status()
                data = response.json()

                contacts = []
                for result in data.get("results", []):
                    contacts.append(self._format_contact(result))

                return contacts
        except Exception as e:
            logger.error(f"HubSpot API error: {str(e)}")
            return []

    async def get_contact_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get contact by email address."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.BASE_URL}/crm/v3/objects/contacts/search",
                    headers=self.headers,
                    json={
                        "filterGroups": [{
                            "filters": [{
                                "propertyName": "email",
                                "operator": "EQ",
                                "value": email
                            }]
                        }],
                        "properties": ["email", "firstname", "lastname", "company", "jobtitle", "phone", "linkedinbio", "website"]
                    }
                )
                response.raise_for_status()
                data = response.json()

                results = data.get("results", [])
                if results:
                    return self._format_contact(results[0])
                return None
        except Exception as e:
            logger.error(f"HubSpot API error searching for {email}: {str(e)}")
            return None

    async def sync_all_contacts(self) -> List[Dict[str, Any]]:
        """Sync all contacts from HubSpot (paginated)."""
        all_contacts = []
        after = None

        try:
            while True:
                async with httpx.AsyncClient() as client:
                    params = {
                        "limit": 100,
                        "properties": "email,firstname,lastname,company,jobtitle,phone,linkedinbio,website",
                        "archived": False
                    }
                    if after:
                        params["after"] = after

                    response = await client.get(
                        f"{self.BASE_URL}/crm/v3/objects/contacts",
                        headers=self.headers,
                        params=params
                    )
                    response.raise_for_status()
                    data = response.json()

                    for result in data.get("results", []):
                        all_contacts.append(self._format_contact(result))

                    # Check for more pages
                    paging = data.get("paging", {})
                    if "next" in paging:
                        after = paging["next"]["after"]
                    else:
                        break

            logger.info(f"Synced {len(all_contacts)} contacts from HubSpot")
            return all_contacts
        except Exception as e:
            logger.error(f"HubSpot sync error: {str(e)}")
            return all_contacts

    def _format_contact(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """Format HubSpot contact data to standard format."""
        props = raw_data.get("properties", {})

        return {
            "external_id": raw_data.get("id"),
            "crm_provider": "hubspot",
            "email": props.get("email"),
            "first_name": props.get("firstname"),
            "last_name": props.get("lastname"),
            "company": props.get("company"),
            "title": props.get("jobtitle"),
            "phone": props.get("phone"),
            "linkedin_url": props.get("linkedinbio"),
            "website": props.get("website"),
            "raw_data": raw_data,
            "created_at": props.get("createdate"),
            "updated_at": props.get("lastmodifieddate")
        }

    async def create_contact(self, contact_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new contact in HubSpot."""
        try:
            properties = {
                "email": contact_data.get("email"),
                "firstname": contact_data.get("first_name"),
                "lastname": contact_data.get("last_name"),
                "company": contact_data.get("company"),
                "jobtitle": contact_data.get("title"),
                "phone": contact_data.get("phone"),
            }

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.BASE_URL}/crm/v3/objects/contacts",
                    headers=self.headers,
                    json={"properties": properties}
                )
                response.raise_for_status()
                return self._format_contact(response.json())
        except Exception as e:
            logger.error(f"HubSpot create contact error: {str(e)}")
            raise

    async def update_contact(self, contact_id: str, contact_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update an existing contact in HubSpot."""
        try:
            properties = {}
            if "first_name" in contact_data:
                properties["firstname"] = contact_data["first_name"]
            if "last_name" in contact_data:
                properties["lastname"] = contact_data["last_name"]
            if "company" in contact_data:
                properties["company"] = contact_data["company"]
            if "title" in contact_data:
                properties["jobtitle"] = contact_data["title"]
            if "phone" in contact_data:
                properties["phone"] = contact_data["phone"]

            async with httpx.AsyncClient() as client:
                response = await client.patch(
                    f"{self.BASE_URL}/crm/v3/objects/contacts/{contact_id}",
                    headers=self.headers,
                    json={"properties": properties}
                )
                response.raise_for_status()
                return self._format_contact(response.json())
        except Exception as e:
            logger.error(f"HubSpot update contact error: {str(e)}")
            raise
