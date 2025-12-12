# TASK_002: Database Setup (SQLAlchemy Models)

**Status:** TODO  
**Estimated Time:** 3 hours  
**Dependencies:** TASK_001  
**Output Files:** src/app/models/*.py

---

## Context

Create SQLAlchemy models for all 16 tables defined in docs/SCHEMA.md. Models must work with both SQLite (demo) and PostgreSQL (production).

---

## Prompt

```
Create SQLAlchemy async models for 360 Receptionist based on this schema. 

IMPORTANT REQUIREMENTS:
1. Use SQLAlchemy 2.0+ async patterns
2. All models inherit from a common Base
3. Use UUID primary keys (with fallback for SQLite)
4. Include relationships between models
5. JSONB fields should use JSON type (works for both SQLite and PostgreSQL)
6. Include __repr__ for debugging
7. Add created_at, updated_at with auto-update

FILE STRUCTURE:
```
src/app/models/
├── __init__.py          # Export all models
├── base.py              # Base class, common mixins
├── practice.py          # Practice, InsuranceCarrier, VisitType, FAQ
├── provider.py          # Provider
├── patient.py           # Patient
├── lead.py              # Lead
├── appointment.py       # Appointment, AvailabilityTemplate, AvailabilityOverride
├── communication.py     # CommunicationLog, Task
├── staff.py             # Staff
├── session.py           # ConversationSession
├── integration.py       # CalendarIntegration
└── audit.py             # AuditLog
```

BASE.PY should include:
- DeclarativeBase
- TimestampMixin (created_at, updated_at)
- UUID primary key helper that works with SQLite

MODELS TO CREATE (reference docs/SCHEMA.md for all fields):

1. Practice - business config with JSONB settings
2. Provider - doctors with NPI, specialties
3. Patient - demographics, insurance, EHR mapping
4. Lead - pipeline tracking, qualification
5. Appointment - bookings with status workflow
6. VisitType - appointment type config
7. InsuranceCarrier - accepted insurance
8. AvailabilityTemplate - recurring schedules
9. AvailabilityOverride - schedule exceptions
10. CommunicationLog - all touchpoints
11. Task - follow-up actions
12. Staff - dashboard users
13. FAQ - knowledge base
14. ConversationSession - chat/voice state
15. CalendarIntegration - external calendars
16. AuditLog - change tracking

KEY RELATIONSHIPS:
- Practice has many: Provider, Patient, Lead, Appointment, Staff
- Provider belongs to Practice, has many Appointments
- Patient belongs to Practice, has many Appointments
- Lead belongs to Practice, may convert to Patient/Appointment
- Appointment belongs to Patient, Provider, Practice

ENUMS TO CREATE (as Python Enum + SQLAlchemy compatible):
- BusinessMode: healthcare, lead_capture, hybrid
- LeadStatus: new, contacted, follow_up, qualified, not_qualified, converted, lost
- PipelineStage: new, contact_attempted, follow_up_needed, qualified, sent_to_crm, converted, discarded
- AppointmentStatus: scheduled, confirmed, reminder_sent, checked_in, in_progress, completed, no_show, cancelled, rescheduled
- InsuranceFitStatus: accepted, not_accepted, unclear, pending
- Urgency: emergency, urgent, routine
- Source: chat, voice, manual, web_form, import, referral

Provide complete model code for all files. Each model should have:
- All fields from SCHEMA.md
- Proper SQLAlchemy types
- Relationships with back_populates
- Indexes for common queries
- __repr__ method
```

---

## Schema Reference

See `docs/SCHEMA.md` for complete field definitions. Key tables:

**Lead Table Fields:**
- id, practice_id, session_id, source, source_detail
- first_name, last_name, phone, email
- patient_type, request_type, visit_type_requested, reason_for_visit
- urgency, insurance_carrier, insurance_fit_status
- qualification_status, qualification_score, pipeline_stage
- next_action, next_action_due, assigned_to
- conversation_transcript (JSONB)
- converted_to_patient_id, converted_to_appointment_id
- All audit fields

**Appointment Table Fields:**
- id, practice_id, patient_id, provider_id, lead_id
- scheduled_datetime, duration_minutes, location_type
- visit_type, reason_for_visit
- status, confirmation_status
- checked_in_at, completed_at, cancelled_at
- reminder flags, insurance fields
- EHR mapping fields
- All audit fields

---

## Verification Checklist

- [ ] All 16 models created
- [ ] Models import without errors: `from app.models import *`
- [ ] Relationships defined correctly
- [ ] Enums work properly
- [ ] `create_tables()` creates all tables in SQLite
- [ ] No SQLAlchemy warnings

---

## Test Command

```python
# In Python shell after starting app
from app.database import engine, create_tables
from app.models import Lead, Appointment, Patient, Practice
import asyncio

asyncio.run(create_tables())
# Check data/360receptionist.db has all tables
```

---

## Next Task

After completion, proceed to: **TASK_003: Configuration Management**
