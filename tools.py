import logging

from langchain.tools import tool
from tavily import TavilyClient

from config import settings

logger = logging.getLogger(__name__)

tavily_client = TavilyClient(api_key=settings.tavily_api_key)


@tool
def web_search(query: str):
    """With this tool you can search query in web get more inforamtion

    Args:
        query (str): tool serach this query in web
    """
    logger.info(f"Searching in web for {query}")
    return tavily_client.search(query=query)
