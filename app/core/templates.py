"""Shared Jinja2 templates instance with global context."""
from fastapi.templating import Jinja2Templates
from app.core.config import settings

templates = Jinja2Templates(directory="templates")

# Make settings available in every template
templates.env.globals["settings"] = settings
templates.env.globals["current_year"] = 2025
