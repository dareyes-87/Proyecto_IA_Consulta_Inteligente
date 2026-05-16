"""
Esquemas Pydantic para validación de datos.
"""
from pydantic import BaseModel, Field
from typing import Any


class ConsultaRequest(BaseModel):
    pregunta: str = Field(
        ...,
        min_length=3,
        max_length=500,
        examples=["¿Cuál fue el producto más vendido este mes?"]
    )


class ConsultaResponse(BaseModel):
    pregunta_original: str
    respuesta: str
    sql_generado: str | None = None
    datos_crudos: list[dict] | None = None
    grafica: dict | None = None
    tiempo_respuesta_ms: float


class ErrorResponse(BaseModel):
    error: str
    detalle: str | None = None
