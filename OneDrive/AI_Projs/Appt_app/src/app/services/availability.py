from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from typing import Any, Dict, Iterable, List, Optional
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import (
    Appointment,
    AppointmentStatus,
    AvailabilityTemplate,
    CalendarIntegration,
    Practice,
    Provider,
    SlotHold,
    VisitType,
)
from app.services.google_calendar import GoogleCalendarService


@dataclass
class AvailableSlot:
    datetime: datetime
    provider_id: UUID
    provider_name: str
    duration_minutes: int
    location_type: str


@dataclass
class SlotQuery:
    practice_id: UUID
    provider_id: UUID | None = None
    visit_type: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    patient_type: str = "new"


class BookingRules:
    def __init__(self, practice_settings: Dict[str, Any]):
        self.settings = practice_settings or {}

    def filter_slots(self, slots: list[datetime], visit_type: VisitType, patient_type: str) -> list[datetime]:
        now = datetime.now(timezone.utc)
        filtered: list[datetime] = []
        lead_hours = self.settings.get("booking_lead_time_hours", 2)
        allow_same_day = self.settings.get("allow_same_day_booking", True)
        cutoff_time = time(15, 0)
        max_days = getattr(visit_type, "advance_booking_days_max", None) or 90

        for slot in slots:
            if slot < now + timedelta(hours=lead_hours):
                continue
            if slot.date() == now.date():
                if not allow_same_day:
                    continue
                if now.time() > cutoff_time:
                    continue
            if slot.date() > now.date() + timedelta(days=max_days):
                continue
            if patient_type == "new" and not getattr(visit_type, "available_for_new_patients", True):
                continue
            if patient_type == "existing" and not getattr(visit_type, "available_for_existing_patients", True):
                continue
            filtered.append(slot)

        return filtered


