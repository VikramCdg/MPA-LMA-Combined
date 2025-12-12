# TASK_004: Seed Data Script

**Status:** TODO  
**Estimated Time:** 2 hours  
**Dependencies:** TASK_002, TASK_003  
**Output Files:** src/app/seed.py, configs/demo_data/seed.json

---

## Context

Create demo data for testing and demonstrations. Data should represent a realistic medical practice with patients, leads, and appointments.

---

## Prompt

```
Create a seed data script for 360 Receptionist demo.

REQUIREMENTS:
1. Async script that populates all tables
2. Idempotent (can run multiple times safely)
3. Creates realistic healthcare data
4. JSON config file for easy modification

DEMO PRACTICE PROFILE:
```json
{
  "name": "Sunshine Family Medicine",
  "address_line1": "123 Health Avenue, Suite 100",
  "city": "Anytown",
  "state": "CA",
  "zip": "90210",
  "phone": "(555) 123-4567",
  "email": "info@sunshinefamilymed.com",
  "timezone": "America/Los_Angeles",
  "business_mode": "healthcare",
  "settings": {
    "otp_enabled": false,
    "demo_mode": true,
    "default_appointment_duration": 30,
    "allow_same_day_booking": true
  }
}
```

PROVIDER:
```json
{
  "first_name": "Sarah",
  "last_name": "Johnson",
  "credentials": "MD",
  "display_name": "Dr. Sarah Johnson",
  "title": "Family Medicine Physician",
  "npi": "1234567890",
  "specialties": ["Family Medicine", "Preventive Care"],
  "accepts_new_patients": true,
  "default_slot_duration": 30
}
```

INSURANCE CARRIERS (6):
1. Blue Cross Blue Shield - PPO, HMO - Accepted
2. Aetna - PPO, HMO, POS - Accepted
3. United Healthcare - PPO, HMO - Accepted
4. Cigna - PPO, HMO - Accepted
5. Medicare - Original, Advantage - Accepted
6. Medicaid - HMO - Accepted

VISIT TYPES (5):
1. New Patient Physical - 45 min - new patients only
2. Annual Wellness - 30 min - existing only
3. Sick Visit - 15 min - both
4. Follow-up - 15 min - existing only
5. Chronic Care Check - 20 min - existing only

SAMPLE PATIENTS (10):
Generate 10 realistic patients with:
- Varied demographics (age, gender)
- Different insurance carriers
- Mix of contact preferences
- Some with chronic conditions noted

SAMPLE LEADS (5 in various stages):
1. New lead - just captured, new patient inquiry
2. Contacted - called back, waiting for response
3. Follow-up needed - scheduled callback
4. Qualified - ready to book
5. Converted - became patient/appointment

SAMPLE APPOINTMENTS (next 7 days):
- 3-5 appointments per day
- Mix of visit types
- Various statuses (scheduled, confirmed)

AVAILABILITY TEMPLATE:
- Monday-Friday: 8:00 AM - 5:00 PM
- Saturday: 9:00 AM - 12:00 PM
- Sunday: Closed

FAQ ENTRIES (5):
1. Office hours
2. Insurance accepted
3. New patient process
4. Telehealth availability
5. Cancellation policy

SEED.PY STRUCTURE:
```python
import asyncio
import json
from pathlib import Path
from datetime import datetime, timedelta
from uuid import uuid4

from app.database import async_session, create_tables
from app.models import (
    Practice, Provider, Patient, Lead, Appointment,
    VisitType, InsuranceCarrier, AvailabilityTemplate, FAQ
)

async def clear_data():
    """Optional: Clear existing demo data"""
    pass

async def seed_practice() -> Practice:
    """Create demo practice"""
    pass

async def seed_provider(practice_id) -> Provider:
    """Create demo provider"""
    pass

async def seed_insurance(practice_id):
    """Create insurance carriers"""
    pass

async def seed_visit_types(practice_id):
    """Create visit types"""
    pass

async def seed_patients(practice_id, provider_id) -> list:
    """Create sample patients"""
    pass

async def seed_leads(practice_id) -> list:
    """Create sample leads in various stages"""
    pass

async def seed_appointments(practice_id, provider_id, patients):
    """Create sample appointments for next 7 days"""
    pass

async def seed_availability(practice_id, provider_id):
    """Create availability templates"""
    pass

async def seed_faq(practice_id):
    """Create FAQ entries"""
    pass

async def run_seed():
    """Main seed function"""
    await create_tables()
    
    practice = await seed_practice()
    provider = await seed_provider(practice.id)
    await seed_insurance(practice.id)
    await seed_visit_types(practice.id)
    patients = await seed_patients(practice.id, provider.id)
    await seed_leads(practice.id)
    await seed_appointments(practice.id, provider.id, patients)
    await seed_availability(practice.id, provider.id)
    await seed_faq(practice.id)
    
    print("✅ Seed data created successfully!")

if __name__ == "__main__":
    asyncio.run(run_seed())
```

Also create configs/demo_data/seed.json with all the data in JSON format for easy editing.
```

---

## Sample Patient Data

```json
[
  {
    "first_name": "John",
    "last_name": "Smith",
    "date_of_birth": "1985-03-15",
    "gender": "male",
    "phone_mobile": "555-0101",
    "email": "john.smith@email.com",
    "insurance_carrier": "Blue Cross Blue Shield",
    "insurance_plan_type": "PPO"
  },
  {
    "first_name": "Maria",
    "last_name": "Garcia",
    "date_of_birth": "1978-07-22",
    "gender": "female",
    "phone_mobile": "555-0102",
    "email": "maria.garcia@email.com",
    "insurance_carrier": "Aetna",
    "insurance_plan_type": "HMO"
  }
  // ... 8 more patients
]
```

---

## Verification Checklist

- [ ] `python -m app.seed` runs without errors
- [ ] Practice created with correct settings
- [ ] Provider linked to practice
- [ ] 6 insurance carriers created
- [ ] 5 visit types created
- [ ] 10 patients created
- [ ] 5 leads in various stages
- [ ] Appointments for next 7 days
- [ ] Availability templates created
- [ ] FAQ entries created
- [ ] Running seed twice doesn't create duplicates

---

## Test Commands

```bash
# Run seed
python -m app.seed

# Verify in SQLite
sqlite3 data/360receptionist.db "SELECT name FROM practice;"
sqlite3 data/360receptionist.db "SELECT COUNT(*) FROM patient;"
sqlite3 data/360receptionist.db "SELECT COUNT(*) FROM lead;"
sqlite3 data/360receptionist.db "SELECT COUNT(*) FROM appointment;"
```

---

## Next Task

After completion, proceed to: **TASK_005: State Machine Core**
