from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
import logging

from ...agents.message_agent import MessageAgent

logger = logging.getLogger(__name__)

router = APIRouter()

message_agent = MessageAgent()


class GenerateOutreachRequest(BaseModel):
    contact_data: Dict[str, Any]
    context: Optional[Dict[str, Any]] = None
    tone: Optional[str] = "professional"


class GenerateFollowUpRequest(BaseModel):
    contact_data: Dict[str, Any]
    previous_message: str
    context: Optional[Dict[str, Any]] = None


class DraftResponseRequest(BaseModel):
    email_data: Dict[str, Any]
    contact_data: Optional[Dict[str, Any]] = None
    instructions: Optional[str] = None


class NextActionsRequest(BaseModel):
    contact_data: Dict[str, Any]
    interaction_history: Optional[List[Dict[str, Any]]] = None
    context: Optional[Dict[str, Any]] = None


@router.post("/generate/outreach")
async def generate_outreach(request: GenerateOutreachRequest):
    """Generate personalized outreach message."""
    try:
        result = await message_agent.generate_outreach_message(
            contact_data=request.contact_data,
            context=request.context,
            tone=request.tone
        )
        return result
    except Exception as e:
        logger.error(f"Error generating outreach: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate/followup")
async def generate_followup(request: GenerateFollowUpRequest):
    """Generate follow-up message."""
    try:
        result = await message_agent.generate_follow_up(
            contact_data=request.contact_data,
            previous_message=request.previous_message,
            context=request.context
        )
        return result
    except Exception as e:
        logger.error(f"Error generating follow-up: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/draft/response")
async def draft_response(request: DraftResponseRequest):
    """Draft response to an email."""
    try:
        result = await message_agent.draft_email_response(
            email_data=request.email_data,
            contact_data=request.contact_data,
            instructions=request.instructions
        )
        return result
    except Exception as e:
        logger.error(f"Error drafting response: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/actions/suggest")
async def suggest_actions(request: NextActionsRequest):
    """Suggest next best actions for a contact."""
    try:
        result = await message_agent.suggest_next_actions(
            contact_data=request.contact_data,
            interaction_history=request.interaction_history,
            context=request.context
        )
        return result
    except Exception as e:
        logger.error(f"Error suggesting actions: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
