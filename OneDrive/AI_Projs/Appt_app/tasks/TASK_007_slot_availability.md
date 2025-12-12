# TASK_007: Slot Availability Service

**Status:** TODO  
**Estimated Time:** 2 hours  
**Dependencies:** TASK_002, TASK_004  
**Output Files:** src/app/services/availability.py

---

## Context

Create the service that calculates available appointment slots based on provider schedules, existing appointments, and booking rules.

---

## Prompt

```
Create the slot availability service for 360 Receptionist.

REQUIREMENTS:
1. Generate available slots from availability templates
2. Subtract existing appointments
3. Apply booking rules (lead time, same-day cutoff)
4. Support multiple visit types with different durations
5. Return slots in a format ready for UI display

INTERFACE:
```python
from datetime import date, datetime, time
from uuid import UUID
from dataclasses import dataclass

@dataclass
class AvailableSlot:
    datetime: datetime
    provider_id: UUID
    provider_name: str
    duration_minutes: int
    location_type: str  # "in_person" or "telehealth"
    
@dataclass
class SlotQuery:
    practice_id: UUID
    provider_id: UUID | None = None  # None = any provider
    visit_type: str | None = None
    start_date: date | None = None   # Default: today
    end_date: date | None = None     # Default: start + 14 days
    patient_type: str = "new"        # "new" or "existing"

class AvailabilityService:
    def __init__(self, db_session):
        self.db = db_session
    
    async def get_available_slots(
        self, 
        query: SlotQuery
    ) -> list[AvailableSlot]:
        """
        Get available appointment slots based on query criteria.
        
        Steps:
        1. Load availability templates for date range
        2. Generate all possible slots from templates
        3. Load existing appointments in date range
        4. Subtract booked slots
        5. Apply booking rules
        6. Return sorted list
        """
        pass
    
    async def is_slot_available(
        self,
        provider_id: UUID,
        slot_datetime: datetime,
        duration_minutes: int
    ) -> bool:
        """Check if a specific slot is still available"""
        pass
    
    async def hold_slot(
        self,
        provider_id: UUID,
        slot_datetime: datetime,
        duration_minutes: int,
        session_id: str,
        hold_minutes: int = 10
    ) -> bool:
        """
        Temporarily hold a slot during booking process.
        Prevents double-booking race conditions.
        """
        pass
    
    async def release_slot(self, session_id: str):
        """Release any held slots for a session"""
        pass
```

SLOT GENERATION LOGIC:
```python
def generate_slots_from_template(
    template: AvailabilityTemplate,
    target_date: date,
    slot_duration: int
) -> list[datetime]:
    """
    Generate slot times from a template for a specific date.
    
    Example:
    Template: Monday 8:00-12:00, 13:00-17:00
    Duration: 30 min
    
    Returns: [8:00, 8:30, 9:00, ..., 11:30, 13:00, 13:30, ..., 16:30]
    """
    slots = []
    
    # Morning block
    current = datetime.combine(target_date, template.start_time)
    end = datetime.combine(target_date, template.end_time)
    
    while current + timedelta(minutes=slot_duration) <= end:
        slots.append(current)
        current += timedelta(minutes=slot_duration)
    
    return slots
```

BOOKING RULES TO APPLY:
```python
class BookingRules:
    def __init__(self, practice_settings: dict):
        self.settings = practice_settings
    
    def filter_slots(
        self, 
        slots: list[datetime], 
        visit_type: VisitType,
        patient_type: str
    ) -> list[datetime]:
        """
        Apply booking rules to filter slots.
        
        Rules:
        1. Minimum lead time (e.g., 2 hours from now)
        2. Same-day cutoff (e.g., no same-day after 3pm)
        3. Max advance booking (e.g., 90 days out)
        4. Visit type restrictions (new patient slots, etc.)
        5. Provider-specific rules
        """
        now = datetime.now()
        filtered = []
        
        for slot in slots:
            # Rule 1: Minimum lead time
            lead_time = self.settings.get("booking_lead_time_hours", 2)
            if slot < now + timedelta(hours=lead_time):
                continue
            
            # Rule 2: Same-day cutoff
            if slot.date() == now.date():
                if not self.settings.get("allow_same_day_booking", True):
                    continue
                cutoff = time(15, 0)  # 3 PM
                if now.time() > cutoff:
                    continue
            
            # Rule 3: Max advance
            max_days = visit_type.advance_booking_days_max or 90
            if slot.date() > now.date() + timedelta(days=max_days):
                continue
            
            # Rule 4: Patient type
            if patient_type == "new" and not visit_type.available_for_new_patients:
                continue
            if patient_type == "existing" and not visit_type.available_for_existing_patients:
                continue
            
            filtered.append(slot)
        
        return filtered
