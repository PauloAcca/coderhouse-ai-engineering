"""Prueba el cliente en modo normal y en streaming."""

import asyncio
from pathlib import Path

from dotenv import load_dotenv

from manager import AsyncLLMManager
from schemas import ChatMessage, ModelConfig


async def main() -> None:
    load_dotenv(Path(__file__).with_name(".env"))

    try:
        client = AsyncLLMManager(ModelConfig(temperature=0.7, max_tokens=500)).get_client()
    except ValueError as error:
        print(f"[Error de configuración] {error}")
        return

    messages = [ChatMessage(role="user", content="¿Qué es la entropía? Respondé en pocas líneas.")]

    try:
        print(f"Modelo: {client.model}\n")

        print("--- Modo normal ---")
        response = await client.generate(messages)
        print(response.content if response.ok else f"[Error] {response.error}")

        print("\n--- Streaming ---")
        async for token in client.stream(messages):
            print(token, end="", flush=True)
        print()
    finally:
        await client.close()


if __name__ == "__main__":
    asyncio.run(main())
