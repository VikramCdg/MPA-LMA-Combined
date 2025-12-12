from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .config import get_settings
from .database import create_tables
from .routers import appointments, booking, chat, dashboard, leads, patients, tasks

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent.parent

settings = get_settings()

app = FastAPI(title="360 Receptionist", debug=settings.DEBUG)

# CORS (open for demo)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # open for demo; tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files
static_dir = PROJECT_ROOT / "static"
static_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")


# Include routers
app.include_router(chat.router, prefix="/api/chat")
app.include_router(leads.router)
app.include_router(appointments.router)
app.include_router(patients.router)
app.include_router(booking.router)
app.include_router(tasks.router)
app.include_router(dashboard.router, prefix="/dashboard")


@app.on_event("startup")
async def on_startup() -> None:
    """
    Startup hook: ensure database/tables exist.
    """
    await create_tables()


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}
