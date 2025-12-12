import asyncio
from uuid import UUID

import pytest
from httpx import AsyncClient
from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.main import app
from app.models import Appointment, Lead, Patient, Practice, Provider
from app.services.availability import AvailabilityService, SlotQuery
from app.services.booking import BookingRequest, BookingService
from seed import run_seed


@pytest.fixture(scope="session", autouse=True)
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session", autouse=True)
async def seed_db():
    # Populate demo data once for the test session
    await run_seed()
    yield


@pytest.fixture
async def client(seed_db):
    async with AsyncClient(app=app, base_url="http://testserver") as c:
        yield c


@pytest.fixture
def block_http_calls(monkeypatch):
    """Prevent outbound httpx/requests calls in offline mode."""
    def _blocked(*args, **kwargs):
        raise RuntimeError("Outbound HTTP blocked in offline tests")
    try:
        import httpx
        monkeypatch.setattr(httpx, "get", _blocked, raising=False)
        monkeypatch.setattr(httpx, "post", _blocked, raising=False)
    except Exception:
        pass
    return True


async def _get_practice_provider():
    async with AsyncSessionLocal() as db:
        practice = (await db.execute(select(Practice))).scalars().first()
        provider = (await db.execute(select(Provider))).scalars().first()
        return practice, provider, db


@pytest.mark.asyncio
async def test_health_offline(client: AsyncClient, block_http_calls):
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json().get("status") == "ok"


@pytest.mark.asyncio
async def test_booking_offline(block_http_calls):
    practice, provider, db = await _get_practice_provider()
    assert practice and provider

    availability = AvailabilityService(db)
    slots = await availability.get_available_slots(
        SlotQuery(practice_id=practice.id, provider_id=provider.id)
    )
    assert slots, "No available slots to test booking"
    slot = slots[0]

    booking_service = BookingService(db, availability)
    req = BookingRequest(
        practice_id=practice.id,
        session_id="offline-test",
        patient_type="new",
        first_name="Offline",
        last_name="Tester",
        phone="555-1212",
        provider_id=provider.id,
        slot_datetime=slot.datetime,
        visit_type="new_patient_physical",
        reason_for_visit="Offline booking test",
        source="test",
    )
    result = await booking_service.create_booking(req)
    assert result.success, result.error_message
    assert isinstance(result.appointment_id, UUID)
    assert isinstance(result.patient_id, UUID)
    assert isinstance(result.lead_id, UUID)

    # Verify records
    appt = (await db.execute(select(Appointment).where(Appointment.id == result.appointment_id))).scalars().first()
    patient = (await db.execute(select(Patient).where(Patient.id == result.patient_id))).scalars().first()
    lead = (await db.execute(select(Lead).where(Lead.id == result.lead_id))).scalars().first()
    assert appt and patient and lead
