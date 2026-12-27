# Pre-entrega 1: Unified Async LLM Client

Cliente asíncrono que habla con OpenAI o Anthropic a través de la misma interfaz.

## Cómo correrlo

Necesitás Python 3.12+. Desde esta carpeta:

```bash
python3.12 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python main.py
```

`main.py` pregunta "¿Qué es la entropía?" en modo normal y en streaming.

Por defecto usa el proveedor `mock`, que devuelve una respuesta de ejemplo y no necesita API key.
Para usar una API real, cambiá `LLM_PROVIDER` en `.env` y completá la key.

## Variables de entorno

| Variable | Para qué |
|---|---|
| `LLM_PROVIDER` | `mock`, `openai` o `anthropic` |
| `OPENAI_API_KEY` | Key de OpenAI, si usás ese proveedor |
| `ANTHROPIC_API_KEY` | Key de Anthropic, si usás ese proveedor |
| `OPENAI_MODEL` | Opcional. Por defecto `gpt-6-luna` |
| `ANTHROPIC_MODEL` | Opcional. Por defecto `claude-haiku-4-5` |

## Archivos

- `schemas.py`: `ChatMessage`, `ModelConfig` y `LLMResponse` (Pydantic).
- `clients.py`: `BaseLLMClient` (abstracta), `OpenAIClient` y `AnthropicClient`.
- `mock_client.py`: `MockClient`, el proveedor simulado.
- `manager.py`: `AsyncLLMManager`, que elige el cliente según `LLM_PROVIDER`.
- `main.py`: script de validación.

## Errores

Los errores de API key, rate limit y red no cortan el programa:

- `generate()` devuelve un `LLMResponse` con el campo `error`.
- `stream()` entrega un último fragmento que empieza con `[Error]`.

Antes de rendirse, los SDK reintentan solos dos veces los 429, 5xx y cortes de red.

## Sobre `temperature`

- Anthropic acepta de 0 a 1, así que un valor mayor se recorta a 1.
- El modelo y la versión de la API de Anthropic están elegidos para que `temperature` siga funcionando: los más nuevos la rechazan.
- Si cambiás de modelo, puede que no acepte ese parámetro.
