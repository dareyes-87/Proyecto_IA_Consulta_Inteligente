"""
Servicio de IA: el cerebro del sistema.

Dos responsabilidades:
1. Generar SQL válido a partir de lenguaje natural
2. Generar respuestas amigables a partir de datos crudos

Soporta OpenAI, Gemini y Ollama.
"""
import json
import httpx
from datetime import datetime
from app.config import get_settings
from app.database import obtener_esquema_bd

settings = get_settings()

# Cache del esquema para no consultarlo en cada request
_esquema_cache = None


def _get_esquema():
    global _esquema_cache
    if _esquema_cache is None:
        _esquema_cache = obtener_esquema_bd()
    return _esquema_cache


PROMPT_GENERAR_SQL = """Eres un experto en MySQL. Tu trabajo es convertir preguntas en español a consultas SQL válidas.

ESQUEMA DE LA BASE DE DATOS:
{esquema}

REGLAS ESTRICTAS:
- Solo genera consultas SELECT. NUNCA INSERT, UPDATE, DELETE, DROP.
- Responde ÚNICAMENTE con un JSON válido, sin markdown, sin explicaciones.
- Formato de respuesta:
{{
    "sql": "SELECT ...",
    "explicacion": "breve descripción de qué hace la consulta"
}}
- Usa sintaxis MySQL (CURDATE(), DATE_SUB(), etc.)
- Si la pregunta no se puede responder con los datos disponibles, responde:
{{
    "sql": "",
    "explicacion": "No se puede responder con las tablas disponibles"
}}
- Para fechas relativas: "ayer" = CURDATE() - INTERVAL 1 DAY, "este mes" = MONTH(CURDATE()), etc.
- Siempre usa alias descriptivos en español para las columnas.
- LIMITA resultados a 50 filas máximo si no se especifica.

Fecha actual: {fecha_actual}

Pregunta del usuario: {pregunta}"""


PROMPT_RESPUESTA = """Eres un asistente amigable de un negocio/tienda.
Genera una respuesta clara y natural en español a partir de estos datos.

Pregunta original del usuario: {pregunta}
Consulta SQL ejecutada: {sql}
Datos obtenidos: {datos}

Reglas:
- Responde de forma conversacional, como un empleado amable.
- Incluye los números y datos relevantes.
- Si no hay datos, indica amablemente que no se encontró información.
- No menciones SQL, bases de datos ni tecnicismos.
- Sé conciso pero informativo.
- Usa formato de moneda con Q (quetzales) cuando aplique.
- Si hay datos tabulares, preséntalos de forma organizada.

IMPORTANTE: Además de tu respuesta en texto, analiza si los datos se prestan para una gráfica.
Responde ÚNICAMENTE con un JSON válido (sin markdown):
{{
    "respuesta": "tu respuesta amigable aquí",
    "grafica": {{
        "tipo": "bar|line|pie|none",
        "titulo": "título de la gráfica",
        "labels": ["etiqueta1", "etiqueta2"],
        "datasets": [
            {{
                "label": "nombre del dataset",
                "data": [valor1, valor2]
            }}
        ]
    }}
}}

Si los datos NO se prestan para gráfica, usa "tipo": "none".
Usa "bar" para comparaciones, "line" para tendencias en el tiempo, "pie" para proporciones."""


async def generar_sql(pregunta: str) -> dict:
    """
    Genera SQL a partir de lenguaje natural.
    Retorna: {"sql": str, "explicacion": str}
    """
    esquema = _get_esquema()
    prompt = PROMPT_GENERAR_SQL.format(
        esquema=esquema,
        fecha_actual=datetime.now().strftime("%Y-%m-%d"),
        pregunta=pregunta,
    )
    
    respuesta_texto = await _llamar_ia(prompt)
    
    try:
        respuesta_limpia = respuesta_texto.strip()
        if respuesta_limpia.startswith("```"):
            respuesta_limpia = respuesta_limpia.split("\n", 1)[1]
            respuesta_limpia = respuesta_limpia.rsplit("```", 1)[0]
        
        resultado = json.loads(respuesta_limpia)
        return resultado
    except (json.JSONDecodeError, KeyError):
        return {"sql": "", "explicacion": "Error al procesar la pregunta"}


async def generar_respuesta(pregunta: str, sql: str, datos: list[dict]) -> dict:
    """
    Genera respuesta amigable + sugerencia de gráfica.
    """
    prompt = PROMPT_RESPUESTA.format(
        pregunta=pregunta,
        sql=sql,
        datos=json.dumps(datos[:50], ensure_ascii=False, default=str),
    )
    
    respuesta_texto = await _llamar_ia(prompt)
    
    try:
        respuesta_limpia = respuesta_texto.strip()
        if respuesta_limpia.startswith("```"):
            respuesta_limpia = respuesta_limpia.split("\n", 1)[1]
            respuesta_limpia = respuesta_limpia.rsplit("```", 1)[0]
        
        resultado = json.loads(respuesta_limpia)
        return resultado
    except (json.JSONDecodeError, KeyError):
        return {
            "respuesta": respuesta_texto,
            "grafica": {"tipo": "none"}
        }


# ── Funciones internas por proveedor ──

async def _llamar_ia(prompt: str) -> str:
    provider = settings.IA_PROVIDER.lower()
    
    if provider == "openai":
        return await _llamar_openai(prompt)
    elif provider == "gemini":
        return await _llamar_gemini(prompt)
    elif provider == "ollama":
        return await _llamar_ollama(prompt)
    else:
        raise ValueError(f"Proveedor de IA no soportado: {provider}")


async def _llamar_openai(prompt: str) -> str:
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {settings.OPENAI_API_KEY}"},
            json={
                "model": "gpt-3.5-turbo",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.1,
                "max_tokens": 1000,
            },
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]


async def _llamar_gemini(prompt: str) -> str:
    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={settings.GEMINI_API_KEY}",
            json={
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.1, "maxOutputTokens": 1000},
            },
        )
        response.raise_for_status()
        data = response.json()
        # gemini-2.5-flash puede devolver varias partes (thinking + text)
        # Buscamos la última parte que tenga "text" (no "thought")
        parts = data["candidates"][0]["content"]["parts"]
        for part in reversed(parts):
            if "text" in part and "thought" not in part:
                return part["text"]
        # Fallback: última parte con text
        return parts[-1]["text"]


async def _llamar_ollama(prompt: str) -> str:
    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.post(
            f"{settings.OLLAMA_BASE_URL}/api/generate",
            json={
                "model": settings.OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.1},
            },
        )
        response.raise_for_status()
        return response.json()["response"]
