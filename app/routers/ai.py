from fastapi import APIRouter

from app.database import get_leads_collection
from app.models import AISummaryRequest, AISummaryResponse
from app.services.ai_service import generar_resumen

router = APIRouter(prefix="/leads/ai", tags=["ai"])


@router.post("/summary", response_model=AISummaryResponse)
async def resumen_ia(payload: AISummaryRequest) -> dict:
    coll = get_leads_collection()
    query: dict = {"deleted_at": None}
    if payload.fuente is not None:
        query["fuente"] = payload.fuente.value
    if payload.desde or payload.hasta:
        rango: dict = {}
        if payload.desde:
            rango["$gte"] = payload.desde
        if payload.hasta:
            rango["$lte"] = payload.hasta
        query["created_at"] = rango

    leads = await coll.find(query).to_list(length=1000)
    resumen, modo = await generar_resumen(leads)
    return {"resumen": resumen, "total_analizados": len(leads), "modo": modo}
