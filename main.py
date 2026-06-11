from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import init_db
from routes import router as salas_router

# Crear aplicación FastAPI
app = FastAPI(
    title="API de Gestión de Salas de Reuniones",
    description="CRUD REST para administrar salas de reuniones en la organización",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir routers
app.include_router(salas_router)


@app.on_event("startup")
async def startup_event():
    """Inicializa la base de datos al iniciar la aplicación."""
    init_db()
    print("Base de datos inicializada")


@app.get("/", tags=["health"])
async def root():
    """Endpoint raíz para verificar que la API está funcionando."""
    return {
        "message": "API de Gestión de Salas de Reuniones",
        "version": "1.0.0",
        "status": "operational"
    }


@app.get("/health", tags=["health"])
async def health_check():
    """Endpoint de health check."""
    return {
        "status": "healthy",
        "service": "salas-api"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )