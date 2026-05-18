from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, HTTPException, Query, status
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from app.database import get_leads_collection
from app.models import FuenteEnum, LeadCreate, LeadOut, LeadUpdate, PaginatedLeads

router = APIRouter(prefix="/leads", tags=["leads"])


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _parse_oid(lead_id: str) -> ObjectId:
    try:
        return ObjectId(lead_id)
    except (InvalidId, TypeError):
        raise HTTPException(status_code=400, detail="ID inválido")


@router.post("", response_model=LeadOut, status_code=status.HTTP_201_CREATED)
async def crear_lead(payload: LeadCreate) -> dict:
    coll = get_leads_collection()
    now = _now()
    doc = payload.model_dump()
    doc.update({"created_at": now, "updated_at": now, "deleted_at": None})
    try:
        result = await coll.insert_one(doc)
    except DuplicateKeyError:
        raise HTTPException(status_code=409, detail=f"Ya existe un lead con email {payload.email}")
    doc["_id"] = result.inserted_id
    return doc


@router.get("", response_model=PaginatedLeads)
async def listar_leads(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    fuente: FuenteEnum | None = None,
    email: str | None = None,
) -> dict:
    coll = get_leads_collection()
    query: dict = {"deleted_at": None}
    if fuente is not None:
        query["fuente"] = fuente.value
    if email:
        query["email"] = email.lower()

    total = await coll.count_documents(query)
    skip = (page - 1) * page_size
    cursor = coll.find(query).sort("created_at", -1).skip(skip).limit(page_size)
    items = await cursor.to_list(length=page_size)
    return {"total": total, "page": page, "page_size": page_size, "items": items}


@router.get("/{lead_id}", response_model=LeadOut)
async def obtener_lead(lead_id: str) -> dict:
    coll = get_leads_collection()
    doc = await coll.find_one({"_id": _parse_oid(lead_id), "deleted_at": None})
    if not doc:
        raise HTTPException(status_code=404, detail="Lead no encontrado")
    return doc


@router.patch("/{lead_id}", response_model=LeadOut)
async def actualizar_lead(lead_id: str, payload: LeadUpdate) -> dict:
    coll = get_leads_collection()
    cambios = {k: v for k, v in payload.model_dump(exclude_unset=True).items() if v is not None}
    if not cambios:
        raise HTTPException(status_code=400, detail="No se enviaron campos para actualizar")
    cambios["updated_at"] = _now()
    try:
        doc = await coll.find_one_and_update(
            {"_id": _parse_oid(lead_id), "deleted_at": None},
            {"$set": cambios},
            return_document=ReturnDocument.AFTER,
        )
    except DuplicateKeyError:
        raise HTTPException(status_code=409, detail="Ese email ya está registrado en otro lead")
    if not doc:
        raise HTTPException(status_code=404, detail="Lead no encontrado")
    return doc


@router.delete("/{lead_id}", status_code=status.HTTP_204_NO_CONTENT)
async def eliminar_lead(lead_id: str) -> None:
    coll = get_leads_collection()
    now = _now()
    result = await coll.update_one(
        {"_id": _parse_oid(lead_id), "deleted_at": None},
        {"$set": {"deleted_at": now, "updated_at": now}},
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Lead no encontrado")
