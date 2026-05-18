from datetime import datetime, timedelta, timezone

from fastapi import APIRouter

from app.database import get_leads_collection
from app.models import StatsOut

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("", response_model=StatsOut)
async def obtener_stats() -> dict:
    coll = get_leads_collection()
    base = {"deleted_at": None}

    total = await coll.count_documents(base)

    por_fuente_cursor = coll.aggregate(
        [
            {"$match": base},
            {"$group": {"_id": "$fuente", "count": {"$sum": 1}}},
        ]
    )
    por_fuente = {doc["_id"]: doc["count"] async for doc in por_fuente_cursor}

    promedio_cursor = coll.aggregate(
        [
            {"$match": {**base, "presupuesto": {"$ne": None}}},
            {"$group": {"_id": None, "promedio": {"$avg": "$presupuesto"}}},
        ]
    )
    promedio_doc = await promedio_cursor.to_list(length=1)
    presupuesto_promedio = round(promedio_doc[0]["promedio"], 2) if promedio_doc else 0.0

    hace_una_semana = datetime.now(timezone.utc) - timedelta(days=7)
    ultima_semana = await coll.count_documents({**base, "created_at": {"$gte": hace_una_semana}})

    return {
        "total": total,
        "por_fuente": por_fuente,
        "presupuesto_promedio": presupuesto_promedio,
        "ultima_semana": ultima_semana,
    }
