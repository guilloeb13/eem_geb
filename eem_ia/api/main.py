"""
Aplicación principal FastAPI para EEM-IA.
Punto de entrada de la API REST.
"""
from datetime import datetime
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from db.database import get_db, init_db
from ai.llm_client import LLMClient
from api.routes_eem import router as eem_router
from api.schemas import HealthResponse

# Inicializar aplicación FastAPI
app = FastAPI(
    title="EEM-IA - Sistema de Estudios de Estado Mayor con IA",
    description="API REST para automatizar la elaboración de Estudios de Estado Mayor según doctrina militar",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especificar orígenes permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir routers
app.include_router(eem_router)

# Cliente IA para health check
llm_client = LLMClient()


@app.on_event("startup")
async def startup_event():
    """
    Inicialización al arrancar la aplicación.
    """
    print("=" * 80)
    print("  EEM-IA - Sistema de Estudios de Estado Mayor con IA")
    print("=" * 80)

    # Inicializar base de datos
    init_db()

    # Verificar conexión con Ollama
    ollama_ok = llm_client.check_connection()

    if ollama_ok:
        modelos = llm_client.list_models()
        print(f"✓ Ollama conectado. Modelos disponibles: {', '.join(modelos)}")
    else:
        print("⚠ Ollama no está disponible. El asistente IA no funcionará.")
        print(f"  Asegúrate de que Ollama esté ejecutándose en {llm_client.base_url}")

    print("=" * 80)
    print(f"✓ API lista en http://0.0.0.0:8000")
    print(f"✓ Documentación en http://0.0.0.0:8000/docs")
    print("=" * 80)


@app.get("/health", response_model=HealthResponse)
async def health_check(db: Session = Depends(get_db)):
    """
    Endpoint de health check.
    Verifica el estado de la API, base de datos y Ollama.
    """
    # Verificar base de datos
    try:
        db.execute("SELECT 1")
        db_ok = True
    except:
        db_ok = False

    # Verificar Ollama
    ollama_ok = llm_client.check_connection()

    return HealthResponse(
        status="healthy" if db_ok else "degraded",
        timestamp=datetime.now(),
        ollama_available=ollama_ok,
        database_connected=db_ok
    )


@app.get("/")
async def root():
    """
    Endpoint raíz - información de la API.
    """
    return {
        "nombre": "EEM-IA",
        "descripcion": "Sistema de Estudios de Estado Mayor con IA",
        "version": "1.0.0",
        "documentacion": "/docs",
        "health": "/health"
    }


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """
    Manejador global de excepciones.
    """
    return JSONResponse(
        status_code=500,
        content={
            "error": "Error interno del servidor",
            "detalle": str(exc),
            "tipo": type(exc).__name__
        }
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
