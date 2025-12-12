from __future__ import annotations

import asyncio
import json
import random
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable
from uuid import UUID

from sqlalchemy import select

from app.database import AsyncSessionLocal, create_tables
from app.models import (
    Appointment,
    AppointmentStatus,
    AvailabilityTemplate,
    FAQ,
    InsuranceCarrier,
    Lead,
    LeadStatus,
    Patient,
    PipelineStage,
    Practice,
    Provider,
    Source,
    VisitType,
)
from app.models.base import InsuranceFitStatus, Urgency

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SEED_PATH = PROJECT_ROOT / "configs" / "demo_data" / "seed.json"


def _load_seed_config() -> dict[str, Any]:
    with SEED_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def _tz(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


async def get_or_create(session, model, match: dict, defaults: dict | None = None):
    defaults = defaults or {}
    result = await session.execute(select(model).filter_by(**match))
    instance = result.scalars().first()
    created = False
    if instance:
        for key, value in defaults.items():
            setattr(instance, key, value)
    else:
        instance = model(**{**match, **defaults})
        session.add(instance)
        created = True
    return instance, created


async def seed_practice(session, data: dict) -> Practice:
    practice, _ = await get_or_create(
        session,
        Practice,
        {"name": data["name"]},
        {
            "business_mode": data.get("business_mode", "healthcare"),
            "address_line1": data.get("address_line1"),
            "city": data.get("city"),
            "state": data.get("state"),
            "zip": data.get("zip"),
            "phone": data.get("phone"),
            "email": data.get("email"),
            "timezone": data.get("timezone", "America/New_York"),
            "settings": data.get("settings", {}),
        },
    )
    await session.commit()
    return practice


async def seed_provider(session, practice_id: UUID, data: dict) -> Provider:
    provider, _ = await get_or_create(
        session,
        Provider,
        {"practice_id": practice_id, "npi": data["npi"]},
        {
            "first_name": data["first_name"],
            "last_name": data["last_name"],
            "credentials": data.get("credentials"),
            "display_name": data.get("display_name"),
            "title": data.get("title"),
            "specialties": data.get("specialties", []),
            "accepts_new_patients": data.get("accepts_new_patients", True),
            "default_slot_duration": data.get("default_slot_duration", 30),
        },
    )
    await session.commit()
    return provider


async def seed_insurance(session, practice_id: UUID, carriers: list[dict]) -> dict[str, InsuranceCarrier]:
    created: dict[str, InsuranceCarrier] = {}
    for carrier in carriers:
        obj, _ = await get_or_create(
            session,
            InsuranceCarrier,
            {"practice_id": practice_id, "name": carrier["name"]},
            {
                "aliases": carrier.get("aliases", []),
                "is_accepted": carrier.get("is_accepted", True),
                "accepted_plan_types": carrier.get("accepted_plan_types", []),
                "rejected_plan_types": carrier.get("rejected_plan_types", []),
                "payer_id": carrier.get("payer_id"),
                "notes": carrier.get("notes"),
            },
        )
        created[carrier["name"]] = obj
    await session.commit()
    return created


async def seed_visit_types(session, practice_id: UUID, visit_types: list[dict]) -> dict[str, VisitType]:
    created: dict[str, VisitType] = {}
    for vt in visit_types:
        obj, _ = await get_or_create(
            session,
            VisitType,
            {"practice_id": practice_id, "name": vt["name"]},
            {
                "code": vt.get("code"),
                "description": vt.get("description"),
                "duration_minutes": vt.get("duration_minutes", 30),
                "available_for_new_patients": vt.get("available_for_new_patients", True),
                "available_for_existing_patients": vt.get("available_for_existing_patients", True),
                "available_telehealth": vt.get("available_telehealth", False),
                "requires_referral": vt.get("requires_referral", False),
                "requires_authorization": vt.get("requires_authorization", False),
                "same_day_allowed": vt.get("same_day_allowed", True),
                "advance_booking_days_max": vt.get("advance_booking_days_max", 90),
                "patient_instructions": vt.get("patient_instructions"),
                "pre_visit_forms": vt.get("pre_visit_forms", []),
                "default_cpt_codes": vt.get("default_cpt_codes", []),
                "display_order": vt.get("display_order", 0),
                "color": vt.get("color"),
            },
        )
        created[vt["name"]] = obj
    await session.commit()
    return created


def _parse_date(value: str | None) -> date | None:
    return date.fromisoformat(value) if value else None


async def seed_patients(
    session,
    practice_id: UUID,
    provider_id: UUID,
    patient_data: list[dict],
    insurance_lookup: dict[str, InsuranceCarrier],
) -> list[Patient]:
    patients: list[Patient] = []
    for pdata in patient_data:
        match_key = {"practice_id": practice_id, "email": pdata.get("email")}
        defaults = {
            "first_name": pdata["first_name"],
            "last_name": pdata["last_name"],
            "date_of_birth": _parse_date(pdata.get("date_of_birth")),
            "gender": pdata.get("gender"),
            "phone_mobile": pdata.get("phone_mobile"),
            "phone_home": pdata.get("phone_home"),
            "contact_preference": pdata.get("contact_preference", "phone"),
            "insurance_carrier_id": None,
            "insurance_carrier_name": pdata.get("insurance_carrier"),
            "insurance_plan_type": pdata.get("insurance_plan_type"),
            "conditions": pdata.get("conditions", []),
            "preferred_provider_id": provider_id,
            "preferred_language": pdata.get("preferred_language", "en"),
            "consent_sms": pdata.get("consent_sms", True),
            "consent_email": pdata.get("consent_email", True),
        }
        carrier_name = pdata.get("insurance_carrier")
        if carrier_name and carrier_name in insurance_lookup:
            defaults["insurance_carrier_id"] = insurance_lookup[carrier_name].id
        patient, _ = await get_or_create(session, Patient, match_key, defaults)
        patients.append(patient)
    await session.commit()
    return patients


async def seed_leads(session, practice_id: UUID, leads_data: list[dict]) -> list[Lead]:
    leads: list[Lead] = []
    for ldata in leads_data:
        match = {"practice_id": practice_id, "source_detail": ldata.get("source_detail")}
        defaults = {
            "source": Source(ldata.get("source", "chat")),
            "first_name": ldata.get("first_name"),
            "last_name": ldata.get("last_name"),
            "phone": ldata.get("phone"),
            "email": ldata.get("email"),
            "reason_for_visit": ldata.get("reason_for_visit"),
            "urgency": Urgency(ldata.get("urgency", Urgency.routine)),
            "qualification_status": LeadStatus(ldata.get("qualification_status", LeadStatus.new)),
            "pipeline_stage": PipelineStage(ldata.get("pipeline_stage", PipelineStage.new)),
            "next_action": ldata.get("next_action"),
            "next_action_due": ldata.get("next_action_due"),
            "conversation_summary": ldata.get("conversation_summary"),
            "insurance_fit_status": InsuranceFitStatus(ldata.get("insurance_fit_status", InsuranceFitStatus.pending)),
        }
        lead, _ = await get_or_create(session, Lead, match, defaults)
        leads.append(lead)
    await session.commit()
    return leads


async def seed_availability(session, practice_id: UUID, provider_id: UUID, slots: list[dict]) -> None:
    for slot in slots:
        obj, _ = await get_or_create(
            session,
            AvailabilityTemplate,
            {
                "practice_id": practice_id,
                "provider_id": provider_id,
                "day_of_week": slot["day_of_week"],
                "start_time": time.fromisoformat(slot["start_time"]),
                "end_time": time.fromisoformat(slot["end_time"]),
            },
            {
                "location_type": slot.get("location_type", "in_person"),
                "location_name": slot.get("location_name"),
                "visit_types_allowed": slot.get("visit_types_allowed", []),
                "new_patients_allowed": slot.get("new_patients_allowed", True),
                "effective_from": _parse_date(slot.get("effective_from")),
                "effective_to": _parse_date(slot.get("effective_to")),
                "is_active": slot.get("is_active", True),
            },
        )
    await session.commit()


async def seed_faq(session, practice_id: UUID, faq_items: list[dict]) -> None:
    for item in faq_items:
        await get_or_create(
            session,
            FAQ,
            {"practice_id": practice_id, "question": item["question"]},
            {
                "answer": item["answer"],
                "category": item.get("category"),
                "keywords": item.get("keywords", []),
                "display_order": item.get("display_order", 0),
            },
        )
    await session.commit()


def _appointment_times_per_day(start_date: datetime) -> Iterable[datetime]:
    base_hours = [9, 11, 13, 15, 16]
    count = random.randint(3, 5)
    random.shuffle(base_hours)
    for hour in base_hours[:count]:
        yield _tz(start_date.replace(hour=hour, minute=0, second=0, microsecond=0))


async def seed_appointments(
    session,
    practice_id: UUID,
    provider_id: UUID,
    patients: list[Patient],
    visit_types: dict[str, VisitType],
    lead_lookup: list[Lead],
) -> None:
    now = datetime.now(timezone.utc)
    visit_type_list = list(visit_types.keys())
    statuses = [
        AppointmentStatus.scheduled,
        AppointmentStatus.confirmed,
        AppointmentStatus.reminder_sent,
    ]
    for day_offset in range(1, 8):
        day = now + timedelta(days=day_offset)
        for dt_slot in _appointment_times_per_day(day):
            patient = random.choice(patients)
            visit_type_name = random.choice(visit_type_list)
            status = random.choice(statuses)
            match = {"practice_id": practice_id, "scheduled_datetime": dt_slot, "provider_id": provider_id}
            defaults = {
                "patient_id": patient.id,
                "visit_type": visit_type_name,
                "duration_minutes": visit_types[visit_type_name].duration_minutes,
                "status": status,
                "lead_id": random.choice(lead_lookup).id if lead_lookup else None,
            }
            await get_or_create(session, Appointment, match, defaults)
    await session.commit()


async def run_seed() -> None:
    if not SEED_PATH.exists():
        raise FileNotFoundError(f"Seed config not found at {SEED_PATH}")

    await create_tables()
    seed_data = _load_seed_config()

    async with AsyncSessionLocal() as session:
        practice = await seed_practice(session, seed_data["practice"])
        provider = await seed_provider(session, practice.id, seed_data["provider"])
        insurance_lookup = await seed_insurance(session, practice.id, seed_data["insurance_carriers"])
        visit_types = await seed_visit_types(session, practice.id, seed_data["visit_types"])
        patients = await seed_patients(
            session, practice.id, provider.id, seed_data["patients"], insurance_lookup
        )
        leads = await seed_leads(session, practice.id, seed_data["leads"])
        await seed_appointments(session, practice.id, provider.id, patients, visit_types, leads)
        await seed_availability(session, practice.id, provider.id, seed_data["availability_templates"])
        await seed_faq(session, practice.id, seed_data["faq"])

    print("✅ Seed data created successfully!")


if __name__ == "__main__":
    asyncio.run(run_seed())
