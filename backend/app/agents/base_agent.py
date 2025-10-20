from typing import Optional, Dict, Any, List
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from ..core.config import settings
import logging

logger = logging.getLogger(__name__)


class BaseAgent:
    """Base class for all agents with LLM provider fallback."""

    def __init__(self, agent_name: str, system_prompt: str):
        self.agent_name = agent_name
        self.system_prompt = system_prompt
        self.primary_llm = self._get_primary_llm()
        self.fallback_llm = self._get_fallback_llm()

    def _get_primary_llm(self):
        """Get primary LLM based on settings."""
        if settings.DEFAULT_LLM_PROVIDER == "openai":
            return ChatOpenAI(
                model="gpt-4-turbo-preview",
                temperature=0.7,
                api_key=settings.OPENAI_API_KEY
            )
        else:
            return ChatAnthropic(
                model="claude-3-5-sonnet-20241022",
                temperature=0.7,
                api_key=settings.ANTHROPIC_API_KEY
            )

    def _get_fallback_llm(self):
        """Get fallback LLM."""
        if settings.FALLBACK_LLM_PROVIDER == "anthropic":
            return ChatAnthropic(
                model="claude-3-5-sonnet-20241022",
                temperature=0.7,
                api_key=settings.ANTHROPIC_API_KEY
            )
        else:
            return ChatOpenAI(
                model="gpt-4-turbo-preview",
                temperature=0.7,
                api_key=settings.OPENAI_API_KEY
            )

    async def invoke(self, messages: List[Any], use_fallback: bool = False) -> str:
        """Invoke LLM with fallback support."""
        llm = self.fallback_llm if use_fallback else self.primary_llm

        try:
            # Add system message at the beginning
            full_messages = [SystemMessage(content=self.system_prompt)] + messages
            response = await llm.ainvoke(full_messages)
            return response.content
        except Exception as e:
            logger.error(f"{self.agent_name} - LLM invocation error: {str(e)}")
            if not use_fallback:
                logger.info(f"{self.agent_name} - Falling back to secondary LLM")
                return await self.invoke(messages, use_fallback=True)
            raise

    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process input and return output. Override in subclasses."""
        raise NotImplementedError("Subclasses must implement process method")

    def _format_messages(self, user_input: str) -> List[Any]:
        """Format user input as messages."""
        return [HumanMessage(content=user_input)]
