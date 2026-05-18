"""Inserta 10 leads de ejemplo en MongoDB.

Uso:
    python -m scripts.seed              # añade sin borrar
    python -m scripts.seed --reset      # borra la colección antes de insertar
"""
import asyncio
import sys
from datetime import datetime, timedelta, timezone

from pymongo.errors import DuplicateKeyError

from app.database import close_client, get_leads_collection, init_indexes

AHORA = datetime.now(timezone.utc)

LEADS_DEMO = [
    {
        "nombre": "Ana Pérez",
        "email": "ana.perez@example.com",
        "fuente": "instagram",
        "telefono": "+57 300 1112233",
        "producto_interes": "Curso de marketing digital",
        "presupuesto": 1200.0,
        "created_at": AHORA - timedelta(days=1),
    },
    {
        "nombre": "Bruno Gómez",
        "email": "bruno.gomez@example.com",
        "fuente": "facebook",
        "telefono": "+57 301 4445566",
        "producto_interes": "Asesoría SEO",
        "presupuesto": 800.0,
        "created_at": AHORA - timedelta(days=2),
    },
    {
        "nombre": "Carla Ruiz",
        "email": "carla.ruiz@example.com",
        "fuente": "landing_page",
        "telefono": None,
        "producto_interes": "Plantillas web",
        "presupuesto": 450.0,
        "created_at": AHORA - timedelta(days=3),
    },
    {
        "nombre": "Diego Castro",
        "email": "diego.castro@example.com",
        "fuente": "referido",
        "telefono": "+57 302 7778899",
        "producto_interes": "Consultoría de negocios",
        "presupuesto": 2500.0,
        "created_at": AHORA - timedelta(days=5),
    },
    {
        "nombre": "Elena Vargas",
        "email": "elena.vargas@example.com",
        "fuente": "instagram",
        "telefono": "+57 303 1234567",
        "producto_interes": "Pauta en redes",
        "presupuesto": 1800.0,
        "created_at": AHORA - timedelta(days=6),
    },
    {
        "nombre": "Felipe Soto",
        "email": "felipe.soto@example.com",
        "fuente": "otro",
        "telefono": None,
        "producto_interes": None,
        "presupuesto": None,
        "created_at": AHORA - timedelta(days=10),
    },
    {
        "nombre": "Gabriela Méndez",
        "email": "gabriela.mendez@example.com",
        "fuente": "facebook",
        "telefono": "+57 304 5556677",
        "producto_interes": "E-commerce Shopify",
        "presupuesto": 3000.0,
        "created_at": AHORA - timedelta(days=15),
    },
    {
        "nombre": "Hugo Ríos",
        "email": "hugo.rios@example.com",
        "fuente": "landing_page",
        "telefono": "+57 305 9990001",
        "producto_interes": "Curso de Excel",
        "presupuesto": 200.0,
        "created_at": AHORA - timedelta(days=20),
    },
    {
        "nombre": "Isabela Torres",
        "email": "isabela.torres@example.com",
        "fuente": "instagram",
        "telefono": "+57 306 2223344",
        "producto_interes": "Branding personal",
        "presupuesto": 1500.0,
        "created_at": AHORA - timedelta(hours=12),
    },
    {
        "nombre": "Javier Núñez",
        "email": "javier.nunez@example.com",
        "fuente": "referido",
        "telefono": "+57 307 8889900",
        "producto_interes": "Automatización con n8n",
        "presupuesto": 2200.0,
        "created_at": AHORA - timedelta(hours=4),
    },
]


async def main() -> None:
    reset = "--reset" in sys.argv
    coll = get_leads_collection()
    await init_indexes()

    if reset:
        eliminados = await coll.delete_many({})
        print(f"Colección reseteada: {eliminados.deleted_count} documentos eliminados.")

    insertados = 0
    duplicados = 0
    for lead in LEADS_DEMO:
        doc = {**lead, "updated_at": lead["created_at"], "deleted_at": None}
        try:
            await coll.insert_one(doc)
            insertados += 1
        except DuplicateKeyError:
            duplicados += 1

    print(f"Insertados: {insertados} | Duplicados saltados: {duplicados}")
    await close_client()


if __name__ == "__main__":
    asyncio.run(main())
