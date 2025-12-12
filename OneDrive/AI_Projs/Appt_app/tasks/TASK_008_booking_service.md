# TASK_008: Booking Service

**Status:** TODO  
**Estimated Time:** 2 hours  
**Dependencies:** TASK_007  
**Output Files:** src/app/services/booking.py

---

## Context

Create the service that handles the complete appointment booking process - creating patients, appointments, and leads from conversation data.

---

## Prompt

```
Create the booking service for 360 Receptionist.

REQUIREMENTS:
1. Create appointment from conversation data
2. Create or find patient record
3. Create lead record for tracking
4. Handle both new and existing patients
5. Validate slot availability before booking
6. Return confirmation details

INTERFACE:
```python
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID
from typing import Optional

@dataclass
class BookingRequest:
    practice_id: UUID
    session_id: str
    
    # Patient info
    patient_type: str  # "new" or "existing"
    first_name: str
    last_name: str
    phone: str
    email: Optional[str] = None
    date_of_birth: Optional[date] = None
    
    # For existing patients
    existing_patient_id: Optional[UUID] = None
    
    # Appointment info
    provider_id: UUID
    slot_datetime: datetime
    visit_type: str
    reason_for_visit: Optional[str] = None
    
    # Insurance
    insurance_carrier: Optional[str] = None
    insurance_plan_type: Optional[str] = None
    
    # Source
    source: str = "chat"  # "chat", "voice", "manual"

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
    def __init__(self, db_session, availability_service):
        self.db = db_session
        self.availability = availability_service
    
    async def create_booking(
        self, 
        request: BookingRequest
    ) -> BookingResult:
        """
        Complete booking process:
        1. Validate slot still available
        2. Find or create patient
        3. Create lead record
        4. Create appointment
        5. Link lead to appointment
        6. Return confirmation
        """
        pass
    
    async def cancel_booking(
        self,
        appointment_id: UUID,
        reason: str,
        cancelled_by: str = "patient"
    ) -> bool:
        """Cancel an existing appointment"""
        pass
    
    async def reschedule_booking(
        self,
        appointment_id: UUID,
        new_datetime: datetime,
        reason: Optional[str] = None
    ) -> BookingResult:
        """Reschedule to a new time"""
        pass
```

BOOKING FLOW:
```python
async def create_booking(self, request: BookingRequest) -> BookingResult:
    try:
        # Step 1: Validate slot
        slot_available = await self.availability.is_slot_available(
            request.provider_id,
            request.slot_datetime,
            self._get_duration(request.visit_type)
        )
        
        if not slot_available:
            return BookingResult(
                success=False,
                error_message="Sorry, that time slot is no longer available."
            )
        
        # Step 2: Find or create patient
        if request.patient_type == "existing" and request.existing_patient_id:
            patient = await self._get_patient(request.existing_patient_id)
        else:
            patient = await self._find_or_create_patient(request)
        
        if not patient:
            return BookingResult(
                success=False,
                error_message="Unable to create patient record."
            )
        
        # Step 3: Create lead record
        lead = await self._create_lead(request, patient.id)
        
        # Step 4: Create appointment
        appointment = await self._create_appointment(request, patient.id, lead.id)
        
        # Step 5: Update lead with appointment reference
        await self._update_lead_converted(lead.id, patient.id, appointment.id)
        
        # Step 6: Generate confirmation
        confirmation = self._generate_confirmation_number()
        
        # Step 7: Get appointment details for response
        details = await self._get_appointment_details(appointment.id)
        
        return BookingResult(
            success=True,
            appointment_id=appointment.id,
            patient_id=patient.id,
            lead_id=lead.id,
            confirmation_number=confirmation,
            appointment_details=details
        )
        
    except Exception as e:
        logger.error(f"Booking failed: {e}")
        return BookingResult(
            success=False,
            error_message="An error occurred while booking. Please try again."
        )
```

PATIENT LOOKUP/CREATE:
```python
async def _find_or_create_patient(
    self, 
    request: BookingRequest
) -> Patient:
    """
    Try to find existing patient by phone/email.
    If not found, create new patient record.
    """
    # Try to find by phone
    existing = await self.db.execute(
        select(Patient)
        .where(Patient.practice_id == request.practice_id)
        .where(
            or_(
                Patient.phone_mobile == request.phone,
                Patient.email == request.email
            )
        )
    )
    patient = existing.scalar_one_or_none()
    
    if patient:
        # Update any new info
        if request.email and not patient.email:
            patient.email = request.email
        await self.db.commit()
        return patient
    
    # Create new patient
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
        patient_status="active"
    )
    
    self.db.add(patient)
    await self.db.commit()
    await self.db.refresh(patient)
    
    return patient
