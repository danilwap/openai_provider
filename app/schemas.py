from pydantic import BaseModel, Field
from typing import Optional


class ChatRequest(BaseModel):
    message: str = Field(..., max_length=1)
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    reply: str
