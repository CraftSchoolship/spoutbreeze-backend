from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, Float, Index, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.config.database.session import Base
from app.utils.datetime_utils import utcnow


class SavingsReportLead(Base):
    """Email captured by the landing-page savings calculator ("Get my free
    savings report"), together with the calculator inputs the visitor chose.

    Costs are not stored: they are derived from the inputs by the frontend
    pricing model, which can change over time.
    """

    __tablename__ = "savings_report_leads"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        nullable=False,
    )
    email: Mapped[str] = mapped_column(String(320), nullable=False)
    attendees: Mapped[int] = mapped_column(Integer, nullable=False)
    moderators: Mapped[int] = mapped_column(Integer, nullable=False)
    hours_per_session: Mapped[float] = mapped_column(Float, nullable=False)
    parallel_sessions: Mapped[int] = mapped_column(Integer, nullable=False)
    sessions_per_month: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)

    __table_args__ = (
        Index("ix_savings_report_leads_email", "email"),
        Index("ix_savings_report_leads_created_at", "created_at"),
    )
