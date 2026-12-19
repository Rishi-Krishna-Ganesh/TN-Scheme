"""
FastAPI Application Entrypoint for:
AI-Based Tamil Nadu Rural Government Scheme Recommender System
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import admin, auth, chatbot, profile, recommendations, schemes
from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
from app.services.ai.ml_recommender import recommender_singleton
from app.services.scheduler.monitor import monitor_scheduler
from app.services.seed_service import seed_database
from app.services.verification.verifier import scheme_to_dict
from app.models.models import Scheme


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
        active_schemes = [
            scheme_to_dict(s)
            for s in db.query(Scheme).filter(Scheme.is_published.is_(True)).all()
        ]
        recommender_singleton.ensure_trained(active_schemes)
    finally:
        db.close()

    monitor_scheduler.start()
    yield
    monitor_scheduler.shutdown()


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description=(
        "Independent informational AI prototype helping rural and urban citizens across all "
        "38 Tamil Nadu districts discover verified State & Central Government welfare schemes."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix=settings.API_V1_STR)
app.include_router(profile.router, prefix=settings.API_V1_STR)
app.include_router(schemes.router, prefix=settings.API_V1_STR)
app.include_router(recommendations.router, prefix=settings.API_V1_STR)
app.include_router(chatbot.router, prefix=settings.API_V1_STR)
app.include_router(admin.router, prefix=settings.API_V1_STR)


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "application": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "disclaimer": (
            "Independent informational engineering prototype — NOT an official Tamil Nadu or "
            "Government of India portal. Final eligibility and benefit approval rest with the "
            "respective government department."
        ),
    }
