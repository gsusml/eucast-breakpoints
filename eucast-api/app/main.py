import time
import psycopg
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import interpretacion
from contextlib import asynccontextmanager
from app.services.db import get_connection, create_table

# Conexión a la imagen postgres
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Reintentar conexión hasta que postgres esté disponible
    max_retries = 10
    for attempt in range(max_retries):
        try:
            conn = get_connection()
            conn.close()
            print("✅ Conexión a BD establecida")
            break
        except psycopg.OperationalError as e:
            if attempt < max_retries - 1:
                print(f"⏳ BD no disponible, reintentando ({attempt+1}/{max_retries})...")
                time.sleep(3)
            else:
                raise RuntimeError(f"No se pudo conectar a la BD tras {max_retries} intentos: {e}")
            
    # Crea la tabla eucast
    create_table()
    conn.close()
    yield

app = FastAPI(
    title="EUCAST Breakpoint API",
    description=(
        "API REST para interpretación de sensibilidad antibiótica según tablas EUCAST. "
        "El microorganismo se mapea automáticamente al grupo EUCAST correspondiente mediante IA (Groq). "
        "El usuario debe proveer su propia Groq API Key."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — permite peticiones desde el frontend Next.js
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # podría añadirse un dominio de producción 
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)

app.include_router(interpretacion.router)


@app.get("/", tags=["Root"])
def read_root():
    return {"status": "ok", "message": "¡Todo funcionando correctamente!"}

