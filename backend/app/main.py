from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from backend.app.config import settings
from backend.app.api.routes import router as api_router
from backend.app.scheduler.followups import followup_manager

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
INDEX_HTML = PROJECT_ROOT / "index.html"
EXTENSION_ZIP = PROJECT_ROOT / "kairo-extension.zip"
DEMO_HTML = PROJECT_ROOT / "extension" / "public" / "demo.html"

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize SQLite tables & fixtures automatically if needed
    from backend.app.memory.db import get_db_path, init_db
    init_db()
    db_file = Path(get_db_path())
    if not db_file.exists():
        try:
            from backend.scripts.ingest_fixtures import run_ingestion
            run_ingestion()
        except Exception as e:
            print(f"[Startup] Ingestion notice: {e}")

    # Start background scheduler for overdue notifications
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

# --- Web Landing & Extension Download Routes ---

@app.get("/", response_class=HTMLResponse)
@app.get("/download", response_class=HTMLResponse)
async def serve_download_page():
    """Serves the user-facing web page with one-click extension download and Chrome setup guide."""
    if INDEX_HTML.exists():
        return HTMLResponse(content=INDEX_HTML.read_text(encoding="utf-8"))
    return HTMLResponse(
        content="""
        <!DOCTYPE html>
        <html>
        <head><title>Download Kairo Extension</title></head>
        <body style="font-family:sans-serif;text-align:center;padding:50px;">
            <h1>Kairo Chrome Extension</h1>
            <p><a href="/kairo-extension.zip" style="display:inline-block;padding:12px 24px;background:#14b8a6;color:#fff;border-radius:6px;text-decoration:none;font-weight:bold;">Download Extension (.zip)</a></p>
        </body>
        </html>
        """
    )

@app.get("/kairo-extension.zip")
@app.get("/download/kairo-extension.zip")
@app.get("/api/download-extension")
async def download_extension_zip():
    """Returns the packaged Chrome extension zip file for developer-mode installation."""
    if not EXTENSION_ZIP.exists():
        # Auto-package if not present
        from backend.scripts.package_extension import package_extension
        package_extension()

    if not EXTENSION_ZIP.exists():
        raise HTTPException(status_code=404, detail="Extension zip not found.")

    return FileResponse(
        path=str(EXTENSION_ZIP),
        filename="kairo-extension.zip",
        media_type="application/zip",
        headers={
            "Content-Disposition": "attachment; filename=kairo-extension.zip",
            "Cache-Control": "no-cache"
        }
    )

@app.get("/demo", response_class=HTMLResponse)
async def serve_demo_page():
    """Serves the offline Gmail replica demo page for testing the extension."""
    if DEMO_HTML.exists():
        return HTMLResponse(content=DEMO_HTML.read_text(encoding="utf-8"))
    raise HTTPException(status_code=404, detail="Demo page not found.")

@app.get("/privacy", response_class=HTMLResponse)
async def serve_privacy_page():
    """Public Privacy Policy required for Google OAuth verification."""
    return HTMLResponse(content="""<!DOCTYPE html>
<html>
<head><title>Kairo - Privacy Policy</title><meta name="viewport" content="width=device-width, initial-scale=1.0"><style>body{font-family:system-ui,-apple-system,sans-serif;background:#080a0d;color:#d8dde6;max-width:800px;margin:40px auto;padding:0 20px;line-height:1.6;}h1,h2{color:#fff;}a{color:#c59b27;}</style></head>
<body>
<h1>Kairo Privacy Policy</h1>
<p><strong>Effective Date:</strong> November 28, 2026</p>
<h2>1. Data Collection & Usage</h2>
<p>Kairo operates as an autonomous executive email assistant. When you connect your Google Account, Kairo accesses Gmail messages and Google Calendar data exclusively to execute email categorization, draft responses, and resolve calendar conflicts on your behalf.</p>
<h2>2. Data Storage & Telemetry</h2>
<p>Zero telemetry is sold or transmitted to third parties. Tokens and embeddings are stored securely and utilized solely to provide email assistance services.</p>
<h2>3. Human-in-the-Loop Safeguards</h2>
<p>No outbound email transmission is executed without explicit user confirmation.</p>
<h2>4. Contact</h2>
<p>For questions or data deletion requests, contact: <a href="mailto:onlinesrijanhalder@gmail.com">onlinesrijanhalder@gmail.com</a>.</p>
</body>
</html>""")

@app.get("/terms", response_class=HTMLResponse)
async def serve_terms_page():
    """Public Terms of Service required for Google OAuth verification."""
    return HTMLResponse(content="""<!DOCTYPE html>
<html>
<head><title>Kairo - Terms of Service</title><meta name="viewport" content="width=device-width, initial-scale=1.0"><style>body{font-family:system-ui,-apple-system,sans-serif;background:#080a0d;color:#d8dde6;max-width:800px;margin:40px auto;padding:0 20px;line-height:1.6;}h1,h2{color:#fff;}a{color:#c59b27;}</style></head>
<body>
<h1>Kairo Terms of Service</h1>
<p><strong>Effective Date:</strong> November 28, 2026</p>
<h2>1. Acceptance of Terms</h2>
<p>By connecting your account or installing the Kairo extension, you agree to these Terms of Service.</p>
<h2>2. Service Description</h2>
<p>Kairo provides multi-agent email triage, retrieval augmented generation, and calendar assistance. The software is provided as-is under the MIT open-source license.</p>
<h2>3. User Responsibility</h2>
<p>Users retain full control and ultimate responsibility for approving all outbound email communications dispatched through the Kairo approval gate.</p>
</body>
</html>""")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host=settings.HOST, port=settings.PORT, reload=True)
