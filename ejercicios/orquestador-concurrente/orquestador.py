"""Orquestador concurrente de modelos (simulado). Requiere Python 3.12+."""

import asyncio
import logging

TIMEOUT_TOTAL = 2.0

logging.basicConfig(
    format="%(asctime)s.%(msecs)03d | %(message)s",
    datefmt="%H:%M:%S",
    level=logging.INFO,
)
log = logging.getLogger(__name__)


async def simular_llamada(nombre: str, latencia: float) -> str:
    """Simula una llamada de red a un modelo."""
    log.info("%s: inicia (latencia %.1fs)", nombre, latencia)
    try:
        await asyncio.sleep(latencia)
    except asyncio.CancelledError:
        log.warning("%s: cancelada", nombre)
        raise  # siempre re-lanzar, si no el timeout no funciona
    log.info("%s: termina", nombre)
    return f"respuesta de {nombre}"


async def gpt_4_call() -> str:
    return await simular_llamada("gpt-4", 1.0)


async def claude_3_call() -> str:
    return await simular_llamada("claude-3", 1.5)


async def local_llama_call() -> str:
    # Tarda más que el timeout a propósito, para ver el manejo del error.
    return await simular_llamada("local-llama", 3.0)


async def consultar_modelos() -> None:
    """Dispara las tres llamadas a la vez, con un tiempo máximo total."""
    log.info("--- Parte 1: tres modelos en paralelo ---")
    tareas = [
        asyncio.create_task(llamada())
        for llamada in (gpt_4_call, claude_3_call, local_llama_call)
    ]
    try:
        async with asyncio.timeout(TIMEOUT_TOTAL):
            await asyncio.gather(*tareas)
    except TimeoutError:
        log.error("Timeout: se superaron los %.1fs", TIMEOUT_TOTAL)

    # Lo que llegó a tiempo no se pierde.
    for tarea in tareas:
        if not tarea.cancelled():
            log.info("OK: %s", tarea.result())


async def llamada_limitada(semaforo: asyncio.Semaphore, numero: int) -> str:
    """Espera un lugar libre en el semáforo antes de llamar."""
    log.info("llamada-%02d: en cola", numero)
    async with semaforo:
        return await simular_llamada(f"llamada-{numero:02d}", 0.3)


async def simular_con_limite(total: int = 10, simultaneas: int = 2) -> None:
    """Dispara `total` llamadas, pero solo corren `simultaneas` a la vez."""
    log.info("--- Parte 2: %d llamadas, máximo %d a la vez ---", total, simultaneas)
    semaforo = asyncio.Semaphore(simultaneas)
    try:
        async with asyncio.timeout(TIMEOUT_TOTAL):
            respuestas = await asyncio.gather(
                *(llamada_limitada(semaforo, n) for n in range(1, total + 1))
            )
        log.info("OK: %d respuestas", len(respuestas))
    except TimeoutError:
        log.error("Timeout: se superaron los %.1fs", TIMEOUT_TOTAL)


async def main() -> None:
    await consultar_modelos()
    await simular_con_limite()
    log.info("Fin: el programa terminó sin romperse")


if __name__ == "__main__":
    asyncio.run(main())
