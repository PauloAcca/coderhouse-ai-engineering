"""Modelos de Pydantic para las entradas y salidas del cliente."""

from typing import Literal

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1)


class ModelConfig(BaseModel):
    temperature: float = Field(default=0.7, ge=0, le=2)
    max_tokens: int = Field(default=500, gt=0)


class LLMResponse(BaseModel):
    """Respuesta completa. Si algo falló, `error` trae el motivo."""

    content: str = ""
    error: str | None = None

    @property
    def ok(self) -> bool:
        return self.error is None
