from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import time

from app.core.config import settings
from app.core.logging_config import setup_logging, get_logger
from app.core.templates import templates
from app.routers import contact
from app.routers.routers import pages

# Initialize logging FIRST
setup_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown lifecycle."""
    logger.info("=" * 60)
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"Debug mode: {settings.DEBUG}")
    logger.info("=" * 60)
    yield
    logger.info("Application shutting down gracefully")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan,
    docs_url="/api/docs" if settings.DEBUG else None,
    redoc_url="/api/redoc" if settings.DEBUG else None,
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Include routers
app.include_router(pages.router, tags=["pages"])
app.include_router(contact.router, prefix="/api", tags=["contact"])


# ── Middleware: log every request with timing
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    client_ip = request.client.host if request.client else "unknown"
    logger.info(f"→ {request.method} {request.url.path} from {client_ip}")
    try:
        response = await call_next(request)
        elapsed_ms = (time.time() - start) * 1000
        logger.info(
            f"← {request.method} {request.url.path} "
            f"status={response.status_code} time={elapsed_ms:.2f}ms"
        )
        return response
    except Exception as e:
        elapsed_ms = (time.time() - start) * 1000
        logger.critical(
            f"✗ Unhandled exception on {request.method} {request.url.path} "
            f"after {elapsed_ms:.2f}ms: {type(e).__name__}: {e}",
        )
        raise


# ── Custom error pages
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    logger.warning(f"HTTP {exc.status_code} on {request.url.path}: {exc.detail}")
    if exc.status_code == 404:
        return templates.TemplateResponse(
            "errors/404.html",
            {"request": request, "settings": settings},
            status_code=404,
        )
    if exc.status_code == 500:
        return templates.TemplateResponse(
            "errors/500.html",
            {"request": request, "settings": settings},
            status_code=500,
        )
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.error(f"Validation error on {request.url.path}: {exc.errors()}")
    return JSONResponse(
        status_code=422,
        content={"detail": "Invalid input data", "errors": exc.errors()},
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.critical(
        f"Unhandled {type(exc).__name__} on {request.url.path}: {exc}",
    )
    return templates.TemplateResponse(
        "errors/500.html",
        {"request": request, "settings": settings},
        status_code=500,
    )


@app.get("/health", tags=["system"])
async def health_check():
    """Health check endpoint for Docker / load balancers."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }
