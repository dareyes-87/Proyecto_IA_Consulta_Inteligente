"""
Router de consultas inteligentes.
Endpoint principal: POST /consulta
"""
import time
from fastapi import APIRouter, HTTPException
from app.schemas import ConsultaRequest, ConsultaResponse
from app.services import ia_service
from app.database import ejecutar_query_segura

router = APIRouter(tags=["Consulta Inteligente"])


@router.post(
    "/consulta",
    response_model=ConsultaResponse,
    summary="Consulta en lenguaje natural",
    description="Recibe una pregunta en español y devuelve una respuesta amigable con datos y gráficas.",
)
async def consultar(request: ConsultaRequest):
    inicio = time.time()
    
    try:
        # Paso 1: La IA genera el SQL a partir de la pregunta
        resultado_sql = await ia_service.generar_sql(request.pregunta)
        sql = resultado_sql.get("sql", "")
        explicacion = resultado_sql.get("explicacion", "")
        
        # Paso 2: Si no se pudo generar SQL
        if not sql:
            return ConsultaResponse(
                pregunta_original=request.pregunta,
                respuesta=f"No pude generar una consulta para tu pregunta. {explicacion}",
                sql_generado=None,
                datos_crudos=None,
                grafica=None,
                tiempo_respuesta_ms=_calcular_ms(inicio),
            )
        
        # Paso 3: Ejecutar la consulta SQL de forma segura
        datos = ejecutar_query_segura(sql)
        
        # Paso 4: La IA genera respuesta amigable + sugerencia de gráfica
        respuesta_ia = await ia_service.generar_respuesta(request.pregunta, sql, datos)
        
        return ConsultaResponse(
            pregunta_original=request.pregunta,
            respuesta=respuesta_ia.get("respuesta", ""),
            sql_generado=sql,
            datos_crudos=datos,
            grafica=respuesta_ia.get("grafica"),
            tiempo_respuesta_ms=_calcular_ms(inicio),
        )
    
    except ValueError as e:
        return ConsultaResponse(
            pregunta_original=request.pregunta,
            respuesta=f"Por seguridad, solo puedo realizar consultas de lectura. {str(e)}",
            sql_generado=None,
            datos_crudos=None,
            grafica=None,
            tiempo_respuesta_ms=_calcular_ms(inicio),
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error procesando la consulta: {str(e)}",
        )


def _calcular_ms(inicio: float) -> float:
    return round((time.time() - inicio) * 1000, 2)
