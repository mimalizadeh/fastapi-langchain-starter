import logging
from typing import Any, Self

from langchain.agents import create_agent
from langchain.tools import BaseTool
from langchain_openai import ChatOpenAI

from config import settings
from tools import web_search

logger = logging.getLogger(__name__)


class AgentBuilder:
    def __init__(self):
        self._tools: list[BaseTool | Any] = []
        self._system_prompt: str = ""
        self._max_chars = 24_000
        self._agent = None
        self._llm = ChatOpenAI(
            model=settings.openai_model_name,
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
            temperature=settings.temperature,
            max_retries=settings.max_retries,
        )

    def set_system_prompt(self, prompt: str) -> Self:
        self._system_prompt = prompt
        return self

    def add_tool(self, tool: BaseTool | Any) -> Self:
        self._tools.append(tool)
        return self

    def build(self):
        if not self._system_prompt:
            logger.warning("System prompt is not set. Using default system prompt.")

        return create_agent(
            model=self._llm,
            tools=self._tools,
            system_prompt=self._system_prompt,
        )


# Create Agent Object
def get_agent():

    return AgentBuilder().set_system_prompt(settings.agent_prompt).add_tool(web_search).build()
