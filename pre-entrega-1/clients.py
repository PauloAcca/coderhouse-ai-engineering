"""Interfaz común y los dos proveedores."""

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

import anthropic
import openai
from anthropic import AsyncAnthropic
from openai import AsyncOpenAI

from schemas import ChatMessage, LLMResponse, ModelConfig


class BaseLLMClient(ABC):
    def __init__(self, model: str, config: ModelConfig) -> None:
        self.model = model
        self.config = config

    @abstractmethod
    async def generate(self, messages: list[ChatMessage]) -> LLMResponse:
        """Devuelve la respuesta completa."""

    @abstractmethod
    async def stream(self, messages: list[ChatMessage]) -> AsyncIterator[str]:
        """Devuelve los fragmentos de texto a medida que llegan."""
        yield ""  # el `yield` hace que la firma sea la de un generador asíncrono

    @abstractmethod
    async def close(self) -> None:
        """Cierra las conexiones HTTP."""


def describe_error(error: Exception) -> str:
    """Traduce una excepción de cualquiera de los dos SDK a un mensaje claro."""
    # El orden importa: las clases específicas van antes que las generales.
    match error:
        case openai.AuthenticationError() | anthropic.AuthenticationError():
            return "API key inválida. Revisá el archivo .env."
        case openai.RateLimitError() | anthropic.RateLimitError():
            return "Límite de uso o cuota alcanzado (429). Probá más tarde o revisá tu saldo."
        case openai.APIConnectionError() | anthropic.APIConnectionError():
            return "No se pudo conectar con la API. Revisá tu conexión."
        case openai.APIStatusError() | anthropic.APIStatusError():
            return f"La API devolvió un error {error.status_code}: {error.message}"
        case _:
            return f"Falló la llamada ({type(error).__name__}): {error}"


class OpenAIClient(BaseLLMClient):
    def __init__(self, api_key: str, model: str, config: ModelConfig) -> None:
        super().__init__(model, config)
        # El SDK ya reintenta solo (2 veces, con espera) los 429, 5xx y cortes de red.
        self._client = AsyncOpenAI(api_key=api_key)

    def _params(self, messages: list[ChatMessage]) -> dict:
        params = {
            "model": self.model,
            "messages": [m.model_dump() for m in messages],
            "temperature": self.config.temperature,
            "max_completion_tokens": self.config.max_tokens,
        }
        # Los modelos GPT-6 solo aceptan `temperature` con el razonamiento apagado.
        if self.model.startswith("gpt-6"):
            params["reasoning_effort"] = "none"
        return params

    async def generate(self, messages: list[ChatMessage]) -> LLMResponse:
        try:
            response = await self._client.chat.completions.create(**self._params(messages))
            return LLMResponse(content=response.choices[0].message.content or "")
        except Exception as error:
            return LLMResponse(error=describe_error(error))

    async def stream(self, messages: list[ChatMessage]) -> AsyncIterator[str]:
        try:
            response = await self._client.chat.completions.create(
                **self._params(messages), stream=True
            )
            async with response:
                async for chunk in response:
                    if chunk.choices and chunk.choices[0].delta.content:
                        yield chunk.choices[0].delta.content
        # `Exception` y no solo los errores del SDK: un corte a mitad del stream
        # puede salir como un error de la librería HTTP.
        except Exception as error:
            yield f"\n[Error] {describe_error(error)}"

    async def close(self) -> None:
        await self._client.close()


class AnthropicClient(BaseLLMClient):
    def __init__(self, api_key: str, model: str, config: ModelConfig) -> None:
        super().__init__(model, config)
        # La versión 2023-06-01 de la API todavía acepta `temperature`;
        # la que usa el SDK por defecto la rechaza.
        self._client = AsyncAnthropic(
            api_key=api_key,
            default_headers={"anthropic-version": "2023-06-01"},
        )

    def _params(self, messages: list[ChatMessage]) -> dict:
        params = {
            "model": self.model,
            "max_tokens": self.config.max_tokens,
            "messages": [m.model_dump() for m in messages if m.role != "system"],
            # Anthropic acepta de 0 a 1; OpenAI, de 0 a 2.
            "extra_body": {"temperature": min(self.config.temperature, 1.0)},
        }
        # En Anthropic las instrucciones de sistema van en un parámetro aparte.
        system = "\n".join(m.content for m in messages if m.role == "system")
        if system:
            params["system"] = system
        return params

    async def generate(self, messages: list[ChatMessage]) -> LLMResponse:
        try:
            response = await self._client.messages.create(**self._params(messages))
            text = "".join(block.text for block in response.content if block.type == "text")
            return LLMResponse(content=text)
        except Exception as error:
            return LLMResponse(error=describe_error(error))

    async def stream(self, messages: list[ChatMessage]) -> AsyncIterator[str]:
        try:
            async with self._client.messages.stream(**self._params(messages)) as response:
                async for text in response.text_stream:
                    yield text
        except Exception as error:
            yield f"\n[Error] {describe_error(error)}"

    async def close(self) -> None:
        await self._client.close()
