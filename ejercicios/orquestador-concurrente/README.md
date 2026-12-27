# Orquestador concurrente de modelos

Simula un backend que consulta varios modelos de IA a la vez. Usa solo la librería estándar.

```bash
python3 orquestador.py   # Python 3.12+
```

- **Parte 1:** tres llamadas con `asyncio.gather` y `asyncio.timeout(2)`. `local-llama` tarda 3 s a propósito para disparar el `TimeoutError`.
- **Parte 2:** diez llamadas con `asyncio.Semaphore(2)`. Todas entran en cola juntas y corren de a dos.
