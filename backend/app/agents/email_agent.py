from typing import Dict, Any, List
from langchain_core.messages import HumanMessage
from .base_agent import BaseAgent
from ..integrations.email.gmail import GmailClient
from ..integrations.email.outlook import OutlookClient
import logging

logger = logging.getLogger(__name__)


class EmailAgent(BaseAgent):
    """
    Email Intelligence Agent - Analyzes and manages email inboxes.

    Responsibilities:
    - Scan inbox via Gmail/Outlook APIs
    - Classify emails by priority and intent
    - Identify sales opportunities and important messages
    - Extract key information from emails
    - Filter spam and low-priority messages
    - Provide context-aware email summaries
    """

    def __init__(self):
        system_prompt = """You are the Email Intelligence Agent, specialized in analyzing and categorizing emails.

Your capabilities:
1. Classify email priority (high, medium, low, spam)
2. Categorize email intent (sales opportunity, support request, follow-up, newsletter, spam, other)
3. Extract key information (dates, amounts, action items, contact details)
4. Assess sentiment (positive, negative, neutral)
5. Score opportunity potential (0-100)
6. Determine urgency (0-100)
7. Summarize key points

When analyzing emails:
- Consider sender's domain and reputation
- Look for buying signals and intent keywords
- Identify action items and deadlines
- Detect urgency indicators
- Assess business value

Return structured analysis in JSON:
{
    "priority": "high|medium|low|spam",
    "category": "sales_opportunity|support_request|follow_up|newsletter|spam|other",
    "sentiment": "positive|negative|neutral",
    "intent": "brief description",
    "key_points": ["point1", "point2"],
    "opportunity_score": 0-100,
    "urgency_score": 0-100,
    "extracted_data": {
        "dates": [],
        "amounts": [],
        "action_items": []
    },
    "recommended_action": "description"
}
"""
        super().__init__("Email Agent", system_prompt)

        # Initialize email clients
        self.gmail = GmailClient()
        self.outlook = OutlookClient()

    async def fetch_recent_emails(self, provider: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Fetch recent emails from specified provider."""
        try:
            if provider.lower() == "gmail":
                emails = await self.gmail.get_recent_emails(limit)
            elif provider.lower() == "outlook":
                emails = await self.outlook.get_recent_emails(limit)
            else:
                raise ValueError(f"Unsupported email provider: {provider}")

            return emails
        except Exception as e:
            logger.error(f"Error fetching emails from {provider}: {str(e)}")
            return []

    async def analyze_email(self, email_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze email and provide intelligence."""
        sender = email_data.get("sender_email", "unknown")
        subject = email_data.get("subject", "")
        body = email_data.get("body_text", "")[:1000]  # Limit body length for LLM

        messages = self._format_messages(f"""
Analyze this email and provide detailed intelligence:

From: {sender}
Subject: {subject}
Body: {body}

Provide a complete analysis following the structured format defined in your system prompt.
""")

        response = await self.invoke(messages)

        # In production, you'd parse the JSON response properly
        # For now, return both raw analysis and email data
        return {
            "email": email_data,
            "analysis": response
        }

    async def batch_analyze_emails(self, emails: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze multiple emails in batch."""
        analyzed_emails = []

        for email in emails:
            try:
                analysis = await self.analyze_email(email)
                analyzed_emails.append(analysis)
            except Exception as e:
                logger.error(f"Error analyzing email {email.get('external_id')}: {str(e)}")
                analyzed_emails.append({
                    "email": email,
                    "analysis": {"error": str(e)}
                })

        return analyzed_emails

    async def find_opportunities(self, emails: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Find high-value sales opportunities from emails."""
        opportunities = []

        for email in emails:
            analysis = await self.analyze_email(email)

            # Check if it's a sales opportunity with high score
            # In production, parse the JSON properly
            if "sales_opportunity" in str(analysis).lower():
                opportunities.append(analysis)

        return opportunities

    async def scan_inbox(self, provider: str) -> Dict[str, Any]:
        """Scan inbox and provide summary with prioritized emails."""
        try:
            # Fetch recent emails
            emails = await self.fetch_recent_emails(provider, limit=50)

            # Analyze all emails
            analyzed = await self.batch_analyze_emails(emails)

            # Categorize
            high_priority = []
            opportunities = []
            follow_ups = []
            low_priority = []

            for item in analyzed:
                analysis = item.get("analysis", {})
                # In production, parse JSON properly
                if "high" in str(analysis).lower() and "priority" in str(analysis).lower():
                    high_priority.append(item)
                if "sales_opportunity" in str(analysis).lower():
                    opportunities.append(item)
                if "follow_up" in str(analysis).lower():
                    follow_ups.append(item)
                if "low" in str(analysis).lower():
                    low_priority.append(item)

            return {
                "total_emails": len(emails),
                "high_priority": high_priority,
                "opportunities": opportunities,
                "follow_ups": follow_ups,
                "low_priority": low_priority,
                "summary": f"Scanned {len(emails)} emails. Found {len(high_priority)} high priority, {len(opportunities)} opportunities."
            }
        except Exception as e:
            logger.error(f"Error scanning inbox: {str(e)}")
            return {"error": str(e)}

    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process email-related requests."""
        task = input_data.get("task", "")
        context = input_data.get("context", {})

        if "scan" in task.lower() or "analyze inbox" in task.lower():
            provider = context.get("provider", "gmail")
            scan_results = await self.scan_inbox(provider)

            return {
                "agent": self.agent_name,
                "task": task,
                "result": scan_results,
                "status": "completed"
            }

        elif "fetch" in task.lower() or "get emails" in task.lower():
            provider = context.get("provider", "gmail")
            limit = context.get("limit", 10)
            emails = await self.fetch_recent_emails(provider, limit)

            return {
                "agent": self.agent_name,
                "task": task,
                "result": {
                    "emails": emails,
                    "count": len(emails),
                    "provider": provider
                },
                "status": "completed"
            }

        elif "analyze" in task.lower() and "email" in task.lower():
            email_data = context.get("email_data", {})
            analysis = await self.analyze_email(email_data)

            return {
                "agent": self.agent_name,
                "task": task,
                "result": analysis,
                "status": "completed"
            }

        elif "opportunities" in task.lower():
            provider = context.get("provider", "gmail")
            emails = await self.fetch_recent_emails(provider, limit=50)
            opportunities = await self.find_opportunities(emails)

            return {
                "agent": self.agent_name,
                "task": task,
                "result": {
                    "opportunities": opportunities,
                    "count": len(opportunities)
                },
                "status": "completed"
            }

        else:
            return {
                "agent": self.agent_name,
                "task": task,
                "result": {"error": "Unsupported email task"},
                "status": "failed"
            }
