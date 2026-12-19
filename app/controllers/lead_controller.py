"""Public lead-capture endpoint for the landing-page savings calculator."""

from fastapi import APIRouter, Depends, Request, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database.session import get_db
from app.config.logger_config import get_logger
from app.config.settings import get_settings
from app.models.lead_models import SavingsReportLead
from app.utils.rate_limit import limiter

router = APIRouter(prefix="/api/leads", tags=["Leads"])

logger = get_logger("Leads")
settings = get_settings()


class SavingsReportLeadRequest(BaseModel):
    # Bounds mirror the calculator sliders on the landing page.
    email: EmailStr = Field(..., max_length=320)
    attendees: int = Field(..., ge=1, le=20000)
    moderators: int = Field(..., ge=1, le=100)
    hours_per_session: float = Field(..., ge=0.5, le=24)
    parallel_sessions: int = Field(..., ge=1, le=10)
    sessions_per_month: int = Field(..., ge=1, le=31)


@router.post("/savings-report", status_code=status.HTTP_201_CREATED)
@limiter.limit(lambda: settings.rate_limit_leads)
async def capture_savings_report_lead(
    request: Request,
    payload: SavingsReportLeadRequest,
    db: AsyncSession = Depends(get_db),
) -> dict[str, str]:
    """Store the email a visitor entered to get their savings report."""
    lead = SavingsReportLead(
        email=payload.email.lower(),
        attendees=payload.attendees,
        moderators=payload.moderators,
        hours_per_session=payload.hours_per_session,
        parallel_sessions=payload.parallel_sessions,
        sessions_per_month=payload.sessions_per_month,
    )
    db.add(lead)
    await db.commit()
    logger.info(f"[Leads] Savings-report lead captured (id={lead.id})")
    return {"status": "saved"}
