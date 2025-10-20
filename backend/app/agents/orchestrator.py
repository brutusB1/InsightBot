from typing import Dict, Any, List, Annotated
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage
from .base_agent import BaseAgent
import logging

logger = logging.getLogger(__name__)


# Define the state that will be passed between agents
class AgentState(Dict):
    """State that gets passed between agents in the graph."""
    messages: List[Any]
    task: str
    context: Dict[str, Any]
    results: Dict[str, Any]
    next_action: str


class OrchestratorAgent(BaseAgent):
    """
    Orchestrator Agent - The supervisor that coordinates all other agents.

    Responsibilities:
    - Analyze user requests
    - Route tasks to appropriate agents
    - Coordinate multi-agent workflows
    - Synthesize final responses
    """

    def __init__(self):
        system_prompt = """You are the Orchestrator Agent, the supervisor of a multi-agent system for CRM integration and inbox intelligence.

Your responsibilities:
1. Analyze user requests and determine which agents to activate
2. Break down complex tasks into sub-tasks for different agents
3. Coordinate agent workflows and data flow
4. Synthesize results from multiple agents into coherent responses

Available agents you can coordinate:
- CRM Agent: Fetches and syncs data from CRMs (HubSpot, Salesforce, Attio)
- Email Agent: Scans and analyzes emails from Gmail/Outlook
- Research Agent: Enriches contact data from web sources
- Message Agent: Generates personalized messages and recommendations

When given a task:
1. Identify which agents are needed
2. Determine the sequence of operations
3. Specify what data each agent needs
4. Define the expected output format

Respond in JSON format:
{
    "agents_needed": ["agent1", "agent2"],
    "workflow": [
        {"agent": "agent1", "task": "description", "input": {}},
        {"agent": "agent2", "task": "description", "input": {}}
    ],
    "reasoning": "why this workflow"
}
"""
        super().__init__("Orchestrator", system_prompt)

    async def analyze_request(self, user_request: str) -> Dict[str, Any]:
        """Analyze user request and create execution plan."""
        messages = self._format_messages(f"""
Analyze this user request and create an execution plan:

User Request: {user_request}

Determine:
1. What is the user trying to accomplish?
2. Which agents should be involved?
3. What's the optimal sequence of operations?
4. What data needs to be passed between agents?

Return a structured plan in JSON format.
""")

        response = await self.invoke(messages)

        # Parse the response and create execution plan
        # In a production system, you'd want more robust JSON parsing
        return {
            "request": user_request,
            "plan": response,
            "status": "planned"
        }

    async def route_task(self, state: AgentState) -> str:
        """Determine which agent should handle the task next."""
        task = state.get("task", "")
        context = state.get("context", {})

        # Simple routing logic - can be made more sophisticated
        if "crm" in task.lower() or "contact" in task.lower() or "prospect" in task.lower():
            return "crm_agent"
        elif "email" in task.lower() or "inbox" in task.lower():
            return "email_agent"
        elif "research" in task.lower() or "enrich" in task.lower():
            return "research_agent"
        elif "message" in task.lower() or "compose" in task.lower() or "draft" in task.lower():
            return "message_agent"
        else:
            return "end"

    def create_workflow_graph(self, crm_agent, email_agent, research_agent, message_agent):
        """Create the LangGraph workflow for agent orchestration."""

        # Define the graph
        workflow = StateGraph(AgentState)

        # Add nodes for each agent
        workflow.add_node("orchestrator", self._orchestrator_node)
        workflow.add_node("crm_agent", lambda state: crm_agent.process(state))
        workflow.add_node("email_agent", lambda state: email_agent.process(state))
        workflow.add_node("research_agent", lambda state: research_agent.process(state))
        workflow.add_node("message_agent", lambda state: message_agent.process(state))

        # Define the flow
        workflow.set_entry_point("orchestrator")

        # Add conditional edges based on routing logic
        workflow.add_conditional_edges(
            "orchestrator",
            self.route_task,
            {
                "crm_agent": "crm_agent",
                "email_agent": "email_agent",
                "research_agent": "research_agent",
                "message_agent": "message_agent",
                "end": END
            }
        )

        # Each agent can route back to orchestrator or end
        for agent in ["crm_agent", "email_agent", "research_agent", "message_agent"]:
            workflow.add_edge(agent, "orchestrator")

        return workflow.compile()

    async def _orchestrator_node(self, state: AgentState) -> AgentState:
        """Process orchestrator logic."""
        # This is where the orchestrator makes decisions
        task = state.get("task", "")

        # Analyze and update state
        state["next_action"] = await self.route_task(state)

        return state

    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process a request through the orchestrator."""
        user_request = input_data.get("request", "")

        # Analyze the request
        plan = await self.analyze_request(user_request)

        return {
            "agent": self.agent_name,
            "plan": plan,
            "status": "completed"
        }
