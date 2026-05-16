"""
Conexión a la base de datos MySQL en Railway usando SQLAlchemy.
"""
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.config import get_settings

settings = get_settings()

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=False,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def ejecutar_query_segura(query: str, parametros: dict = None) -> list[dict]:
    """
    Ejecuta una query SQL de solo lectura y devuelve los resultados
    como lista de diccionarios.
    Solo permite SELECT.
    """
    query_limpia = query.strip().upper()
    palabras_prohibidas = ["INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE", "TRUNCATE"]
    
    if not query_limpia.startswith("SELECT"):
        raise ValueError("Solo se permiten consultas SELECT")
    
    for palabra in palabras_prohibidas:
        if palabra in query_limpia:
            raise ValueError(f"Operación no permitida: {palabra}")
    
    with engine.connect() as conn:
        resultado = conn.execute(text(query), parametros or {})
        columnas = list(resultado.keys())
        filas = resultado.fetchall()
        return [dict(zip(columnas, fila)) for fila in filas]


def obtener_esquema_bd() -> str:
    """
    Obtiene el esquema de todas las tablas de la BD para pasárselo a la IA.
    """
    with engine.connect() as conn:
        tablas = conn.execute(text("SHOW TABLES")).fetchall()
        esquema = []
        for (tabla,) in tablas:
            columnas = conn.execute(text(f"DESCRIBE {tabla}")).fetchall()
            cols_str = ", ".join([f"{c[0]} ({c[1]})" for c in columnas])
            esquema.append(f"Tabla '{tabla}': {cols_str}")
        return "\n".join(esquema)
