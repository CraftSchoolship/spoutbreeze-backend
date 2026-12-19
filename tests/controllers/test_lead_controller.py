"""Tests for the public savings-calculator lead endpoint.

`POST /api/leads/savings-report` is unauthenticated and writes one row per
call, so it must validate input against the calculator bounds and be
rate-limited.
"""

import pytest
from sqlalchemy import select

from app.models.lead_models import SavingsReportLead

pytestmark = pytest.mark.anyio


_VALID_PAYLOAD = {
    "email": "Ada@Example.com",
    "attendees": 2000,
    "moderators": 5,
    "hours_per_session": 2.5,
    "parallel_sessions": 4,
    "sessions_per_month": 8,
}


async def test_lead_is_stored(client, db_session):
    resp = await client.post("/api/leads/savings-report", json=_VALID_PAYLOAD)

    assert resp.status_code == 201
    assert resp.json() == {"status": "saved"}

    leads = (await db_session.execute(select(SavingsReportLead))).scalars().all()
    assert len(leads) == 1
    lead = leads[0]
    assert lead.email == "ada@example.com"
    assert lead.attendees == 2000
    assert lead.moderators == 5
    assert lead.hours_per_session == 2.5
    assert lead.parallel_sessions == 4
    assert lead.sessions_per_month == 8
    assert lead.created_at is not None


async def test_lead_rejects_invalid_email(client):
    resp = await client.post("/api/leads/savings-report", json={**_VALID_PAYLOAD, "email": "not-an-email"})
    assert resp.status_code == 422


@pytest.mark.parametrize(
    "field,value",
    [
        ("attendees", 0),
        ("attendees", 20001),
        ("moderators", 101),
        ("hours_per_session", 0),
        ("parallel_sessions", 11),
        ("sessions_per_month", 0),
    ],
)
async def test_lead_rejects_out_of_range_inputs(client, field, value):
    resp = await client.post("/api/leads/savings-report", json={**_VALID_PAYLOAD, field: value})
    assert resp.status_code == 422


async def test_lead_is_rate_limited(client):
    """rate_limit_leads defaults to 5/minute; the 6th call from the same IP
    must be rejected with 429."""
    codes = [(await client.post("/api/leads/savings-report", json=_VALID_PAYLOAD)).status_code for _ in range(6)]

    assert codes[:5] == [201] * 5
    assert codes[5] == 429
