from __future__ import annotations

import logging
import random
import string
from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional
from uuid import UUID, uuid4

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Appointment, AppointmentStatus, Lead, Patient, Provider, VisitType
from app.services.availability import AvailabilityService

logger = logging.getLogger(__name__)


@dataclass
class BookingRequest:
    practice_id: UUID
    session_id: str
    patient_type: str  # "new" or "existing"
    first_name: str
    last_name: str
    phone: str
    email: Optional[str] = None
    date_of_birth: Optional[date] = None
    existing_patient_id: Optional[UUID] = None
    provider_id: UUID | None = None
    slot_datetime: datetime | None = None
    visit_type: str | None = None
    reason_for_visit: Optional[str] = None
    insurance_carrier: Optional[str] = None
    insurance_plan_type: Optional[str] = None
    source: str = "chat"


@dataclass
class BookingResult:
    success: bool
    appointment_id: Optional[UUID] = None
    patient_id: Optional[UUID] = None
    lead_id: Optional[UUID] = None
    confirmation_number: Optional[str] = None
    error_message: Optional[str] = None
    appointment_details: Optional[dict] = None


class BookingService:
    def __init__(self, db_session: AsyncSession, availability_service: AvailabilityService):
        self.db = db_session
        self.availability = availability_service

    async def create_booking(self, request: BookingRequest) -> BookingResult:
        try:
            if not request.provider_id or not request.slot_datetime or not request.visit_type:
                return BookingResult(success=False, error_message="Missing provider, slot, or visit type.")

            duration = await self._get_duration(request.practice_id, request.visit_type)
            slot_available = await self.availability.is_slot_available(
                request.provider_id, request.slot_datetime, duration
            )
            if not slot_available:
                return BookingResult(
                    success=False,
                    error_message="Sorry, that time slot is no longer available.",
                )

            patient = await self._resolve_patient(request)
            if not patient:
                return BookingResult(success=False, error_message="Unable to create patient record.")

            lead = await self._create_lead(request, patient.id)
            appointment = await self._create_appointment(request, patient.id, lead.id, duration)
            await self._update_lead_converted(lead.id, patient.id, appointment.id)

            confirmation = self._generate_confirmation_number()
            details = await self._get_appointment_details(appointment.id)

            # release any holds for this session
            await self.availability.release_slot(request.session_id)

            return BookingResult(
                success=True,
                appointment_id=appointment.id,
                patient_id=patient.id,
                lead_id=lead.id,
                confirmation_number=confirmation,
                appointment_details=details,
            )
        except Exception as exc:  # noqa: BLE001
            logger.error("Booking failed: %s", exc, exc_info=True)
            return BookingResult(
                success=False,
                error_message="An error occurred while booking. Please try again.",
            )

    async def cancel_booking(
        self, appointment_id: UUID, reason: str, cancelled_by: str = "patient"
    ) -> bool:
        result = await self.db.execute(select(Appointment).where(Appointment.id == appointment_id))
        appointment = result.scalars().first()
        if not appointment:
            return False
        appointment.status = AppointmentStatus.cancelled
        appointment.cancellation_reason = reason
        appointment.cancelled_by = cancelled_by
        appointment.cancelled_at = datetime.utcnow()
        await self.db.commit()
        return True

    async def reschedule_booking(
        self, appointment_id: UUID, new_datetime: datetime, reason: Optional[str] = None
    ) -> BookingResult:
        result = await self.db.execute(select(Appointment).where(Appointment.id == appointment_id))
        appt = result.scalars().first()
        if not appt:
            return BookingResult(success=False, error_message="Appointment not found.")

        duration = appt.duration_minutes or 30
        available = await self.availability.is_slot_available(appt.provider_id, new_datetime, duration)
        if not available:
            return BookingResult(success=False, error_message="New time is not available.")

        appt.rescheduled_from_id = appt.id
        appt.scheduled_datetime = new_datetime
        appt.status = AppointmentStatus.rescheduled
        appt.rescheduled_to_id = appt.id
        if reason:
            appt.cancellation_reason = reason
        await self.db.commit()
        details = await self._get_appointment_details(appt.id)
        return BookingResult(success=True, appointment_id=appt.id, appointment_details=details)

    async def _resolve_patient(self, request: BookingRequest) -> Patient | None:
        if request.patient_type == "existing" and request.existing_patient_id:
            res = await self.db.execute(select(Patient).where(Patient.id == request.existing_patient_id))
            return res.scalars().first()
        return await self._find_or_create_patient(request)

    async def _find_or_create_patient(self, request: BookingRequest) -> Patient | None:
        stmt = (
            select(Patient)
            .where(Patient.practice_id == request.practice_id)
            .where(or_(Patient.phone_mobile == request.phone, Patient.email == request.email))
        )
        result = await self.db.execute(stmt)
        patient = result.scalars().first()
        if patient:
            # update contact info if missing
            if request.email and not patient.email:
                patient.email = request.email
            await self.db.commit()
            await self.db.refresh(patient)
            return patient

        patient = Patient(
            id=uuid4(),
            practice_id=request.practice_id,
            first_name=request.first_name,
            last_name=request.last_name,
            phone_mobile=request.phone,
            email=request.email,
            date_of_birth=request.date_of_birth,
            insurance_carrier_name=request.insurance_carrier,
            insurance_plan_type=request.insurance_plan_type,
            source=request.source,
            patient_status="active",
        )
        self.db.add(patient)
        await self.db.commit()
        await self.db.refresh(patient)
        return patient

    async def _create_lead(self, request: BookingRequest, patient_id: UUID) -> Lead:
        lead = Lead(
            id=uuid4(),
            practice_id=request.practice_id,
            session_id=request.session_id,
            source=request.source,
            first_name=request.first_name,
            last_name=request.last_name,
            phone=request.phone,
            email=request.email,
            patient_type=request.patient_type,
            request_type="appointment",
            visit_type_requested=request.visit_type,
            reason_for_visit=request.reason_for_visit,
            insurance_carrier=request.insurance_carrier,
            insurance_plan_type=request.insurance_plan_type,
            qualification_status="converted",
            pipeline_stage="converted",
            qualification_score=100,
            converted_to_patient_id=patient_id,
        )
        self.db.add(lead)
        await self.db.commit()
        await self.db.refresh(lead)
        return lead

    async def _create_appointment(
        self, request: BookingRequest, patient_id: UUID, lead_id: UUID, duration_minutes: int
    ) -> Appointment:
        visit_type_obj = await self._get_visit_type(request.practice_id, request.visit_type)
        provider = await self._get_provider(request.provider_id)

        appointment = Appointment(
            id=uuid4(),
            practice_id=request.practice_id,
            patient_id=patient_id,
            provider_id=request.provider_id,
            lead_id=lead_id,
            scheduled_datetime=request.slot_datetime,
            duration_minutes=duration_minutes,
            visit_type=request.visit_type or (visit_type_obj.name if visit_type_obj else "unspecified"),
            visit_type_id=visit_type_obj.id if visit_type_obj else None,
            reason_for_visit=request.reason_for_visit,
            status=AppointmentStatus.scheduled,
            source=request.source,
            insurance_carrier=request.insurance_carrier,
            insurance_plan_type=request.insurance_plan_type,
            location_type="in_person",
        )

        self.db.add(appointment)
        await self.db.commit()
        await self.db.refresh(appointment)
        return appointment

    async def _update_lead_converted(self, lead_id: UUID, patient_id: UUID, appointment_id: UUID) -> None:
        result = await self.db.execute(select(Lead).where(Lead.id == lead_id))
        lead = result.scalars().first()
        if not lead:
            return
        lead.converted_to_patient_id = patient_id
        lead.converted_to_appointment_id = appointment_id
        lead.pipeline_stage = "converted"
        lead.qualification_status = "converted"
        await self.db.commit()

    async def _get_duration(self, practice_id: UUID, visit_type_name: str | None) -> int:
        vt = await self._get_visit_type(practice_id, visit_type_name)
        if vt and vt.duration_minutes:
            return vt.duration_minutes
        return 30

    async def _get_visit_type(self, practice_id: UUID, visit_type_name: str | None) -> VisitType | None:
        if not visit_type_name:
            return None
        res = await self.db.execute(
            select(VisitType).where(
                VisitType.practice_id == practice_id,
                VisitType.name == visit_type_name,
            )
        )
        return res.scalars().first()

    async def _get_provider(self, provider_id: UUID | None) -> Provider | None:
        if not provider_id:
            return None
        res = await self.db.execute(select(Provider).where(Provider.id == provider_id))
        return res.scalars().first()

    async def _get_appointment_details(self, appointment_id: UUID) -> dict:
        result = await self.db.execute(
            select(Appointment, Patient, Provider)
            .join(Patient, Appointment.patient_id == Patient.id)
            .join(Provider, Appointment.provider_id == Provider.id)
            .where(Appointment.id == appointment_id)
        )
        row = result.first()
        if not row:
            return {}
        appt, patient, provider = row
        return {
            "appointment_id": str(appt.id),
            "date": appt.scheduled_datetime.strftime("%A, %B %d, %Y"),
            "time": appt.scheduled_datetime.strftime("%I:%M %p"),
            "provider_name": provider.display_name or f"{provider.first_name} {provider.last_name}",
            "visit_type": appt.visit_type,
            "duration_minutes": appt.duration_minutes,
            "patient_name": f"{patient.first_name} {patient.last_name}",
            "location_type": appt.location_type,
            "status": appt.status,
        }

    def _generate_confirmation_number(self) -> str:
        letters = "".join(random.choices(string.ascii_uppercase, k=3))
        numbers = "".join(random.choices(string.digits, k=5))
        return f"{letters}-{numbers}"
