"""Proveedor simulado: responde texto fijo, sin API key ni conexión."""

import asyncio
from collections.abc import AsyncIterator

from clients import BaseLLMClient
from schemas import ChatMessage, LLMResponse

MOCK_ANSWER = (
    "[Respuesta simulada] La entropía mide cuán desordenado está un sistema, "
    "o de cuántas formas distintas se puede acomodar sin que se note la diferencia. "
    "En un sistema aislado tiende a aumentar."
)


class MockClient(BaseLLMClient):
    async def generate(self, messages: list[ChatMessage]) -> LLMResponse:
        await asyncio.sleep(0.5)  # simula la espera de la red sin bloquear
        return LLMResponse(content=MOCK_ANSWER)

    async def stream(self, messages: list[ChatMessage]) -> AsyncIterator[str]:
        for word in MOCK_ANSWER.split(" "):
            await asyncio.sleep(0.05)
            yield word + " "

    async def close(self) -> None:
        pass  # no abre conexiones
