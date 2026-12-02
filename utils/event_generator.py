import asyncio
import json
from collections.abc import AsyncIterator
from typing import Literal

from fastapi import Request
from langchain.messages import HumanMessage
from langgraph.graph.state import CompiledStateGraph


def _format_sse(event: str, payload: dict[str, object]) -> str:
    data = json.dumps(payload, ensure_ascii=False)
    return f"event: {event}\ndata: {data}\n\n"


async def _pump_projection(
    stream_iter: AsyncIterator[object],
    channel: Literal["reasoning", "message"],
    queue: asyncio.Queue[tuple[Literal["reasoning", "message"], str] | None],
) -> None:
    try:
        async for delta in stream_iter:
            text = str(delta) if delta is not None else ""
            if text:
                await queue.put((channel, text))
    finally:
        await queue.put(None)


async def _consume_message(
    request: Request,
    message: object,
) -> AsyncIterator[str]:
    reasoning_iter = getattr(message, "reasoning", None)
    text_iter = getattr(message, "text", None)

    if reasoning_iter is None and text_iter is None:
        return

    queue: asyncio.Queue[tuple[Literal["reasoning", "message"], str] | None] = asyncio.Queue()
    tasks: list[asyncio.Task[None]] = []

    if reasoning_iter is not None:
        tasks.append(asyncio.create_task(_pump_projection(reasoning_iter, "reasoning", queue)))
    if text_iter is not None:
        tasks.append(asyncio.create_task(_pump_projection(text_iter, "message", queue)))

    finished_producers = 0
    expected_producers = len(tasks)

    try:
        while finished_producers < expected_producers:
            if await request.is_disconnected():
                break

            item = await queue.get()
            if item is None:
                finished_producers += 1
                continue

            event_name, delta = item
            yield _format_sse(event_name, {"delta": delta})
    finally:
        for task in tasks:
            if not task.done():
                task.cancel()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)


async def event_generator(
    request: Request,
    agent: CompiledStateGraph,
    user_message: HumanMessage,
) -> AsyncIterator[str]:
    try:
        stream = await agent.astream_events(
            {"messages": [user_message]},
            version="v3",
        )

        async for message in stream.messages:
            if await request.is_disconnected():
                if hasattr(stream, "abort"):
                    await stream.abort()
                break

            async for sse_chunk in _consume_message(request, message):
                yield sse_chunk

        if not await request.is_disconnected():
            yield _format_sse("done", {})

    except Exception as exc:
        if not await request.is_disconnected():
            yield _format_sse("error", {"detail": str(exc)})
