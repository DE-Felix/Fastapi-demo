import json

import httpx
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from starlette import status

from config.ai_conf import settings

router = APIRouter(prefix="/api/ai", tags=["ai"])


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage]


@router.post("/chat")
async def chat(data: ChatRequest):
    """把 AI 请求代理到 DashScope，密钥只留在后端。"""
    if not settings.dashscope_api_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI 服务未配置：请在后端 .env 中设置 DASHSCOPE_API_KEY",
        )

    headers = {
        "Authorization": f"Bearer {settings.dashscope_api_key}",
        "Content-Type": "application/json",
        "X-DashScope-SSE": "enable",
    }
    payload = {
        "model": settings.dashscope_model,
        "messages": [message.model_dump() for message in data.messages],
        "stream": True,
    }

    client = httpx.AsyncClient(
        timeout=httpx.Timeout(connect=10.0, read=120.0, write=30.0, pool=10.0)
    )
    request = client.build_request(
        "POST", settings.dashscope_api_url, json=payload, headers=headers
    )

    try:
        upstream = await client.send(request, stream=True)
    except httpx.HTTPError as exc:
        await client.aclose()
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"AI 服务连接失败: {exc}",
        )

    if upstream.status_code != 200:
        raw = await upstream.aread()
        await upstream.aclose()
        await client.aclose()
        try:
            message = json.loads(raw).get("error", {}).get("message") or raw.decode(
                "utf-8", "ignore"
            )
        except (ValueError, AttributeError):
            message = raw.decode("utf-8", "ignore")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"AI 服务返回 {upstream.status_code}: {message}",
        )

    async def event_stream():
        try:
            async for chunk in upstream.aiter_raw():
                yield chunk
        finally:
            await upstream.aclose()
            await client.aclose()

    return StreamingResponse(event_stream(), media_type="text/event-stream")
