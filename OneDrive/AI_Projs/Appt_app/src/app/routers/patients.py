from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models.appointment import Appointment
from ..models.patient import Patient

router = APIRouter(tags=["patients"])
templates = Jinja2Templates(directory="src/app/templates")


@router.get("/", summary="Patients endpoint stub")
async def list_patients(db: AsyncSession = Depends(get_db)) -> dict:
    return {"items": [], "message": "Patients endpoint stub"}


# Dashboard endpoints
@router.get("/dashboard/patients", response_class=HTMLResponse)
async def patients_page(request: Request, db: AsyncSession = Depends(get_db)):
    """Render patients page"""
    # Get total count
    count_result = await db.execute(select(func.count(Patient.id)))
    total_count = count_result.scalar()

    context = {
        "request": request,
        "total_count": total_count,
    }
    return templates.TemplateResponse("dashboard/patients.html", context)


@router.get("/dashboard/patients/list", response_class=HTMLResponse)
async def patients_list(
    request: Request,
    search: str | None = Query(None),
    sort: str = Query("name"),
    has_insurance: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """Get patients list"""
    query = select(Patient)

    # Search filter
    if search:
        query = query.where(
            (Patient.first_name.ilike(f"%{search}%"))
            | (Patient.last_name.ilike(f"%{search}%"))
            | (Patient.phone.ilike(f"%{search}%"))
            | (Patient.email.ilike(f"%{search}%"))
        )

    # Insurance filter
    if has_insurance == "yes":
        query = query.where(Patient.insurance_provider.isnot(None))
    elif has_insurance == "no":
        query = query.where(Patient.insurance_provider.is_(None))

    # Sorting
    if sort == "name":
        query = query.order_by(Patient.last_name, Patient.first_name)
    elif sort == "recent":
        query = query.order_by(Patient.created_at.desc())
    elif sort == "last_visit":
        # This would need a join with appointments - simplified for now
        query = query.order_by(Patient.created_at.desc())

    result = await db.execute(query)
    patients = result.scalars().all()

    context = {
        "request": request,
        "patients": patients,
    }
    return templates.TemplateResponse(
        "dashboard/components/patient_list.html", context
    )


@router.get("/dashboard/patients/search", response_class=HTMLResponse)
async def patients_search(
    request: Request,
    search: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """Quick search patients (returns list)"""
    return await patients_list(request, search=search, db=db)


@router.get("/dashboard/patients/{patient_id}/detail", response_class=HTMLResponse)
async def patient_detail(
    request: Request,
    patient_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get patient detail panel"""
    # Get patient
    result = await db.execute(select(Patient).where(Patient.id == patient_id))
    patient = result.scalar_one_or_none()

    if not patient:
        return HTMLResponse(content="<p>Patient not found</p>", status_code=404)

    # Get recent appointments
    appts_result = await db.execute(
        select(Appointment)
        .where(Appointment.patient_id == patient_id)
        .order_by(Appointment.scheduled_start.desc())
        .limit(10)
    )
    appointments = appts_result.scalars().all()

    context = {
        "request": request,
        "patient": patient,
        "appointments": appointments,
    }
    return templates.TemplateResponse(
        "dashboard/components/patient_detail.html", context
    )
