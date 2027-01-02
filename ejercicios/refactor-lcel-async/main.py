"""Cadena LCEL asíncrona: ChatPromptTemplate -> modelo -> StrOutputParser."""

import asyncio
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.language_models import BaseChatModel, FakeListChatModel
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "Sos un asistente claro y conciso. Respondé en pocas líneas."),
        ("human", "{pregunta}"),
    ]
)


def crear_modelo() -> BaseChatModel:
    """Elige el modelo según LLM_PROVIDER. Sin configurar, usa el simulado."""
    provider = os.getenv("LLM_PROVIDER", "mock").strip().lower()

    if provider == "mock":
        return FakeListChatModel(
            responses=["[Respuesta simulada] La entropía mide el desorden de un sistema."]
        )
    if provider == "openai":
        return ChatOpenAI(
            model=os.getenv("OPENAI_MODEL", "gpt-6-luna"),
            temperature=0.7,
            max_tokens=500,
            # Los modelos GPT-6 solo aceptan `temperature` con el razonamiento apagado.
            reasoning_effort="none",
        )
    if provider == "anthropic":
        return ChatAnthropic(
            model=os.getenv("ANTHROPIC_MODEL", "claude-haiku-4-5"),
            temperature=0.7,
            max_tokens=500,
            # Esta versión de la API todavía acepta `temperature`.
            default_headers={"anthropic-version": "2023-06-01"},
        )
    raise ValueError(f"LLM_PROVIDER tiene que ser 'mock', 'openai' o 'anthropic', no '{provider}'.")


async def main() -> None:
    load_dotenv(Path(__file__).with_name(".env"))

    chain = prompt | crear_modelo() | StrOutputParser()
    respuesta = await chain.ainvoke({"pregunta": "¿Qué es la entropía?"})

    print(respuesta)


if __name__ == "__main__":
    asyncio.run(main())
