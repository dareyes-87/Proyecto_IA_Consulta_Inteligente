"""
Router para obtener info del esquema de la BD.
"""
from fastapi import APIRouter
from app.database import obtener_esquema_bd, ejecutar_query_segura

router = APIRouter(prefix="/esquema", tags=["Esquema"])


@router.get("/", summary="Obtener esquema de la BD")
async def get_esquema():
    return {"esquema": obtener_esquema_bd()}


@router.get("/tablas", summary="Listar tablas")
async def get_tablas():
    from sqlalchemy import text
    from app.database import engine
    with engine.connect() as conn:
        tablas = conn.execute(text("SHOW TABLES")).fetchall()
        resultado = []
        for (tabla,) in tablas:
            cols = conn.execute(text(f"DESCRIBE {tabla}")).fetchall()
            count = conn.execute(text(f"SELECT COUNT(*) FROM {tabla}")).fetchone()
            resultado.append({
                "nombre": tabla,
                "columnas": [{"nombre": c[0], "tipo": c[1], "nullable": c[2], "key": c[3]} for c in cols],
                "registros": count[0],
            })
        return resultado
