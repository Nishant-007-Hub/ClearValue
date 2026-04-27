"""Contact form API endpoint."""
from fastapi import APIRouter, BackgroundTasks, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr, Field, field_validator

from app.core.email_service import send_contact_notification
from app.core.logging_config import get_logger

logger = get_logger(__name__)
router = APIRouter()


class ContactPayload(BaseModel):
    name:    str = Field(..., min_length=2, max_length=100)
    email:   EmailStr
    phone:   str = Field(default="", max_length=30)
    service: str = Field(default="", max_length=100)
    message: str = Field(..., min_length=10, max_length=2000)

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Name cannot be blank")
        return v

    @field_validator("message")
    @classmethod
    def message_not_blank(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 10:
            raise ValueError("Message must be at least 10 characters")
        return v


@router.post("/contact")
async def submit_contact(
    payload: ContactPayload,
    background: BackgroundTasks,
    request: Request,
):
    client_ip = request.client.host if request.client else "unknown"
    logger.info(
        f"Contact form submission: name={payload.name!r}, email={payload.email!r}, "
        f"service={payload.service!r}, ip={client_ip}"
    )

    # Send email in background so we respond fast
    background.add_task(
        send_contact_notification,
        name=payload.name,
        email=str(payload.email),
        phone=payload.phone,
        service=payload.service,
        message=payload.message,
    )

    return JSONResponse(
        {
            "status": "success",
            "message": "Thank you! We'll be in touch within 24 hours.",
        }
    )
