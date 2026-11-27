from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.config import settings
from backend.app.api.routes import router as api_router
from backend.app.scheduler.followups import followup_manager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Start background scheduler for overdue notifications
    followup_manager.start()
    yield
    # Shutdown: Stop scheduler
    followup_manager.stop()

app = FastAPI(
    title="Kairo Autonomous Email Assistant API",
    description="Local agent backend with LangGraph, ChromaDB, and SSE event streaming.",
    version="1.0.0",
    lifespan=lifespan
)

# CORS Configuration: Locked to Chrome Extensions & local dev UI
allowed_origins = [o.strip() for o in settings.ALLOWED_ORIGINS.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins if allowed_origins else ["*"],
    allow_origin_regex=r"^chrome-extension://.*$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host=settings.HOST, port=settings.PORT, reload=True)
