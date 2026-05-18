from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.config import settings

_client: AsyncIOMotorClient | None = None


def get_client() -> AsyncIOMotorClient:
    global _client
    if _client is None:
        _client = AsyncIOMotorClient(settings.mongodb_uri)
    return _client


def get_db() -> AsyncIOMotorDatabase:
    return get_client()[settings.mongodb_db]


def get_leads_collection():
    return get_db().leads


async def init_indexes() -> None:
    leads = get_leads_collection()
    await leads.create_index("email", unique=True)
    await leads.create_index("fuente")
    await leads.create_index("deleted_at")


async def close_client() -> None:
    global _client
    if _client is not None:
        _client.close()
        _client = None
