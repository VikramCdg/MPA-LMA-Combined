from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models.lead import Lead
from ..models.staff import Staff

router = APIRouter(tags=["leads"])
templates = Jinja2Templates(directory="src/app/templates")


@router.get("/", summary="Leads endpoint stub")
async def list_leads(db: AsyncSession = Depends(get_db)) -> dict:
    return {"items": [], "message": "Leads endpoint stub"}


# Dashboard endpoints
@router.get("/dashboard/leads", response_class=HTMLResponse)
async def leads_page(request: Request, db: AsyncSession = Depends(get_db)):
    """Render leads page"""
    staff_members = (await db.execute(select(Staff).where(Staff.is_active == True))).scalars().all()

    context = {
        "request": request,
        "staff_members": staff_members,
    }
    return templates.TemplateResponse("dashboard/leads.html", context)


@router.get("/dashboard/leads/kanban", response_class=HTMLResponse)
async def leads_kanban(
    request: Request,
    search: str | None = Query(None),
    source: str | None = Query(None),
    assigned_to: UUID | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """Get leads in kanban view"""
    query = select(Lead)

    if search:
        query = query.where(
            (Lead.first_name.ilike(f"%{search}%"))
            | (Lead.last_name.ilike(f"%{search}%"))
            | (Lead.email.ilike(f"%{search}%"))
        )
    if source:
        query = query.where(Lead.source == source)
    if assigned_to:
        query = query.where(Lead.assigned_to_id == assigned_to)

    result = await db.execute(query)
    leads = result.scalars().all()

    # Group by pipeline stage
    leads_by_stage = {
        "new": [],
        "contact_attempted": [],
        "follow_up_needed": [],
        "qualified": [],
        "converted": [],
    }

    for lead in leads:
        stage = lead.pipeline_stage or "new"
        if stage in leads_by_stage:
            leads_by_stage[stage].append(lead)

    context = {
        "request": request,
        "leads_by_stage": leads_by_stage,
    }
    return templates.TemplateResponse("dashboard/leads_kanban.html", context)


@router.get("/dashboard/leads/list", response_class=HTMLResponse)
async def leads_list(
    request: Request,
    search: str | None = Query(None),
    source: str | None = Query(None),
    assigned_to: UUID | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """Get leads in list view"""
    query = select(Lead)

    if search:
        query = query.where(
            (Lead.first_name.ilike(f"%{search}%"))
            | (Lead.last_name.ilike(f"%{search}%"))
            | (Lead.email.ilike(f"%{search}%"))
        )
    if source:
        query = query.where(Lead.source == source)
    if assigned_to:
        query = query.where(Lead.assigned_to_id == assigned_to)

    query = query.order_by(Lead.created_at.desc())
    result = await db.execute(query)
    leads = result.scalars().all()

    context = {
        "request": request,
        "leads": leads,
    }
    return templates.TemplateResponse("dashboard/leads_list.html", context)


@router.post("/dashboard/leads/{lead_id}/stage/{new_stage}", response_class=HTMLResponse)
async def update_lead_stage(
    request: Request,
    lead_id: UUID,
    new_stage: str,
    db: AsyncSession = Depends(get_db),
):
    """Update lead pipeline stage (drag-and-drop)"""
    result = await db.execute(select(Lead).where(Lead.id == lead_id))
    lead = result.scalar_one_or_none()

    if lead:
        lead.pipeline_stage = new_stage
        await db.commit()

    # Return updated kanban view
    return await leads_kanban(request, db=db)


@router.post("/dashboard/leads/{lead_id}/convert", response_class=HTMLResponse)
async def convert_lead(
    request: Request,
    lead_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """Convert lead to patient"""
    # Import here to avoid circular dependency
    from ..models.patient import Patient

    result = await db.execute(select(Lead).where(Lead.id == lead_id))
    lead = result.scalar_one_or_none()

    if lead:
        # Create patient from lead
        patient = Patient(
            first_name=lead.first_name,
            last_name=lead.last_name,
            email=lead.email,
            phone=lead.phone,
            date_of_birth=lead.date_of_birth,
            practice_id=lead.practice_id,
        )
        db.add(patient)

        # Update lead status
        lead.pipeline_stage = "converted"
        lead.converted_to_patient_id = patient.id

        await db.commit()

    # Return updated kanban view
    return await leads_kanban(request, db=db)
