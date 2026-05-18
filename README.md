# CRM Leads API — FastAPI + MongoDB + IA

API REST para gestionar **leads** (prospectos comerciales) con CRUD completo, *soft delete*, estadísticas y un endpoint de **resumen ejecutivo con IA** (OpenAI con fallback simulado).

---

## 1. Tecnologías y por qué

| Tecnología | Por qué |
|---|---|
| **FastAPI** | Validación automática con Pydantic, documentación interactiva (`/docs`) sin código extra, soporte nativo `async`. |
| **MongoDB + Motor** | El modelo documental encaja con leads (campos opcionales, evolución de esquema sin migraciones). Motor es el driver `async`, alineado con FastAPI. |
| **Pydantic v2** | Valida nombre mínimo, email único, *enum* de fuente y presupuesto ≥ 0 sin escribir un solo `if`. |
| **OpenAI SDK** | Genera el resumen ejecutivo. Si no hay `OPENAI_API_KEY`, el sistema cae automáticamente a una respuesta simulada profesional. |

---

## 2. Estructura del proyecto

```
Prueba/
├── app/
│   ├── main.py              # FastAPI app + lifespan + routers
│   ├── config.py            # Settings desde .env
│   ├── database.py          # Conexión Motor + índices
│   ├── models.py            # Pydantic: Lead, Stats, AISummary
│   ├── routers/
│   │   ├── leads.py         # CRUD + soft delete
│   │   ├── stats.py         # /stats
│   │   └── ai.py            # /leads/ai/summary
│   └── services/
│       └── ai_service.py    # OpenAI con fallback mock
├── scripts/
│   └── seed.py              # Inserta 10 leads de ejemplo
├── requirements.txt
├── .env.example
└── README.md
```

---

## 3. Puesta en marcha

### 3.1 Requisitos

- Python 3.11+
- Cluster MongoDB Atlas (URI a mano)

### 3.2 Instalación

```bash
# 1. Clonar y entrar al proyecto
cd Prueba

# 2. Crear y activar entorno virtual
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Copiar variables de entorno
copy .env.example .env        # Windows
cp .env.example .env          # Linux/Mac
```

Edita `.env` y pega tu URI de Atlas:

```env
MONGODB_URI=mongodb+srv://usuario:pass@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
MONGODB_DB=crm_leads
OPENAI_API_KEY=          # vacío = modo mock
OPENAI_MODEL=gpt-4o-mini
```

### 3.3 Levantar el servidor

```bash
uvicorn app.main:app --reload
```

Servidor en `http://localhost:8000` — documentación interactiva en `http://localhost:8000/docs`.

### 3.4 Cargar los 10 leads de prueba

```bash
# Añade sin borrar lo que haya
python -m scripts.seed

# O resetear la colección y reinsertar
python -m scripts.seed --reset
```

Salida esperada:
```
Insertados: 10 | Duplicados saltados: 0
```

---

## 4. Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| `POST` | `/leads` | Crear lead (409 si email duplicado) |
| `GET` | `/leads?page=1&page_size=10&fuente=instagram` | Listar con paginación y filtro |
| `GET` | `/leads/{id}` | Detalle (404 si no existe o fue eliminado) |
| `PATCH` | `/leads/{id}` | Modificar campos sueltos |
| `DELETE` | `/leads/{id}` | **Soft delete** (marca `deleted_at`) |
| `GET` | `/stats` | Total, por fuente, presupuesto promedio, última semana |
| `POST` | `/leads/ai/summary` | Resumen ejecutivo generado por IA |

---

## 5. Ejemplos de uso

### 5.1 Crear lead (éxito)

```bash
curl -X POST http://localhost:8000/leads \
  -H "Content-Type: application/json" \
  -d '{
    "nombre": "Laura Mejía",
    "email": "laura.mejia@example.com",
    "fuente": "instagram",
    "telefono": "+57 310 0000000",
    "producto_interes": "Curso de Python",
    "presupuesto": 950
  }'
```

Respuesta `201 Created`:
```json
{
  "_id": "65f3a1b2c4e5f6a7b8c9d0e1",
  "nombre": "Laura Mejía",
  "email": "laura.mejia@example.com",
  "fuente": "instagram",
  "telefono": "+57 310 0000000",
  "producto_interes": "Curso de Python",
  "presupuesto": 950.0,
  "created_at": "2026-05-18T15:32:11.000Z",
  "updated_at": "2026-05-18T15:32:11.000Z"
}
```

### 5.2 Crear lead duplicado (error)

Mismo email anterior → `409 Conflict`:
```json
{ "detail": "Ya existe un lead con email laura.mejia@example.com" }
```

### 5.3 Listar leads filtrados por fuente

```bash
curl "http://localhost:8000/leads?fuente=instagram&page=1&page_size=5"
```

Respuesta:
```json
{
  "total": 3,
  "page": 1,
  "page_size": 5,
  "items": [ ... ]
}
```

### 5.4 Obtener lead inexistente

```bash
curl http://localhost:8000/leads/000000000000000000000000
```

`404 Not Found`:
```json
{ "detail": "Lead no encontrado" }
```

### 5.5 Modificar campo (PATCH)

```bash
curl -X PATCH http://localhost:8000/leads/65f3a1b2c4e5f6a7b8c9d0e1 \
  -H "Content-Type: application/json" \
  -d '{ "presupuesto": 1500 }'
```

### 5.6 Soft delete

```bash
curl -X DELETE http://localhost:8000/leads/65f3a1b2c4e5f6a7b8c9d0e1
```

Devuelve `204 No Content`. El documento sigue en MongoDB con `deleted_at` poblado, pero ya no aparece en `GET /leads` ni `GET /leads/{id}`.

### 5.7 Estadísticas

```bash
curl http://localhost:8000/stats
```

```json
{
  "total": 10,
  "por_fuente": {
    "instagram": 3,
    "facebook": 2,
    "landing_page": 2,
    "referido": 2,
    "otro": 1
  },
  "presupuesto_promedio": 1405.56,
  "ultima_semana": 6
}
```

### 5.8 Resumen ejecutivo con IA

```bash
curl -X POST http://localhost:8000/leads/ai/summary \
  -H "Content-Type: application/json" \
  -d '{ "fuente": "instagram" }'
```

Respuesta:
```json
{
  "resumen": "RESUMEN EJECUTIVO\n\n1) Análisis general\n...",
  "total_analizados": 3,
  "modo": "openai"
}
```

> Si `OPENAI_API_KEY` está vacío, `modo` será `"mock"` y la respuesta se simula tras ~1 s con un texto profesional pre-armado.

---

## 6. Validaciones aplicadas

| Campo | Regla |
|---|---|
| `nombre` | Obligatorio, mínimo 2 caracteres |
| `email` | Obligatorio, formato válido, **único** (índice MongoDB) |
| `fuente` | Obligatorio, uno de: `instagram`, `facebook`, `landing_page`, `referido`, `otro` |
| `telefono` | Opcional |
| `producto_interes` | Opcional |
| `presupuesto` | Opcional, ≥ 0 |
| `created_at` / `updated_at` | Automáticos (UTC) |
| `deleted_at` | Se marca en DELETE; los GET lo ignoran |

---

## 7. Códigos de error

| Código | Cuándo |
|---|---|
| `400` | ID con formato inválido o PATCH sin campos |
| `404` | Lead no existe o está eliminado |
| `409` | Email duplicado |
| `422` | Validación Pydantic (nombre corto, fuente fuera de enum, etc.) |
