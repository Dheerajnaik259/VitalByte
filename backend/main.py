from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import get_settings
from app.core.database import init_db
from app.routers import health, hospitals, blood_banks, inventory, requests, alerts, donors

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: verify DB connection + seed demo data."""
    print("Starting Blood Bridge API...")
    await init_db()
    # Seed data
    from app.seed.seed_data import seed_if_empty
    await seed_if_empty()
    print("Blood Bridge API ready!")
    yield
    print("Shutting down Blood Bridge API...")


app = FastAPI(
    title="Blood Bridge API",
    description="Real-time blood management system connecting hospitals, blood banks, and donors",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include all routers
app.include_router(health.router)
app.include_router(hospitals.router)
app.include_router(blood_banks.router)
app.include_router(inventory.router)
app.include_router(requests.router)
app.include_router(alerts.router)
app.include_router(donors.router)


@app.get("/")
async def root():
    return {
        "message": "Blood Bridge API",
        "docs": "/docs",
        "health": "/api/health",
    }
