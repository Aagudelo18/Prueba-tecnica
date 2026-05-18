import asyncio
import logging
from collections import Counter

from app.config import settings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "Eres un analista de marketing senior. Recibes datos resumidos de leads y "
    "devuelves un resumen ejecutivo en español con tres secciones claramente "
    "tituladas: 1) Análisis general, 2) Fuente que más rinde, "
    "3) Recomendaciones de negocio. Sé conciso y accionable."
)


def _formatear_leads(leads: list[dict]) -> str:
    if not leads:
        return "No hay leads que cumplan el filtro."

    por_fuente: Counter[str] = Counter()
    presupuesto_por_fuente: dict[str, float] = {}
    for lead in leads:
        fuente = lead.get("fuente", "otro")
        por_fuente[fuente] += 1
        presupuesto_por_fuente[fuente] = (
            presupuesto_por_fuente.get(fuente, 0.0) + float(lead.get("presupuesto") or 0)
        )

    lineas = [f"Total de leads: {len(leads)}", "Distribución por fuente:"]
    for fuente, cantidad in por_fuente.most_common():
        acumulado = presupuesto_por_fuente.get(fuente, 0.0)
        lineas.append(
            f"  - {fuente}: {cantidad} leads, presupuesto acumulado ${acumulado:,.2f}"
        )

    productos = [lead.get("producto_interes") for lead in leads if lead.get("producto_interes")]
    if productos:
        top_productos = Counter(productos).most_common(3)
        lineas.append("Productos de interés más mencionados:")
        for producto, cantidad in top_productos:
            lineas.append(f"  - {producto}: {cantidad}")

    return "\n".join(lineas)


async def _respuesta_mock(contexto: str) -> str:
    await asyncio.sleep(1)
    return (
        "RESUMEN EJECUTIVO (modo simulado)\n\n"
        "1) Análisis general\n"
        f"Se analizaron los siguientes datos agregados:\n{contexto}\n\n"
        "2) Fuente que más rinde\n"
        "La fuente con mayor volumen y presupuesto acumulado representa la "
        "principal palanca de adquisición y debería recibir mayor inversión "
        "publicitaria a corto plazo.\n\n"
        "3) Recomendaciones de negocio\n"
        "- Reasignar parte del presupuesto a la fuente líder para escalar resultados.\n"
        "- Diseñar campañas de retargeting para las fuentes con menor conversión.\n"
        "- Hacer seguimiento personalizado a los leads con mayor presupuesto declarado.\n"
        "- Evaluar la creación de landing pages segmentadas por producto de interés."
    )


async def _respuesta_openai(contexto: str) -> str:
    from openai import AsyncOpenAI

    client = AsyncOpenAI(api_key=settings.openai_api_key)
    completion = await client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    "Analiza estos datos de marketing y devuélveme un resumen "
                    "ejecutivo con análisis general, la fuente que más rinde y "
                    f"recomendaciones de negocio.\n\nDatos:\n{contexto}"
                ),
            },
        ],
        temperature=0.4,
    )
    return completion.choices[0].message.content or ""


async def generar_resumen(leads: list[dict]) -> tuple[str, str]:
    contexto = _formatear_leads(leads)
    if settings.openai_api_key:
        try:
            return await _respuesta_openai(contexto), "openai"
        except Exception as exc:
            logger.warning("OpenAI falló (%s: %s). Usando mock.", type(exc).__name__, exc)
            return await _respuesta_mock(contexto), "mock"
    return await _respuesta_mock(contexto), "mock"
