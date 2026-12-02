from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from agent import get_agent
from utils.build_prompt import build_user_message

agent_router = APIRouter(prefix="/agent")


class Answer(BaseModel):
    answer: str


@agent_router.post("/chat", status_code=status.HTTP_200_OK)
async def chat(answer: Answer, agent: Annotated[..., Depends(get_agent)]):

    message = build_user_message(answer.answer)
    response = agent.invoke({"messages": [message]})

    return JSONResponse({"response": response["messages"][-1].content})
