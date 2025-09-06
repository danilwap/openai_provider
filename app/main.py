import os
import json
import uuid
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from .schemas import ChatRequest, ChatResponse
from .utils.streaming import to_plain_text

load_dotenv()
# выбираем провайдера
PROVIDER = os.environ.get("PROVIDER", "echo").lower()
print(f"Using provider: {PROVIDER}")


if PROVIDER == "openai":
    from .providers.openai_provider import OpenAIProvider as Provider
else:
    from .providers.echo import EchoProvider as Provider

provider = Provider()
app = FastAPI(title="AI Chat (Async + WS)")

# CORS на случай фронта на другом порту
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"],
)

@app.get("/health")
async def health():
    return {"status": "ok", "provider": PROVIDER}

@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    # REST без стриминга — собираем весь ответ
    text = await to_plain_text(provider.stream_answer(req.message))
    return ChatResponse(reply=text)

@app.websocket("/ws")
async def ws_chat(socket: WebSocket):
    await socket.accept()
    session_id = str(uuid.uuid4())

    try:
        while True:
            # клиент шлёт JSON: {"message": "..."}
            raw = await socket.receive_text()
            data = json.loads(raw)
            message = data.get("message", "").strip()
            if not message:
                await socket.send_text(json.dumps({"type": "error", "msg": "empty message"}))
                continue

            # начнём стриминг
            await socket.send_text(json.dumps({"type": "start", "session_id": session_id}))

            async for chunk in provider.stream_answer(message):
                await socket.send_text(json.dumps({"type": "delta", "text": chunk}))

            await socket.send_text(json.dumps({"type": "end"}))

    except WebSocketDisconnect:
        # клиент закрыл соединение
        pass
