from typing import Dict, Any, List
from langchain_core.messages import HumanMessage
from .base_agent import BaseAgent
from ..integrations.crm.hubspot import HubSpotClient
from ..integrations.crm.attio import AttioClient
import logging

logger = logging.getLogger(__name__)


class CRMAgent(BaseAgent):
    """
    CRM Integration Agent - Handles all CRM operations.

    Responsibilities:
    - Connect to multiple CRM platforms (HubSpot, Attio, Salesforce)
    - Fetch new prospects and contacts
    - Sync data bidirectionally
    - Detect changes and trigger workflows
    - Provide unified interface across CRMs
    """

    def __init__(self):
        system_prompt = """You are the CRM Agent, responsible for managing CRM integrations and contact data.

Your capabilities:
1. Fetch contacts and prospects from CRMs (HubSpot, Attio, Salesforce)
2. Sync data between the system and CRMs
3. Detect new or updated contacts
4. Provide insights about contact data
5. Filter and query contacts based on criteria

When processing requests:
- Determine which CRM to query
- Extract relevant contact information
- Identify data quality issues
- Suggest data enrichment opportunities
- Flag important changes or new high-value prospects

Always provide structured responses with:
- Contact details
- Data source (which CRM)
- Data completeness score
- Recommended actions
"""
        super().__init__("CRM Agent", system_prompt)

        # Initialize CRM clients
        self.hubspot = HubSpotClient()
        self.attio = AttioClient()
        # self.salesforce = SalesforceClient()  # Add later

    async def fetch_recent_contacts(self, crm_name: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Fetch recent contacts from specified CRM."""
        try:
            if crm_name.lower() == "hubspot":
                contacts = await self.hubspot.get_recent_contacts(limit)
            elif crm_name.lower() == "attio":
                contacts = await self.attio.get_recent_contacts(limit)
            else:
                raise ValueError(f"Unsupported CRM: {crm_name}")

            return contacts
        except Exception as e:
            logger.error(f"Error fetching contacts from {crm_name}: {str(e)}")
            return []

    async def fetch_contact_by_email(self, email: str, crm_name: str = None) -> Dict[str, Any]:
        """Fetch contact by email from CRM(s)."""
        try:
            if crm_name:
                # Query specific CRM
                if crm_name.lower() == "hubspot":
                    return await self.hubspot.get_contact_by_email(email)
                elif crm_name.lower() == "attio":
                    return await self.attio.get_contact_by_email(email)
            else:
                # Try all CRMs
                for client in [self.hubspot, self.attio]:
                    try:
                        contact = await client.get_contact_by_email(email)
                        if contact:
                            return contact
                    except:
                        continue

            return None
        except Exception as e:
            logger.error(f"Error fetching contact by email {email}: {str(e)}")
            return None

    async def sync_contacts(self, crm_name: str = None) -> Dict[str, Any]:
        """Sync all contacts from CRM(s) to local database."""
        results = {
            "synced": 0,
            "errors": 0,
            "details": []
        }

        crms_to_sync = []
        if crm_name:
            crms_to_sync = [(crm_name, self._get_crm_client(crm_name))]
        else:
            crms_to_sync = [
                ("hubspot", self.hubspot),
                ("attio", self.attio)
            ]

        for name, client in crms_to_sync:
            try:
                contacts = await client.sync_all_contacts()
                results["synced"] += len(contacts)
                results["details"].append({
                    "crm": name,
                    "count": len(contacts),
                    "status": "success"
                })
            except Exception as e:
                results["errors"] += 1
                results["details"].append({
                    "crm": name,
                    "error": str(e),
                    "status": "failed"
                })
                logger.error(f"Error syncing {name}: {str(e)}")

        return results

    def _get_crm_client(self, crm_name: str):
        """Get CRM client by name."""
        clients = {
            "hubspot": self.hubspot,
            "attio": self.attio
        }
        return clients.get(crm_name.lower())

    async def analyze_contact(self, contact_data: Dict[str, Any]) -> str:
        """Use LLM to analyze contact data and provide insights."""
        messages = self._format_messages(f"""
Analyze this contact data and provide insights:

{contact_data}

Provide:
1. Data completeness score (0-100)
2. Key missing information
3. Data quality assessment
4. Is this a high-value prospect? Why?
5. Recommended next actions
""")

        response = await self.invoke(messages)
        return response

    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process CRM-related requests."""
        task = input_data.get("task", "")
        context = input_data.get("context", {})

        # Determine what CRM operation to perform
        if "fetch" in task.lower() or "get" in task.lower():
            crm_name = context.get("crm", "hubspot")
            limit = context.get("limit", 10)
            contacts = await self.fetch_recent_contacts(crm_name, limit)

            return {
                "agent": self.agent_name,
                "task": task,
                "result": {
                    "contacts": contacts,
                    "count": len(contacts),
                    "crm": crm_name
                },
                "status": "completed"
            }

        elif "sync" in task.lower():
            crm_name = context.get("crm", None)
            sync_results = await self.sync_contacts(crm_name)

            return {
                "agent": self.agent_name,
                "task": task,
                "result": sync_results,
                "status": "completed"
            }

        elif "analyze" in task.lower():
            contact_data = context.get("contact_data", {})
            analysis = await self.analyze_contact(contact_data)

            return {
                "agent": self.agent_name,
                "task": task,
                "result": {
                    "analysis": analysis,
                    "contact": contact_data
                },
                "status": "completed"
            }

        else:
            return {
                "agent": self.agent_name,
                "task": task,
                "result": {"error": "Unsupported CRM task"},
                "status": "failed"
            }
