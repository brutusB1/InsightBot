from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional
import logging

from ...agents.orchestrator import OrchestratorAgent
from ...agents.crm_agent import CRMAgent
from ...agents.email_agent import EmailAgent
from ...agents.research_agent import ResearchAgent
from ...agents.message_agent import MessageAgent

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize agents
orchestrator = OrchestratorAgent()
crm_agent = CRMAgent()
email_agent = EmailAgent()
research_agent = ResearchAgent()
message_agent = MessageAgent()


class AgentRequest(BaseModel):
    task: str
    context: Optional[Dict[str, Any]] = {}


class OrchestratorRequest(BaseModel):
    request: str


@router.post("/orchestrate")
async def orchestrate_task(request: OrchestratorRequest):
    """
    Main orchestration endpoint - send any request and let the orchestrator
    determine which agents to use.
    """
    try:
        result = await orchestrator.process({
            "request": request.request
        })
        return result
    except Exception as e:
        logger.error(f"Orchestration error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/crm")
async def run_crm_agent(request: AgentRequest):
    """Run CRM agent with specific task."""
    try:
        result = await crm_agent.process({
            "task": request.task,
            "context": request.context
        })
        return result
    except Exception as e:
        logger.error(f"CRM agent error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/email")
async def run_email_agent(request: AgentRequest):
    """Run Email agent with specific task."""
    try:
        result = await email_agent.process({
            "task": request.task,
            "context": request.context
        })
        return result
    except Exception as e:
        logger.error(f"Email agent error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/research")
async def run_research_agent(request: AgentRequest):
    """Run Research agent with specific task."""
    try:
        result = await research_agent.process({
            "task": request.task,
            "context": request.context
        })
        return result
    except Exception as e:
        logger.error(f"Research agent error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/message")
async def run_message_agent(request: AgentRequest):
    """Run Message agent with specific task."""
    try:
        result = await message_agent.process({
            "task": request.task,
            "context": request.context
        })
        return result
    except Exception as e:
        logger.error(f"Message agent error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status")
async def get_agents_status():
    """Get status of all agents."""
    return {
        "orchestrator": "active",
        "crm_agent": "active",
        "email_agent": "active",
        "research_agent": "active",
        "message_agent": "active",
        "total_agents": 5
    }
