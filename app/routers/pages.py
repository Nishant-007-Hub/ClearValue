"""Page routes — Home, About, Services, Contact (multi-page)."""
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from app.core.templates import templates
from app.core.logging_config import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.get("/", response_class=HTMLResponse, name="home")
async def home(request: Request):
    return templates.TemplateResponse(
        "home.html",
        {"request": request, "page": "home"},
    )


@router.get("/about", response_class=HTMLResponse, name="about")
async def about(request: Request):
    return templates.TemplateResponse(
        "about.html",
        {"request": request, "page": "about"},
    )


@router.get("/services", response_class=HTMLResponse, name="services")
async def services(request: Request):
    return templates.TemplateResponse(
        "services.html",
        {"request": request, "page": "services"},
    )


@router.get("/contact", response_class=HTMLResponse, name="contact")
async def contact(request: Request):
    return templates.TemplateResponse(
        "contact.html",
        {"request": request, "page": "contact"},
    )
