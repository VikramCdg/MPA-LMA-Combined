import asyncio
from datetime import datetime
from uuid import UUID

import pytest
from httpx import AsyncClient
from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.main import app
from app.models import Appointment, Practice, Provider
from app.services.availability import AvailabilityService, SlotQuery
from app.services.booking import BookingRequest, BookingService
from seed import run_seed


@pytest.fixture(scope="session", autouse=True)
def _event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session", autouse=True)
async def seed_db():
    # Populate demo data once for the test session
    await run_seed()
    yield


@pytest.fixture
async def async_client(seed_db):
    async with AsyncClient(app=app, base_url="http://testserver") as client:
        yield client


async def _get_practice_and_provider():
    async with AsyncSessionLocal() as db:
        practice = (await db.execute(select(Practice))).scalars().first()
        provider = (await db.execute(select(Provider))).scalars().first()
        return practice, provider


@pytest.mark.asyncio
async def test_health_endpoint(async_client: AsyncClient):
    resp = await async_client.get("/health")
    assert resp.status_code == 200
    assert resp.json().get("status") == "ok"


@pytest.mark.asyncio
async def test_chat_start_returns_html(async_client: AsyncClient):
    practice, _ = await _get_practice_and_provider()
    assert practice is not None
    resp = await async_client.get(f"/api/chat/start?practice_id={practice.id}")
    assert resp.status_code == 200
    assert "messages" in resp.text.lower()


@pytest.mark.asyncio
async def test_booking_service_creates_appointment():
    practice, provider = await _get_practice_and_provider()
    assert practice and provider

    async with AsyncSessionLocal() as db:
        availability = AvailabilityService(db)
        slots = await availability.get_available_slots(
            SlotQuery(practice_id=practice.id, provider_id=provider.id)
        )
        assert slots, "No available slots to test booking"
        slot = slots[0]

        booking_service = BookingService(db, availability)
        request = BookingRequest(
            practice_id=practice.id,
            session_id="test-session",
            patient_type="new",
            first_name="E2E",
            last_name="Tester",
            phone="555-0000",
            provider_id=provider.id,
            slot_datetime=slot.datetime,
            visit_type=slot.duration_minutes and "new_patient_physical" or "visit",
            reason_for_visit="E2E test booking",
            source="test",
        )
        result = await booking_service.create_booking(request)
        assert result.success, result.error_message
        assert result.appointment_id is not None

        # Verify appointment exists
        appt = (
            await db.execute(select(Appointment).where(Appointment.id == result.appointment_id))
        ).scalars().first()
        assert appt is not None
        assert appt.patient_id == result.patient_id
        assert appt.lead_id == result.lead_id
        assert isinstance(appt.provider_id, UUID)
        assert isinstance(appt.practice_id, UUID)
