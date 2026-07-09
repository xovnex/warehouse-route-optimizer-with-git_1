"""
Punto de entrada de la API. Corre con:
    uvicorn app.main:app --reload
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.models import db_models  # noqa: F401 - registra los modelos en Base.metadata
from app.routers import warehouses

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="WarehouseRoute Optimizer API",
    description="Optimización de rutas de picking en almacenes mediante Dijkstra + heurística TSP",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # ajustar a dominios específicos en producción
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(warehouses.router)


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok"}
