from datetime import date, datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models.appointment import Appointment
from ..models.patient import Patient
from ..models.practice import VisitType
from ..models.provider import Provider

router = APIRouter(tags=["appointments"])
templates = Jinja2Templates(directory="src/app/templates")


@router.get("/", summary="Appointments endpoint stub")
async def list_appointments(db: AsyncSession = Depends(get_db)) -> dict:
    return {"items": [], "message": "Appointments endpoint stub"}


# Dashboard endpoints
@router.get("/dashboard/appointments", response_class=HTMLResponse)
async def appointments_page(request: Request, db: AsyncSession = Depends(get_db)):
    """Render appointments page"""
    providers = (await db.execute(select(Provider))).scalars().all()
    visit_types = (await db.execute(select(VisitType))).scalars().all()

    context = {
        "request": request,
        "providers": providers,
        "visit_types": visit_types,
        "selected_date": date.today().isoformat(),
    }
    return templates.TemplateResponse("dashboard/appointments.html", context)


@router.get("/dashboard/appointments/list", response_class=HTMLResponse)
async def appointments_list(
    request: Request,
    selected_date: date = Query(default_factory=date.today),
    status: str | None = Query(None),
    provider_id: UUID | None = Query(None),
    visit_type_id: UUID | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """Get filtered appointments list"""
    query = select(Appointment).where(
        Appointment.scheduled_start
        >= datetime.combine(selected_date, datetime.min.time()),
        Appointment.scheduled_start
        < datetime.combine(selected_date, datetime.max.time()),
    )

    if status:
        query = query.where(Appointment.status == status)
    if provider_id:
        query = query.where(Appointment.provider_id == provider_id)
    if visit_type_id:
        query = query.where(Appointment.visit_type_id == visit_type_id)

    query = query.order_by(Appointment.scheduled_start)
    result = await db.execute(query)
    appointments = result.scalars().all()

    context = {"request": request, "appointments": appointments}

    if not appointments:
        return templates.TemplateResponse(
            "dashboard/components/empty_appointments.html", context
        )

    return templates.TemplateResponse(
        "dashboard/components/appointment_list.html", context
    )


@router.post("/dashboard/appointments/{appointment_id}/checkin", response_class=HTMLResponse)
async def checkin_appointment(
    request: Request, appointment_id: UUID, db: AsyncSession = Depends(get_db)
):
    """Check in a patient"""
    result = await db.execute(select(Appointment).where(Appointment.id == appointment_id))
    appointment = result.scalar_one_or_none()

    if appointment:
        appointment.status = "checked_in"
        await db.commit()
        await db.refresh(appointment)

    context = {"request": request, "appointment": appointment}
    return templates.TemplateResponse(
        "dashboard/components/appointment_card.html", context
    )


@router.post("/dashboard/appointments/{appointment_id}/cancel", response_class=HTMLResponse)
async def cancel_appointment(
    request: Request, appointment_id: UUID, db: AsyncSession = Depends(get_db)
):
    """Cancel an appointment"""
    result = await db.execute(select(Appointment).where(Appointment.id == appointment_id))
    appointment = result.scalar_one_or_none()

    if appointment:
        appointment.status = "cancelled"
        await db.commit()
        await db.refresh(appointment)

    context = {"request": request, "appointment": appointment}
    return templates.TemplateResponse(
        "dashboard/components/appointment_card.html", context
    )
