from typing import Dict, Any, List
from langchain_core.messages import HumanMessage, SystemMessage
from .base_agent import BaseAgent
import logging

logger = logging.getLogger(__name__)


class MessageAgent(BaseAgent):
    """
    Message Synthesis Agent - Generates personalized messages and recommendations.

    Responsibilities:
    - Generate personalized outreach emails
    - Draft follow-up messages
    - Suggest next actions based on context
    - Maintain conversation tone and style
    - A/B test message variations
    """

    def __init__(self):
        system_prompt = """You are the Message Synthesis Agent, specialized in crafting personalized, effective business communications.

Your capabilities:
1. Generate Outreach Messages:
   - Cold outreach emails
   - Warm introductions
   - Follow-up messages
   - Thank you notes

2. Personalization:
   - Use contact and company data
   - Reference recent news or events
   - Highlight relevant pain points
   - Adapt tone to context

3. Recommendations:
   - Suggest next best actions
   - Optimal timing for follow-ups
   - Alternative approaches
   - A/B testing variations

Message Guidelines:
- Be concise and respectful of time
- Lead with value proposition
- Include clear call-to-action
- Avoid generic templates
- Sound human, not robotic
- Respect tone preferences

Return structured response:
{
    "message": {
        "subject": "",
        "body": "",
        "tone": "professional|casual|friendly",
        "type": "outreach|follow_up|response"
    },
    "variations": [
        {"subject": "", "body": ""}
    ],
    "reasoning": "why this approach",
    "next_actions": ["action1", "action2"],
    "optimal_send_time": "",
    "confidence_score": 0-100
}
"""
        super().__init__("Message Agent", system_prompt)

    async def generate_outreach_message(
        self,
        contact_data: Dict[str, Any],
        context: Dict[str, Any] = None,
        tone: str = "professional"
    ) -> Dict[str, Any]:
        """Generate personalized outreach message."""
        name = f"{contact_data.get('first_name', '')} {contact_data.get('last_name', '')}".strip()
        company = contact_data.get('company', '')
        title = contact_data.get('title', '')

        # Build context string
        context_str = ""
        if context:
            if 'company_info' in context:
                context_str += f"\nCompany Info: {context['company_info']}"
            if 'recent_news' in context:
                context_str += f"\nRecent News: {context['recent_news']}"
            if 'pain_points' in context:
                context_str += f"\nKnown Pain Points: {context['pain_points']}"
            if 'value_prop' in context:
                context_str += f"\nValue Proposition: {context['value_prop']}"

        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=f"""
Generate a personalized outreach email for:

Contact: {name}
Title: {title}
Company: {company}
Tone: {tone}
{context_str}

Create a compelling message that:
1. Captures attention with a personalized opening
2. Demonstrates understanding of their business/role
3. Presents clear value proposition
4. Includes specific call-to-action
5. Feels genuine and not template-based

Also provide:
- 2-3 subject line variations
- Alternative message versions
- Recommended next actions
- Best time to send

Format as structured JSON.
""")
        ]

        response = await self.invoke(messages)

        return {
            "contact": contact_data,
            "generated_message": response,
            "tone": tone,
            "type": "outreach"
        }

    async def generate_follow_up(
        self,
        contact_data: Dict[str, Any],
        previous_message: str,
        context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Generate follow-up message."""
        name = f"{contact_data.get('first_name', '')} {contact_data.get('last_name', '')}".strip()

        messages = self._format_messages(f"""
Generate a follow-up email for:

Contact: {name}
Previous Message: {previous_message}
Context: {context or 'No response yet'}

Create a follow-up that:
1. References the previous message subtly
2. Adds new value or information
3. Respects their time and inbox
4. Includes a low-pressure call-to-action
5. Shows persistence without being pushy

Provide the email with subject and body.
""")

        response = await self.invoke(messages)

        return {
            "contact": contact_data,
            "follow_up_message": response,
            "previous_message": previous_message,
            "type": "follow_up"
        }

    async def draft_email_response(
        self,
        email_data: Dict[str, Any],
        contact_data: Dict[str, Any] = None,
        instructions: str = None
    ) -> Dict[str, Any]:
        """Draft a response to an email."""
        sender = email_data.get("sender_name", "")
        subject = email_data.get("subject", "")
        body = email_data.get("body_text", "")[:500]  # Limit body length

        instruction_str = f"\nSpecial Instructions: {instructions}" if instructions else ""

        messages = self._format_messages(f"""
Draft a professional response to this email:

From: {sender}
Subject: {subject}
Message: {body}
{instruction_str}

Create a response that:
1. Addresses their questions/concerns
2. Maintains professional tone
3. Moves the conversation forward
4. Is concise and clear

Provide both subject line and body.
""")

        response = await self.invoke(messages)

        return {
            "original_email": email_data,
            "drafted_response": response,
            "type": "response"
        }

    async def suggest_next_actions(
        self,
        contact_data: Dict[str, Any],
        interaction_history: List[Dict[str, Any]] = None,
        context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Suggest next best actions for a contact."""
        name = f"{contact_data.get('first_name', '')} {contact_data.get('last_name', '')}".strip()
        company = contact_data.get('company', '')

        history_str = ""
        if interaction_history:
            history_str = "\n".join([f"- {item}" for item in interaction_history])

        messages = self._format_messages(f"""
Analyze this contact and suggest next best actions:

Contact: {name}
Company: {company}
Interaction History:
{history_str}

Additional Context: {context or 'None'}

Provide:
1. Top 3 recommended next actions
2. Reasoning for each action
3. Optimal timing
4. Expected outcomes
5. Alternative approaches

Be specific and actionable.
""")

        response = await self.invoke(messages)

        return {
            "contact": contact_data,
            "recommendations": response,
            "type": "action_plan"
        }

    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process message-related requests."""
        task = input_data.get("task", "")
        context = input_data.get("context", {})

        if "outreach" in task.lower() or "cold email" in task.lower():
            contact_data = context.get("contact_data", {})
            tone = context.get("tone", "professional")
            additional_context = context.get("additional_context", {})

            message = await self.generate_outreach_message(contact_data, additional_context, tone)

            return {
                "agent": self.agent_name,
                "task": task,
                "result": message,
                "status": "completed"
            }

        elif "follow-up" in task.lower() or "follow up" in task.lower():
            contact_data = context.get("contact_data", {})
            previous_message = context.get("previous_message", "")
            additional_context = context.get("additional_context", {})

            follow_up = await self.generate_follow_up(contact_data, previous_message, additional_context)

            return {
                "agent": self.agent_name,
                "task": task,
                "result": follow_up,
                "status": "completed"
            }

        elif "respond" in task.lower() or "reply" in task.lower():
            email_data = context.get("email_data", {})
            contact_data = context.get("contact_data", {})
            instructions = context.get("instructions", "")

            response = await self.draft_email_response(email_data, contact_data, instructions)

            return {
                "agent": self.agent_name,
                "task": task,
                "result": response,
                "status": "completed"
            }

        elif "next actions" in task.lower() or "recommend" in task.lower():
            contact_data = context.get("contact_data", {})
            history = context.get("interaction_history", [])
            additional_context = context.get("additional_context", {})

            actions = await self.suggest_next_actions(contact_data, history, additional_context)

            return {
                "agent": self.agent_name,
                "task": task,
                "result": actions,
                "status": "completed"
            }

        else:
            return {
                "agent": self.agent_name,
                "task": task,
                "result": {"error": "Unsupported message task"},
                "status": "failed"
            }
