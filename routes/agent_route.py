from typing import Annotated

from fastapi import APIRouter, Depends, Request, status
from fastapi.responses import JSONResponse, StreamingResponse
from langgraph.graph.state import CompiledStateGraph
from pydantic import BaseModel

from agent import get_agent
from utils.build_prompt import build_user_message
from utils.event_generator import event_generator

agent_router = APIRouter(prefix="/agent")


class Answer(BaseModel):
    answer: str


@agent_router.post("/chat", status_code=status.HTTP_200_OK)
async def chat(
    answer: Answer,
    agent: Annotated[CompiledStateGraph, Depends(get_agent)],
) -> JSONResponse:
    message = build_user_message(answer.answer)
    response = await agent.ainvoke({"messages": [message]})
    return JSONResponse({"response": response["messages"][-1].content})


@agent_router.post("/chat/stream", status_code=status.HTTP_200_OK)
async def chat_stream(
    request: Request,
    answer: Answer,
    agent: Annotated[CompiledStateGraph, Depends(get_agent)],
) -> StreamingResponse:
    headers = {
        "X-Accel-Buffering": "no",
        "Cache-Control": "no-cache, no-transform",
        "Connection": "keep-alive",
    }
    user_message = build_user_message(answer.answer)

    return StreamingResponse(
        content=event_generator(request=request, agent=agent, user_message=user_message),
        media_type="text/event-stream",
        headers=headers,
    )
