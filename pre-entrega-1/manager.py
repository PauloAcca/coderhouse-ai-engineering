"""Elige el proveedor según las variables de entorno."""

import os

from clients import AnthropicClient, BaseLLMClient, OpenAIClient
from mock_client import MockClient
from schemas import ModelConfig


class AsyncLLMManager:
    # proveedor: (clase, variable de la API key, variable del modelo, modelo por defecto)
    PROVIDERS = {
        "openai": (OpenAIClient, "OPENAI_API_KEY", "OPENAI_MODEL", "gpt-6-luna"),
        "anthropic": (AnthropicClient, "ANTHROPIC_API_KEY", "ANTHROPIC_MODEL", "claude-haiku-4-5"),
    }

    def __init__(self, config: ModelConfig | None = None) -> None:
        self.config = config or ModelConfig()

    def get_client(self) -> BaseLLMClient:
        provider = os.getenv("LLM_PROVIDER", "").strip().lower()
        if provider == "mock":
            return MockClient("mock", self.config)
        if provider not in self.PROVIDERS:
            raise ValueError(f"LLM_PROVIDER tiene que ser 'mock', 'openai' o 'anthropic', no '{provider}'.")

        client_class, key_var, model_var, default_model = self.PROVIDERS[provider]
        api_key = os.getenv(key_var)
        if not api_key:
            raise ValueError(f"Falta {key_var} en el archivo .env.")

        return client_class(api_key, os.getenv(model_var) or default_model, self.config)
