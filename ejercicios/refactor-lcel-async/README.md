# Refactorización a LCEL asíncrono

El cliente del Módulo 1 (`pre-entrega-1/`) pasado a una cadena declarativa:
`ChatPromptTemplate | modelo | StrOutputParser()`, ejecutada con `await chain.ainvoke(...)`.

```bash
pip install -r requirements.txt
python3 main.py
```

Sin configurar nada usa un modelo simulado de LangChain. Para usar un modelo real,
copiá `.env.example` a `.env`, cambiá `LLM_PROVIDER` y cargá la API key.
