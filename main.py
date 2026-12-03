from logging import basicConfig, getLogger

from fastapi import FastAPI

from config import settings
from routes.agent_route import agent_router

# Logging Config
basicConfig(level=settings.debug_level, format="%(asctime)s - %(levelname)s - %(message)s")
logger = getLogger(__name__)
logger.info(f"Starting {settings.app_name} with debug={settings.debug}")

# FastAPI service config
app = FastAPI(
    description="FastAPI - Langchain Starter Template",
    title=settings.app_name,
    debug=settings.debug,
)

app.include_router(agent_router, tags=["Agent"])
