# TASK_003: Pydantic Schemas

**Status:** TODO  
**Estimated Time:** 2 hours  
**Dependencies:** TASK_002  
**Output Files:** src/app/schemas/*.py

---

## Context

Create Pydantic v2 schemas for API request/response validation. Schemas should mirror SQLAlchemy models but with Create, Read, Update variants.

---

## Prompt

```
Create Pydantic v2 schemas for 360 Receptionist API.

REQUIREMENTS:
1. Use Pydantic v2 syntax (model_config, Field)
2. Create Base, Create, Read, Update variants where needed
3. Use proper type hints (UUID, datetime, Optional)
4. Include validators where appropriate
5. Support JSON serialization of complex types

FILE STRUCTURE:
```
src/app/schemas/
├── __init__.py          # Export all schemas
├── common.py            # Shared types, pagination
├── practice.py
├── provider.py
├── patient.py
├── lead.py
├── appointment.py
├── visit_type.py
├── insurance.py
├── availability.py
├── communication.py
├── task.py
├── staff.py
├── session.py
└── chat.py              # Chat-specific request/response
```

COMMON.PY:
```python
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from uuid import UUID
from typing import Optional, Generic, TypeVar

class BaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class TimestampMixin(BaseModel):
    created_at: datetime
    updated_at: datetime

# Pagination
class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    page_size: int
    pages: int
```

LEAD SCHEMAS (lead.py):
```python
class LeadBase(BaseSchema):
    source: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    patient_type: Optional[str] = None
    request_type: Optional[str] = None
    reason_for_visit: Optional[str] = None
    urgency: str = "routine"

class LeadCreate(LeadBase):
    practice_id: UUID
    session_id: Optional[str] = None

class LeadUpdate(BaseSchema):
    qualification_status: Optional[str] = None
    pipeline_stage: Optional[str] = None
    next_action: Optional[str] = None
    next_action_due: Optional[datetime] = None
    assigned_to: Optional[UUID] = None
    # ... other updatable fields

class LeadRead(LeadBase, TimestampMixin):
    id: UUID
    practice_id: UUID
    qualification_status: str
    pipeline_stage: str
    qualification_score: Optional[int] = None
    # Include all read fields

class LeadDetail(LeadRead):
    conversation_transcript: Optional[list[dict]] = None
    # Include relationships if needed
```

APPOINTMENT SCHEMAS (appointment.py):
```python
class AppointmentBase(BaseSchema):
    patient_id: UUID
    provider_id: UUID
    scheduled_datetime: datetime
    duration_minutes: int = 30
    visit_type: str
    reason_for_visit: Optional[str] = None
    location_type: str = "in_person"

class AppointmentCreate(AppointmentBase):
    practice_id: UUID
    lead_id: Optional[UUID] = None
    source: str = "manual"

class AppointmentUpdate(BaseSchema):
    status: Optional[str] = None
    scheduled_datetime: Optional[datetime] = None
    cancellation_reason: Optional[str] = None

class AppointmentRead(AppointmentBase, TimestampMixin):
    id: UUID
    practice_id: UUID
    status: str
    # All read fields
```

CHAT SCHEMAS (chat.py):
```python
class ChatStartRequest(BaseSchema):
    practice_id: UUID
    channel: str = "chat"

class ChatStartResponse(BaseSchema):
    session_id: str
    state: str
    message: str
    options: Optional[list[dict]] = None
    input_fields: Optional[list[dict]] = None

class ChatMessageRequest(BaseSchema):
    session_id: str
    user_input: str

class ChatMessageResponse(BaseSchema):
    state: str
    message: str
    state_type: str
    options: Optional[list[dict]] = None
    input_fields: Optional[list[dict]] = None
    slots: Optional[list[dict]] = None
    is_terminal: bool = False
    handoff_queue: Optional[str] = None
```

Create complete schemas for all entities. Include:
- Proper Optional typing
- Default values where appropriate
- Validators for email, phone formats
- Enum validation matching SQLAlchemy enums
```

---

## Verification Checklist

- [ ] All schemas import without errors
- [ ] Schemas validate test data correctly
- [ ] from_attributes works with SQLAlchemy models
- [ ] JSON serialization works for all types
- [ ] Enums match model definitions

---

## Test Command

```python
from app.schemas import LeadCreate, AppointmentCreate
from uuid import uuid4
from datetime import datetime

# Test Lead
lead = LeadCreate(
    practice_id=uuid4(),
    source="chat",
    first_name="John",
    phone="555-1234"
)
print(lead.model_dump())

# Test Appointment
appt = AppointmentCreate(
    practice_id=uuid4(),
    patient_id=uuid4(),
    provider_id=uuid4(),
    scheduled_datetime=datetime.now(),
    visit_type="new_patient"
)
print(appt.model_dump())
```

---

## Next Task

After completion, proceed to: **TASK_004: Seed Data Script**
