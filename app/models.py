from datetime import datetime
from enum import Enum
from typing import Annotated, Any

from bson import ObjectId
from pydantic import BaseModel, ConfigDict, EmailStr, Field, GetJsonSchemaHandler
from pydantic.json_schema import JsonSchemaValue
from pydantic_core import core_schema


class FuenteEnum(str, Enum):
    instagram = "instagram"
    facebook = "facebook"
    landing_page = "landing_page"
    referido = "referido"
    otro = "otro"


class PyObjectId(str):
    @classmethod
    def __get_pydantic_core_schema__(cls, _source_type: Any, _handler: Any) -> core_schema.CoreSchema:
        return core_schema.no_info_plain_validator_function(cls.validate)

    @classmethod
    def validate(cls, v: Any) -> str:
        if isinstance(v, ObjectId):
            return str(v)
        if isinstance(v, str) and ObjectId.is_valid(v):
            return v
        raise ValueError("ObjectId inválido")

    @classmethod
    def __get_pydantic_json_schema__(cls, _schema: Any, handler: GetJsonSchemaHandler) -> JsonSchemaValue:
        return handler(core_schema.str_schema())


class LeadBase(BaseModel):
    nombre: Annotated[str, Field(min_length=2, max_length=100, examples=["Ana Pérez"])]
    email: EmailStr
    fuente: FuenteEnum
    telefono: str | None = Field(default=None, max_length=30)
    producto_interes: str | None = Field(default=None, max_length=120)
    presupuesto: float | None = Field(default=None, ge=0)


class LeadCreate(LeadBase):
    pass


class LeadUpdate(BaseModel):
    nombre: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
    fuente: FuenteEnum | None = None
    telefono: str | None = Field(default=None, max_length=30)
    producto_interes: str | None = Field(default=None, max_length=120)
    presupuesto: float | None = Field(default=None, ge=0)


class LeadOut(LeadBase):
    id: PyObjectId = Field(alias="_id")
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(populate_by_name=True, arbitrary_types_allowed=True)


class PaginatedLeads(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[LeadOut]


class StatsOut(BaseModel):
    total: int
    por_fuente: dict[str, int]
    presupuesto_promedio: float
    ultima_semana: int


class AISummaryRequest(BaseModel):
    fuente: FuenteEnum | None = None
    desde: datetime | None = None
    hasta: datetime | None = None


class AISummaryResponse(BaseModel):
    resumen: str
    total_analizados: int
    modo: str  # "openai" o "mock"
