# 🧠 Consulta IA — Base de Datos Inteligente

Sistema que permite consultar una base de datos MySQL usando **lenguaje natural** con ayuda de IA.
El usuario escribe una pregunta como en un chat, la IA la convierte en SQL, ejecuta el query, y muestra los resultados con tablas y gráficas.

## Arquitectura

```
┌──────────────┐    ┌──────────────────┐    ┌─────────────┐    ┌──────────┐
│   Frontend   │───▶│  API (FastAPI)   │───▶│  IA (Gemini) │    │  MySQL   │
│   (Chat UI)  │◀───│  Puerto 8000     │◀───│  genera SQL  │    │ Railway  │
└──────────────┘    └──────┬───────────┘    └─────────────┘    └────▲─────┘
                           │         ejecuta SQL seguro             │
                           └────────────────────────────────────────┘
```

- **Frontend**: Chat HTML/CSS/JS con Chart.js para gráficas
- **Backend/API**: FastAPI (Python) — conecta todo
- **IA**: Gemini (gratis) — convierte lenguaje natural a SQL
- **BD**: MySQL en Railway — ya desplegada y con datos

## Instalación rápida

### 1. Backend (API)

```bash
cd backend

# Crear entorno virtual
python -m venv venv
source venv/bin/activate        # Linux/Mac
# venv\Scripts\activate         # Windows

# Instalar dependencias
pip install -r requirements.txt

# Iniciar servidor
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend

Solo abrí `frontend/index.html` en el navegador, o usá el endpoint `/app` del backend.

## Probar

1. Abrí http://localhost:8000/docs para ver la documentación de la API
2. Abrí `frontend/index.html` en el navegador
3. Escribí preguntas como:
   - "¿Cuáles son los productos más vendidos?"
   - "¿Cuántas ventas hubo esta semana?"
   - "Mostrar todos los clientes"
   - "¿Qué categorías tienen más productos?"

## Configuración (.env)

El archivo `backend/.env` ya viene configurado con:
- **BD**: MySQL en Railway (consulta_ia_db)
- **IA**: Gemini (API key incluida)

Para cambiar de proveedor de IA, editá `IA_PROVIDER` en `.env`:
- `gemini` — Gratis (tier gratuito)
- `openai` — Requiere API key de pago
- `ollama` — Gratis, local, requiere Ollama instalado

## Estructura

```
consulta-ia/
├── backend/
│   ├── .env                    ← Configuración (BD + IA)
│   ├── requirements.txt        ← Dependencias Python
│   └── app/
│       ├── main.py             ← Entry point FastAPI
│       ├── config.py           ← Variables de entorno
│       ├── database.py         ← Conexión MySQL + queries seguras
│       ├── schemas.py          ← Validación Pydantic
│       ├── routers/
│       │   ├── consulta.py     ← POST /consulta (endpoint principal)
│       │   └── esquema.py      ← GET /esquema/tablas
│       └── services/
│           └── ia_service.py   ← Lógica IA (Gemini/OpenAI/Ollama)
├── frontend/
│   └── index.html              ← Chat UI con gráficas
└── README.md
```

## Base de datos

MySQL en Railway con 7 tablas:
- `clientes`, `categorias`, `productos`
- `ventas`, `detalle_ventas`
- `metodos_pago`, `pagos`

**Credenciales Railway:**
- Host: `viaduct.proxy.rlwy.net`
- Port: `12687`
- User: `root`
- Database: `consulta_ia_db`
