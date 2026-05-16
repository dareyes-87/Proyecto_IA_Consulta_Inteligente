"""
Punto de entrada de la aplicación FastAPI.
Consulta Inteligente de Base de Datos con IA.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.routers import consulta, esquema
import os

app = FastAPI(
    title="Consulta Inteligente de Base de Datos",
    description="API que permite consultar una base de datos MySQL usando lenguaje natural con ayuda de IA.",
    version="2.0.0",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar routers
app.include_router(consulta.router)
app.include_router(esquema.router)

# Servir frontend estático
frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "frontend")
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")
    
    @app.get("/app", tags=["Frontend"])
    async def serve_frontend():
        return FileResponse(os.path.join(frontend_path, "index.html"))


@app.get("/", tags=["Health"])
async def root():
    return {
        "proyecto": "Consulta Inteligente de BD con IA",
        "estado": "activo",
        "version": "2.0.0",
        "docs": "/docs",
        "frontend": "/app",
    }


@app.get("/health", tags=["Health"])
async def health_check():
    from app.database import engine
    from sqlalchemy import text
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except Exception as e:
        return {"status": "error", "database": str(e)}
