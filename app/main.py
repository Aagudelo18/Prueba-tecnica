from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import close_client, init_indexes
from app.routers import ai, leads, stats


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_indexes()
    yield
    await close_client()


app = FastAPI(
    title="CRM Leads API",
    description="API REST de gestión de leads con FastAPI, MongoDB y resumen ejecutivo con IA.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(leads.router)
app.include_router(stats.router)
app.include_router(ai.router)


@app.get("/", tags=["health"])
async def root() -> dict:
    return {"status": "ok", "service": "crm-leads-api"}
