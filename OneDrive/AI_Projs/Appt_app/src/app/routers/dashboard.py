from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

router = APIRouter(tags=["dashboard"])
templates = Jinja2Templates(directory="src/app/templates")


@router.get("/", response_class=HTMLResponse)
async def dashboard_root(request: Request):
    """Dashboard home page"""
    return templates.TemplateResponse("dashboard/home.html", {"request": request})


@router.get("/home", response_class=HTMLResponse)
async def dashboard_home(request: Request):
    """Dashboard home page (alias)"""
    return templates.TemplateResponse("dashboard/home.html", {"request": request})
