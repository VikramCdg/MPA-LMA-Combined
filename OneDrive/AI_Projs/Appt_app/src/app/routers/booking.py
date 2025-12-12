from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Form, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models.appointment import Appointment
from ..models.patient import Patient
from ..models.practice import Practice, VisitType
from ..models.provider import Provider
from ..services.availability import AvailabilityService, SlotQuery, format_slots_for_ui
from ..services.booking import BookingRequest, BookingService

router = APIRouter(tags=["booking"])
templates = Jinja2Templates(directory="src/app/templates")


@router.get("/dashboard/booking/new", response_class=HTMLResponse)
async def booking_page(request: Request, db: AsyncSession = Depends(get_db)):
    """Manual booking page - Step 1"""
    return templates.TemplateResponse("dashboard/booking.html", {"request": request})


@router.get("/dashboard/booking/search-patient", response_class=HTMLResponse)
async def search_patient(
    request: Request,
    patient_search: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """Search for existing patients"""
    query = select(Patient).where(
        (Patient.first_name.ilike(f"%{patient_search}%"))
        | (Patient.last_name.ilike(f"%{patient_search}%"))
        | (Patient.phone.ilike(f"%{patient_search}%"))
        | (Patient.email.ilike(f"%{patient_search}%"))
    ).limit(5)

    result = await db.execute(query)
    patients = result.scalars().all()

    html = ""
    for patient in patients:
        dob_str = patient.date_of_birth.isoformat() if patient.date_of_birth else ""
        html += f"""
        <div onclick="selectPatient('{patient.id}', '{patient.first_name}', '{patient.last_name}',
                                    '{patient.phone}', '{patient.email or ""}', '{dob_str}')"
             class="p-3 border-2 border-calm-200 rounded-xl hover:border-medical-500 cursor-pointer transition-colors">
            <p class="font-semibold text-calm-800">{patient.first_name} {patient.last_name}</p>
            <p class="text-sm text-calm-600">{patient.phone} • {patient.email or "No email"}</p>
        </div>
        """

    return HTMLResponse(content=html)


@router.post("/dashboard/booking/step/visit-type", response_class=HTMLResponse)
async def step_visit_type(
    request: Request,
    first_name: str = Form(...),
    last_name: str = Form(...),
    phone: str = Form(...),
    email: str = Form(None),
    dob: str = Form(None),
    patient_id: str = Form(None),
    db: AsyncSession = Depends(get_db),
):
    """Step 2: Visit type selection"""
    # Get visit types
    visit_types = (await db.execute(select(VisitType))).scalars().all()

    patient_name = f"{first_name} {last_name}"

    context = {
        "request": request,
        "patient_id": patient_id or "",
        "patient_name": patient_name,
        "patient_phone": phone,
        "visit_types": visit_types,
    }
    return templates.TemplateResponse(
        "dashboard/components/booking_step_visit_type.html", context
    )


@router.post("/dashboard/booking/step/select-time", response_class=HTMLResponse)
async def step_select_time(
    request: Request,
    patient_id: UUID = Form(...),
    visit_type: UUID = Form(...),
    reason: str = Form(None),
    db: AsyncSession = Depends(get_db),
):
    """Step 3: Time slot selection"""
    # Get visit type details
    vt_result = await db.execute(select(VisitType).where(VisitType.id == visit_type))
    visit_type_obj = vt_result.scalar_one()

    # Get patient
    patient_result = await db.execute(select(Patient).where(Patient.id == patient_id))
    patient = patient_result.scalar_one()

    # Get available slots
    availability = AvailabilityService(db)
    raw_slots = await availability.get_available_slots(
        SlotQuery(
            practice_id=patient.practice_id, visit_type=visit_type, days_ahead=14
        )
    )
    slots = format_slots_for_ui(raw_slots)

    context = {
        "request": request,
        "patient_id": patient_id,
        "patient_name": f"{patient.first_name} {patient.last_name}",
        "visit_type_id": visit_type,
        "visit_type_name": visit_type_obj.name,
        "visit_type_duration": visit_type_obj.duration_minutes,
        "reason": reason or "",
        "slots": slots,
    }
    return templates.TemplateResponse(
        "dashboard/components/booking_step_time.html", context
    )


@router.post("/dashboard/booking/step/confirm", response_class=HTMLResponse)
async def step_confirm(
    request: Request,
    patient_id: UUID = Form(...),
    visit_type: UUID = Form(...),
    reason: str = Form(None),
    slot_datetime: str = Form(...),
    db: AsyncSession = Depends(get_db),
):
    """Step 4: Confirmation"""
    # Get patient
    patient_result = await db.execute(select(Patient).where(Patient.id == patient_id))
    patient = patient_result.scalar_one()

    # Get visit type
    vt_result = await db.execute(select(VisitType).where(VisitType.id == visit_type))
    visit_type_obj = vt_result.scalar_one()

    # Parse slot datetime
    slot_dt = datetime.fromisoformat(slot_datetime)

    # Get provider (simplified - just pick first)
    provider_result = await db.execute(select(Provider).limit(1))
    provider = provider_result.scalar_one()

    # Format datetime for display
    formatted_datetime = slot_dt.strftime("%A, %B %d, %Y at %I:%M %p")

    context = {
        "request": request,
        "patient_id": patient_id,
        "patient_name": f"{patient.first_name} {patient.last_name}",
        "patient_phone": patient.phone,
        "patient_email": patient.email,
        "visit_type_id": visit_type,
        "visit_type_name": visit_type_obj.name,
        "visit_type_duration": visit_type_obj.duration_minutes,
        "reason": reason or "",
        "slot_datetime": slot_datetime,
        "formatted_datetime": formatted_datetime,
        "provider_name": provider.name,
    }
    return templates.TemplateResponse(
        "dashboard/components/booking_step_confirm.html", context
    )


@router.post("/dashboard/booking/complete", response_class=HTMLResponse)
async def complete_booking(
    request: Request,
    patient_id: UUID = Form(...),
    visit_type: UUID = Form(...),
    reason: str = Form(None),
    slot_datetime: str = Form(...),
    db: AsyncSession = Depends(get_db),
):
    """Complete the booking"""
    # Get patient
    patient_result = await db.execute(select(Patient).where(Patient.id == patient_id))
    patient = patient_result.scalar_one()

    # Get visit type
    vt_result = await db.execute(select(VisitType).where(VisitType.id == visit_type))
    visit_type_obj = vt_result.scalar_one()

    # Parse slot datetime
    slot_dt = datetime.fromisoformat(slot_datetime)

    # Get provider (simplified)
    provider_result = await db.execute(select(Provider).limit(1))
    provider = provider_result.scalar_one()

    # Create appointment using BookingService
    booking_service = BookingService(db)
    booking_request = BookingRequest(
        practice_id=patient.practice_id,
        first_name=patient.first_name,
        last_name=patient.last_name,
        email=patient.email,
        phone=patient.phone,
        date_of_birth=patient.date_of_birth,
        visit_type_id=visit_type,
        provider_id=provider.id,
        slot_start=slot_dt,
        notes=reason,
        patient_id=patient_id,
    )

    result = await booking_service.book(booking_request)

    # Format datetime for display
    formatted_datetime = slot_dt.strftime("%A, %B %d, %Y at %I:%M %p")

    context = {
        "request": request,
        "patient_name": f"{patient.first_name} {patient.last_name}",
        "formatted_datetime": formatted_datetime,
        "visit_type_name": visit_type_obj.name,
    }
    return templates.TemplateResponse(
        "dashboard/components/booking_success.html", context
    )
