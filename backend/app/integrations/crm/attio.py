from typing import List, Dict, Any, Optional
import httpx
from ...core.config import settings
import logging

logger = logging.getLogger(__name__)


class AttioClient:
    """Attio CRM API Client."""

    BASE_URL = "https://api.attio.com/v2"

    def __init__(self):
        self.api_key = settings.ATTIO_API_KEY
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    async def get_recent_contacts(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Fetch recent contacts from Attio."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.BASE_URL}/objects/people/records/query",
                    headers=self.headers,
                    json={
                        "limit": limit,
                        "sorts": [{
                            "attribute": "created_at",
                            "direction": "desc"
                        }]
                    }
                )
                response.raise_for_status()
                data = response.json()

                contacts = []
                for record in data.get("data", []):
                    contacts.append(self._format_contact(record))

                return contacts
        except Exception as e:
            logger.error(f"Attio API error: {str(e)}")
            return []

    async def get_contact_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get contact by email address."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.BASE_URL}/objects/people/records/query",
                    headers=self.headers,
                    json={
                        "filter": {
                            "email_addresses": {
                                "any": {
                                    "email_address": email
                                }
                            }
                        },
                        "limit": 1
                    }
                )
                response.raise_for_status()
                data = response.json()

                records = data.get("data", [])
                if records:
                    return self._format_contact(records[0])
                return None
        except Exception as e:
            logger.error(f"Attio API error searching for {email}: {str(e)}")
            return None

    async def sync_all_contacts(self) -> List[Dict[str, Any]]:
        """Sync all contacts from Attio (paginated)."""
        all_contacts = []
        offset = 0
        limit = 100

        try:
            while True:
                async with httpx.AsyncClient() as client:
                    response = await client.post(
                        f"{self.BASE_URL}/objects/people/records/query",
                        headers=self.headers,
                        json={
                            "limit": limit,
                            "offset": offset
                        }
                    )
                    response.raise_for_status()
                    data = response.json()

                    records = data.get("data", [])
                    if not records:
                        break

                    for record in records:
                        all_contacts.append(self._format_contact(record))

                    offset += len(records)

                    # If we got fewer records than the limit, we're done
                    if len(records) < limit:
                        break

            logger.info(f"Synced {len(all_contacts)} contacts from Attio")
            return all_contacts
        except Exception as e:
            logger.error(f"Attio sync error: {str(e)}")
            return all_contacts

    def _format_contact(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """Format Attio contact data to standard format."""
        values = raw_data.get("values", {})

        # Extract email addresses
        email = None
        email_addresses = values.get("email_addresses", [])
        if email_addresses:
            email = email_addresses[0].get("email_address")

        # Extract name
        name_parts = values.get("name", [{}])[0]
        first_name = name_parts.get("first_name")
        last_name = name_parts.get("last_name")

        # Extract company
        companies = values.get("primary_company", [])
        company = companies[0].get("target_object", {}).get("name") if companies else None

        # Extract job title
        job_titles = values.get("job_title", [])
        title = job_titles[0].get("value") if job_titles else None

        # Extract phone
        phone_numbers = values.get("phone_numbers", [])
        phone = phone_numbers[0].get("phone_number") if phone_numbers else None

        return {
            "external_id": raw_data.get("id", {}).get("record_id"),
            "crm_provider": "attio",
            "email": email,
            "first_name": first_name,
            "last_name": last_name,
            "company": company,
            "title": title,
            "phone": phone,
            "linkedin_url": None,  # Attio might have this in a different field
            "website": None,
            "raw_data": raw_data,
            "created_at": raw_data.get("created_at"),
            "updated_at": None
        }

    async def create_contact(self, contact_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new contact in Attio."""
        try:
            # Format data for Attio's API
            values = {}

            if contact_data.get("email"):
                values["email_addresses"] = [{
                    "email_address": contact_data["email"]
                }]

            if contact_data.get("first_name") or contact_data.get("last_name"):
                values["name"] = [{
                    "first_name": contact_data.get("first_name"),
                    "last_name": contact_data.get("last_name")
                }]

            if contact_data.get("title"):
                values["job_title"] = [{"value": contact_data["title"]}]

            if contact_data.get("phone"):
                values["phone_numbers"] = [{
                    "phone_number": contact_data["phone"]
                }]

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.BASE_URL}/objects/people/records",
                    headers=self.headers,
                    json={"values": values}
                )
                response.raise_for_status()
                return self._format_contact(response.json().get("data", {}))
        except Exception as e:
            logger.error(f"Attio create contact error: {str(e)}")
            raise

    async def update_contact(self, contact_id: str, contact_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update an existing contact in Attio."""
        try:
            values = {}

            if "email" in contact_data:
                values["email_addresses"] = [{
                    "email_address": contact_data["email"]
                }]

            if "first_name" in contact_data or "last_name" in contact_data:
                values["name"] = [{
                    "first_name": contact_data.get("first_name"),
                    "last_name": contact_data.get("last_name")
                }]

            if "title" in contact_data:
                values["job_title"] = [{"value": contact_data["title"]}]

            if "phone" in contact_data:
                values["phone_numbers"] = [{
                    "phone_number": contact_data["phone"]
                }]

            async with httpx.AsyncClient() as client:
                response = await client.patch(
                    f"{self.BASE_URL}/objects/people/records/{contact_id}",
                    headers=self.headers,
                    json={"values": values}
                )
                response.raise_for_status()
                return self._format_contact(response.json().get("data", {}))
        except Exception as e:
            logger.error(f"Attio update contact error: {str(e)}")
            raise