```

CONFLICT DETECTION:
```python
async def get_booked_slots(
    self,
    provider_id: UUID,
    start_date: date,
    end_date: date
) -> list[tuple[datetime, datetime]]:
    """
    Get all booked time ranges for a provider.
    Returns list of (start, end) tuples.
    """
    appointments = await self.db.execute(
        select(Appointment)
        .where(Appointment.provider_id == provider_id)
        .where(Appointment.status.not_in(["cancelled", "rescheduled"]))
        .where(func.date(Appointment.scheduled_datetime) >= start_date)
        .where(func.date(Appointment.scheduled_datetime) <= end_date)
    )
    
    return [
        (appt.scheduled_datetime, 
         appt.scheduled_datetime + timedelta(minutes=appt.duration_minutes))
        for appt in appointments.scalars()
    ]

def slot_conflicts(
    slot_start: datetime,
    slot_duration: int,
    booked_ranges: list[tuple[datetime, datetime]]
) -> bool:
    """Check if a slot overlaps with any booked range"""
    slot_end = slot_start + timedelta(minutes=slot_duration)
    
    for booked_start, booked_end in booked_ranges:
        # Check for any overlap
        if slot_start < booked_end and slot_end > booked_start:
            return True
    
    return False
```

SLOT HOLD TABLE (add to models if not exists):
```python
class SlotHold(Base):
    __tablename__ = "slot_hold"
    
    id = Column(UUID, primary_key=True)
    provider_id = Column(UUID, ForeignKey("provider.id"))
    slot_datetime = Column(DateTime(timezone=True))
    duration_minutes = Column(Integer)
    session_id = Column(String(100))
    expires_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), default=func.now())
```

OUTPUT FORMAT FOR UI:
```python
def format_slots_for_ui(
    slots: list[AvailableSlot]
) -> list[dict]:
    """
    Format slots for chat UI display.
    Groups by date for easier selection.
    """
    grouped = {}
    for slot in slots:
        date_key = slot.datetime.strftime("%Y-%m-%d")
        if date_key not in grouped:
            grouped[date_key] = {
                "date": slot.datetime.strftime("%A, %B %d"),
                "date_iso": date_key,
                "slots": []
            }
        grouped[date_key]["slots"].append({
            "time": slot.datetime.strftime("%I:%M %p"),
            "datetime_iso": slot.datetime.isoformat(),
            "provider_id": str(slot.provider_id),
            "provider_name": slot.provider_name,
            "duration": slot.duration_minutes
        })
    
    return list(grouped.values())
```

Create complete, working service with:
- Proper async/await
- Efficient database queries
- Clear separation of concerns
- Error handling
- Logging
```

---

## Verification Checklist

- [ ] Service loads availability templates
- [ ] Generates slots correctly from templates
- [ ] Excludes booked appointments
- [ ] Applies booking rules
- [ ] Slot hold prevents double-booking
- [ ] Returns properly formatted output

---

## Test

```python
import asyncio
from datetime import date
from uuid import UUID
from app.services.availability import AvailabilityService, SlotQuery
from app.database import async_session

async def test():
    async with async_session() as db:
        service = AvailabilityService(db)
        
        # Get practice and provider IDs from seed data
        query = SlotQuery(
            practice_id=PRACTICE_ID,
            provider_id=PROVIDER_ID,
            visit_type="new_patient_physical",
            patient_type="new"
        )
        
        slots = await service.get_available_slots(query)
        print(f"Found {len(slots)} available slots")
        
        for slot in slots[:5]:
            print(f"  {slot.datetime} - {slot.provider_name}")

asyncio.run(test())
```

---

## Next Task

After completion, proceed to: **TASK_008: Booking Service**
