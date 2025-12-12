from __future__ import annotations

from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Task


async def create_auto_task(
    db: AsyncSession,
    practice_id: UUID,
    trigger: str,
    entity_type: str,
    entity_id: UUID,
    entity_name: str,
) -> Task:
    """
    Create an auto-generated task for follow-ups.
    trigger: 'lead_follow_up', 'no_show', 'new_lead_timeout'
    entity_type: 'lead', 'patient', 'appointment'
    """
    title_map = {
        "lead_follow_up": f"Follow up with {entity_name}",
        "no_show": f"Contact no-show: {entity_name}",
        "new_lead_timeout": f"Respond to new lead: {entity_name}",
    }
    due_hours = {
        "lead_follow_up": 24,
        "no_show": 0,
        "new_lead_timeout": 4,
    }
    now = datetime.now(timezone.utc)
    due_dt = now + timedelta(hours=due_hours.get(trigger, 24))

    task = Task(
        id=uuid4(),
        practice_id=practice_id,
        title=title_map.get(trigger, f"Follow up: {entity_name}"),
        description=None,
        task_type="follow_up",
        due_date=due_dt.date(),
        due_time=due_dt.time(),
        due_datetime=due_dt,
        status="pending",
        auto_generated=True,
        trigger_event=trigger,
    )

    if entity_type == "lead":
        task.lead_id = entity_id
    elif entity_type == "patient":
        task.patient_id = entity_id
    elif entity_type == "appointment":
        task.appointment_id = entity_id

    db.add(task)
    await db.commit()
    await db.refresh(task)
    return task