```

LEAD CREATION:
```python
async def _create_lead(
    self, 
    request: BookingRequest,
    patient_id: UUID
) -> Lead:
    """Create lead record for tracking/analytics"""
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
        qualification_score=100
    )
    
    self.db.add(lead)
    await self.db.commit()
    await self.db.refresh(lead)
    
    return lead
```

APPOINTMENT CREATION:
```python
async def _create_appointment(
    self,
    request: BookingRequest,
    patient_id: UUID,
    lead_id: UUID
) -> Appointment:
    """Create the appointment record"""
    
    # Get visit type for duration
    visit_type = await self._get_visit_type(request.practice_id, request.visit_type)
    duration = visit_type.duration_minutes if visit_type else 30
    
    # Get provider for details
    provider = await self._get_provider(request.provider_id)
    
    appointment = Appointment(
        id=uuid4(),
        practice_id=request.practice_id,
        patient_id=patient_id,
        provider_id=request.provider_id,
        lead_id=lead_id,
        scheduled_datetime=request.slot_datetime,
        duration_minutes=duration,
        visit_type=request.visit_type,
        visit_type_id=visit_type.id if visit_type else None,
        reason_for_visit=request.reason_for_visit,
        status="scheduled",
        source=request.source,
        insurance_carrier=request.insurance_carrier,
        insurance_plan_type=request.insurance_plan_type,
        location_type="in_person"
    )
    
    self.db.add(appointment)
    await self.db.commit()
    await self.db.refresh(appointment)
    
    # Release any slot holds for this session
    await self.availability.release_slot(request.session_id)
    
    return appointment
```

CONFIRMATION NUMBER:
```python
def _generate_confirmation_number(self) -> str:
    """Generate readable confirmation number"""
    import random
    import string
    
    # Format: ABC-12345
    letters = ''.join(random.choices(string.ascii_uppercase, k=3))
    numbers = ''.join(random.choices(string.digits, k=5))
    
    return f"{letters}-{numbers}"
```

APPOINTMENT DETAILS FOR RESPONSE:
```python
async def _get_appointment_details(
    self, 
    appointment_id: UUID
) -> dict:
    """Get formatted appointment details for confirmation"""
    
    result = await self.db.execute(
        select(Appointment, Patient, Provider)
        .join(Patient, Appointment.patient_id == Patient.id)
        .join(Provider, Appointment.provider_id == Provider.id)
        .where(Appointment.id == appointment_id)
    )
    
    row = result.one()
    appt, patient, provider = row
    
    return {
        "appointment_id": str(appt.id),
        "date": appt.scheduled_datetime.strftime("%A, %B %d, %Y"),
        "time": appt.scheduled_datetime.strftime("%I:%M %p"),
        "provider_name": provider.display_name or f"Dr. {provider.last_name}",
        "visit_type": appt.visit_type,
        "duration_minutes": appt.duration_minutes,
        "patient_name": f"{patient.first_name} {patient.last_name}",
        "location_type": appt.location_type,
        "status": appt.status
    }
```

Create complete service with full error handling and logging.
```

---

## Verification Checklist

- [ ] Booking creates patient record
- [ ] Booking creates lead record
- [ ] Booking creates appointment
- [ ] Lead linked to appointment
- [ ] Confirmation number generated
- [ ] Slot availability checked before booking
- [ ] Duplicate patient detection works
- [ ] Cancel/reschedule functions work

---

## Test

```python
import asyncio
from datetime import datetime, timedelta
from app.services.booking import BookingService, BookingRequest
from app.services.availability import AvailabilityService
from app.database import async_session

async def test():
    async with async_session() as db:
        avail = AvailabilityService(db)
        booking = BookingService(db, avail)
        
        # Get an available slot first
        slots = await avail.get_available_slots(SlotQuery(...))
        
        request = BookingRequest(
            practice_id=PRACTICE_ID,
            session_id="test-123",
            patient_type="new",
            first_name="Test",
            last_name="Patient",
            phone="555-9999",
            provider_id=PROVIDER_ID,
            slot_datetime=slots[0].datetime,
            visit_type="new_patient_physical",
            source="chat"
        )
        
        result = await booking.create_booking(request)
        
        print(f"Success: {result.success}")
        print(f"Confirmation: {result.confirmation_number}")
        print(f"Details: {result.appointment_details}")

asyncio.run(test())
```

---

## Next Task

After completion, proceed to: **TASK_009: Insurance Service**
