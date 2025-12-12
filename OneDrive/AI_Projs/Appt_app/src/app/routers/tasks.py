from datetime import date, datetime, time, timezone
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, Form, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models.appointment import Appointment
from ..models.communication import Task
from ..models.lead import Lead
from ..models.patient import Patient
from ..models.staff import Staff

router = APIRouter(tags=["tasks"])
templates = Jinja2Templates(directory="src/app/templates")


@router.get("/dashboard/tasks", response_class=HTMLResponse)
async def tasks_page(
    request: Request,
    practice_id: UUID | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    staff_members = (
        await db.execute(select(Staff).where(Staff.practice_id == practice_id) if practice_id else select(Staff))
    ).scalars().all()
    context = {
        "request": request,
        "practice_id": practice_id or "",
        "staff_members": staff_members,
    }
    return templates.TemplateResponse("dashboard/tasks.html", context)


@router.get("/dashboard/tasks/list", response_class=HTMLResponse)
async def tasks_list(
    request: Request,
    tab: str = Query("overdue"),
    practice_id: UUID | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    query = select(Task)
    if practice_id:
        query = query.where(Task.practice_id == practice_id)
    result = await db.execute(query)
    tasks = result.scalars().all()

    today = date.today()
    overdue = [t for t in tasks if t.status == "pending" and t.due_date and t.due_date < today]
    today_tasks = [t for t in tasks if t.status == "pending" and t.due_date == today]
    upcoming = [t for t in tasks if t.status == "pending" and (not t.due_date or t.due_date > today)]
    completed = [t for t in tasks if t.status == "completed"]

    assignees = {s.id: f"{s.first_name} {s.last_name}" for s in (await db.execute(select(Staff))).scalars().all()}

    # filter by tab
    view = {
        "overdue": overdue,
        "today": today_tasks,
        "upcoming": upcoming,
        "completed": completed,
        "all": overdue + today_tasks + upcoming + completed,
    }.get(tab, overdue)

    # if tab is specific, keep only that in list; else show grouped
    if tab in ["overdue", "today", "upcoming", "completed"]:
        if tab == "overdue":
            overdue_view, today_view, upcoming_view, completed_view = view, [], [], []
        elif tab == "today":
            overdue_view, today_view, upcoming_view, completed_view = [], view, [], []
        elif tab == "upcoming":
            overdue_view, today_view, upcoming_view, completed_view = [], [], view, []
        else:
            overdue_view, today_view, upcoming_view, completed_view = [], [], [], view
    else:
        overdue_view, today_view, upcoming_view, completed_view = overdue, today_tasks, upcoming, completed

    context = {
        "request": request,
        "today": today,
        "tasks_overdue": overdue_view,
        "tasks_today": today_view,
        "tasks_upcoming": upcoming_view,
        "tasks_completed": completed_view,
        "assignees": assignees,
    }
    return templates.TemplateResponse("dashboard/components/task_list.html", context)


@router.post("/dashboard/tasks", response_class=HTMLResponse)
async def create_task(
    request: Request,
    practice_id: UUID = Form(...),
    title: str = Form(...),
    description: str | None = Form(None),
    due_date: str = Form(...),
    due_time: str | None = Form(None),
    assigned_to: str | None = Form(None),
    lead_id: str | None = Form(None),
    patient_id: str | None = Form(None),
    appointment_id: str | None = Form(None),
    db: AsyncSession = Depends(get_db),
):
    try:
        due_date_obj = datetime.strptime(due_date, "%Y-%m-%d").date()
        due_time_obj = datetime.strptime(due_time, "%H:%M").time() if due_time else None
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid due date/time")

    assignee_uuid = UUID(assigned_to) if assigned_to else None

    task = Task(
        id=uuid4(),
        practice_id=practice_id,
        title=title,
        description=description,
        task_type="follow_up",
        due_date=due_date_obj,
        due_time=due_time_obj,
        due_datetime=datetime.combine(due_date_obj, due_time_obj or time(hour=9), tzinfo=timezone.utc),
        status="pending",
        assigned_to=assignee_uuid,
    )
    if lead_id:
        task.lead_id = UUID(lead_id)
    if patient_id:
        task.patient_id = UUID(patient_id)
    if appointment_id:
        task.appointment_id = UUID(appointment_id)

    db.add(task)
    await db.commit()
    return await tasks_list(request, tab="overdue", practice_id=practice_id, db=db)


@router.get("/dashboard/tasks/{task_id}", response_class=HTMLResponse)
async def task_detail(task_id: UUID, request: Request, db: AsyncSession = Depends(get_db)):
    task = (await db.execute(select(Task).where(Task.id == task_id))).scalars().first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    assignees = {s.id: f"{s.first_name} {s.last_name}" for s in (await db.execute(select(Staff))).scalars().all()}
    context = {"request": request, "task": task, "assignees": assignees, "today": date.today()}
    return templates.TemplateResponse("dashboard/components/task_row.html", context)


@router.post("/dashboard/tasks/{task_id}/complete", response_class=HTMLResponse)
async def complete_task(
    request: Request,
    task_id: UUID,
    notes: str | None = Form(None),
    db: AsyncSession = Depends(get_db),
):
    task = (await db.execute(select(Task).where(Task.id == task_id))).scalars().first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    task.status = "completed"
    task.completed_at = datetime.utcnow()
    if notes:
        metadata = task.metadata_ or {}
        metadata["completion_notes"] = notes
        task.metadata_ = metadata
    await db.commit()
    assignees = {s.id: f"{s.first_name} {s.last_name}" for s in (await db.execute(select(Staff))).scalars().all()}
    context = {"request": request, "task": task, "assignees": assignees, "today": date.today()}
    return templates.TemplateResponse("dashboard/components/task_row.html", context)


@router.post("/dashboard/tasks/{task_id}/cancel", response_class=HTMLResponse)
async def cancel_task(task_id: UUID, request: Request, db: AsyncSession = Depends(get_db)):
    task = (await db.execute(select(Task).where(Task.id == task_id))).scalars().first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    task.status = "cancelled"
    await db.commit()
    assignees = {s.id: f"{s.first_name} {s.last_name}" for s in (await db.execute(select(Staff))).scalars().all()}
    context = {"request": request, "task": task, "assignees": assignees, "today": date.today()}
    return templates.TemplateResponse("dashboard/components/task_row.html", context)


@router.delete("/dashboard/tasks/{task_id}", response_class=HTMLResponse)
async def delete_task(task_id: UUID, db: AsyncSession = Depends(get_db)):
    task = (await db.execute(select(Task).where(Task.id == task_id))).scalars().first()
    if task:
        await db.delete(task)
        await db.commit()
    return HTMLResponse(content="")