class AvailabilityService:
    def __init__(self, db_session: AsyncSession):
        self.db = db_session

    async def get_available_slots(self, query: SlotQuery) -> list[AvailableSlot]:
        start_date = query.start_date or datetime.now(timezone.utc).date()
        end_date = query.end_date or (start_date + timedelta(days=14))

        practice_settings = await self._get_practice_settings(query.practice_id)
        visit_type_obj = await self._get_visit_type(query.practice_id, query.visit_type)
        booking_rules = BookingRules(practice_settings or {})

        providers = await self._get_providers(query.practice_id, query.provider_id)
        templates = await self._get_templates(query.practice_id, providers, start_date, end_date)
        appointments = await self._get_appointments(providers, start_date, end_date)
        holds = await self._get_slot_holds(providers, start_date, end_date)
        external_busy = await self._get_external_busy(providers, start_date, end_date)

        slots: list[AvailableSlot] = []
        for provider in providers:
            provider_templates = templates.get(provider.id, [])
            booked_ranges = appointments.get(provider.id, [])
            held_ranges = holds.get(provider.id, [])
            slot_duration = self._resolve_duration(provider, visit_type_obj)

            for day in self._daterange(start_date, end_date):
                day_templates = [t for t in provider_templates if self._template_applies_on(t, day)]
                for tmpl in day_templates:
                    generated = self._generate_slots_from_template(tmpl, day, slot_duration)
                    filtered = booking_rules.filter_slots(generated, visit_type_obj, query.patient_type)
                    for slot_dt in filtered:
                        if self._conflicts(slot_dt, slot_duration, booked_ranges):
                            continue
                        if self._conflicts(slot_dt, slot_duration, external_busy.get(provider.id, [])):
                            continue
                        if self._conflicts(slot_dt, slot_duration, held_ranges):
                            continue
                        slots.append(
                            AvailableSlot(
                                datetime=slot_dt,
                                provider_id=provider.id,
                                provider_name=f"{provider.first_name} {provider.last_name}".strip(),
                                duration_minutes=slot_duration,
                                location_type=tmpl.location_type or "in_person",
                            )
                        )

        slots.sort(key=lambda s: s.datetime)
        return slots

    async def is_slot_available(
        self, provider_id: UUID, slot_datetime: datetime, duration_minutes: int
    ) -> bool:
        start_date = slot_datetime.date()
        end_date = start_date
        appointments = await self._get_appointments([provider_id], start_date, end_date)
        holds = await self._get_slot_holds([provider_id], start_date, end_date)
        booked = appointments.get(provider_id, [])
        held = holds.get(provider_id, [])
        return not self._conflicts(slot_datetime, duration_minutes, booked + held)

    async def hold_slot(
        self,
        provider_id: UUID,
        slot_datetime: datetime,
        duration_minutes: int,
        session_id: str,
        hold_minutes: int = 10,
    ) -> bool:
        if not await self.is_slot_available(provider_id, slot_datetime, duration_minutes):
            return False

        expires_at = datetime.now(timezone.utc) + timedelta(minutes=hold_minutes)
        hold = SlotHold(
            provider_id=provider_id,
            slot_datetime=slot_datetime,
            duration_minutes=duration_minutes,
            session_id=session_id,
            expires_at=expires_at,
        )
        self.db.add(hold)
        await self.db.commit()
        return True

    async def release_slot(self, session_id: str) -> None:
        await self.db.execute(
            SlotHold.__table__.delete().where(SlotHold.session_id == session_id)
        )
        await self.db.commit()

    async def _get_practice_settings(self, practice_id: UUID) -> dict:
        result = await self.db.execute(select(Practice.settings).where(Practice.id == practice_id))
        return result.scalar_one_or_none() or {}

    async def _get_visit_type(self, practice_id: UUID, name: str | None) -> VisitType:
        if not name:
            dummy = VisitType(
                practice_id=practice_id,
                name="default",
                duration_minutes=30,
                available_for_new_patients=True,
                available_for_existing_patients=True,
                advance_booking_days_max=90,
            )
            return dummy
        result = await self.db.execute(
            select(VisitType).where(VisitType.practice_id == practice_id, VisitType.name == name)
        )
        visit_type = result.scalars().first()
        if not visit_type:
            visit_type = VisitType(
                practice_id=practice_id,
                name=name,
                duration_minutes=30,
                available_for_new_patients=True,
                available_for_existing_patients=True,
                advance_booking_days_max=90,
            )
        return visit_type

    async def _get_providers(self, practice_id: UUID, provider_id: UUID | None) -> list[Provider]:
        stmt = select(Provider).where(Provider.practice_id == practice_id)
        if provider_id:
            stmt = stmt.where(Provider.id == provider_id)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def _get_templates(
        self, practice_id: UUID, providers: Iterable[Provider], start: date, end: date
    ) -> dict[UUID, list[AvailabilityTemplate]]:
        provider_ids = [p.id for p in providers]
        if not provider_ids:
            return {}
        stmt = (
            select(AvailabilityTemplate)
            .where(AvailabilityTemplate.practice_id == practice_id)
            .where(AvailabilityTemplate.provider_id.in_(provider_ids))
        )
        result = await self.db.execute(stmt)
        templates: dict[UUID, list[AvailabilityTemplate]] = {pid: [] for pid in provider_ids}
        for tmpl in result.scalars().all():
            templates[tmpl.provider_id].append(tmpl)
        return templates

    async def _get_appointments(
        self, providers: Iterable[Provider | UUID], start: date, end: date
    ) -> dict[UUID, list[tuple[datetime, datetime]]]:
        provider_ids = [p if isinstance(p, UUID) else p.id for p in providers]
        if not provider_ids:
            return {}
        stmt = (
            select(Appointment)
            .where(Appointment.provider_id.in_(provider_ids))
            .where(Appointment.status.not_in([AppointmentStatus.cancelled, AppointmentStatus.rescheduled]))
            .where(func.date(Appointment.scheduled_datetime) >= start)
            .where(func.date(Appointment.scheduled_datetime) <= end)
        )
        result = await self.db.execute(stmt)
        data: dict[UUID, list[tuple[datetime, datetime]]] = {pid: [] for pid in provider_ids}
        for appt in result.scalars().all():
            start_dt = appt.scheduled_datetime
            end_dt = appt.scheduled_datetime + timedelta(minutes=appt.duration_minutes or 30)
            data[appt.provider_id].append((start_dt, end_dt))
        return data

    async def _get_slot_holds(
        self, providers: Iterable[Provider | UUID], start: date, end: date
    ) -> dict[UUID, list[tuple[datetime, datetime]]]:
        provider_ids = [p if isinstance(p, UUID) else p.id for p in providers]
        if not provider_ids:
            return {}
        now = datetime.now(timezone.utc)
        stmt = (
            select(SlotHold)
            .where(SlotHold.provider_id.in_(provider_ids))
            .where(func.date(SlotHold.slot_datetime) >= start)
            .where(func.date(SlotHold.slot_datetime) <= end)
            .where(SlotHold.expires_at > now)
        )
        result = await self.db.execute(stmt)
        data: dict[UUID, list[tuple[datetime, datetime]]] = {pid: [] for pid in provider_ids}
        for hold in result.scalars().all():
            start_dt = hold.slot_datetime
            end_dt = hold.slot_datetime + timedelta(minutes=hold.duration_minutes)
            data[hold.provider_id].append((start_dt, end_dt))
        return data

    async def _get_external_busy(
        self, providers: Iterable[Provider | UUID], start: date, end: date
    ) -> dict[UUID, list[tuple[datetime, datetime]]]:
        provider_ids = [p if isinstance(p, UUID) else p.id for p in providers]
        if not provider_ids:
            return {}
        integrations = (
            await self.db.execute(
                select(CalendarIntegration).where(
                    CalendarIntegration.provider_id.in_(provider_ids),
                    CalendarIntegration.calendar_type == "google",
                    CalendarIntegration.sync_enabled == True,  # noqa: E712
                )
            )
        ).scalars().all()

        service = GoogleCalendarService()
        data: dict[UUID, list[tuple[datetime, datetime]]] = {pid: [] for pid in provider_ids}
        for integ in integrations:
            busy = await service.get_busy_times(integ, start, end)
            data[integ.provider_id].extend(busy)
        return data

    def _resolve_duration(self, provider: Provider, visit_type: VisitType) -> int:
        return (
            getattr(visit_type, "duration_minutes", None)
            or getattr(provider, "default_slot_duration", None)
            or 30
        )

    def _template_applies_on(self, template: AvailabilityTemplate, target_date: date) -> bool:
        # Template day_of_week uses 0=Sunday; Python weekday uses 0=Monday
        python_weekday = target_date.weekday()  # 0 Monday
        template_weekday = (template.day_of_week + 6) % 7
        if python_weekday != template_weekday:
            return False
        if template.effective_from and target_date < template.effective_from:
            return False
        if template.effective_to and target_date > template.effective_to:
            return False
        return template.is_active

    def _generate_slots_from_template(
        self, template: AvailabilityTemplate, target_date: date, slot_duration: int
    ) -> list[datetime]:
        slots: list[datetime] = []
        start_dt = datetime.combine(target_date, template.start_time, tzinfo=timezone.utc)
        end_dt = datetime.combine(target_date, template.end_time, tzinfo=timezone.utc)
        current = start_dt
        while current + timedelta(minutes=slot_duration) <= end_dt:
            slots.append(current)
            current += timedelta(minutes=slot_duration)
        return slots

    def _conflicts(
        self, slot_start: datetime, slot_duration: int, booked_ranges: list[tuple[datetime, datetime]]
    ) -> bool:
        slot_end = slot_start + timedelta(minutes=slot_duration)
        for booked_start, booked_end in booked_ranges:
            if slot_start < booked_end and slot_end > booked_start:
                return True
        return False

    def _daterange(self, start: date, end: date) -> Iterable[date]:
        current = start
        while current <= end:
            yield current
            current += timedelta(days=1)


def format_slots_for_ui(slots: list[AvailableSlot]) -> list[dict[str, Any]]:
    grouped: dict[str, dict[str, Any]] = {}
    for slot in slots:
        date_key = slot.datetime.strftime("%Y-%m-%d")
        if date_key not in grouped:
            grouped[date_key] = {
                "date": slot.datetime.strftime("%A, %B %d"),
                "date_iso": date_key,
                "slots": [],
            }
        grouped[date_key]["slots"].append(
            {
                "time": slot.datetime.strftime("%I:%M %p"),
                "datetime_iso": slot.datetime.isoformat(),
                "provider_id": str(slot.provider_id),
                "provider_name": slot.provider_name,
                "duration": slot.duration_minutes,
                "location_type": slot.location_type,
            }
        )
    return list(grouped.values())
