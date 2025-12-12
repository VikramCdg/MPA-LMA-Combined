# TASK_006: Healthcare Booking Flow (JSON Config)

**Status:** TODO  
**Estimated Time:** 2 hours  
**Dependencies:** TASK_005  
**Output Files:** configs/flows/healthcare.json

---

## Context

Create the complete conversation flow for new and existing patient appointment booking. This JSON drives the state machine.

---

## Prompt

```
Create the healthcare appointment booking flow JSON for 360 Receptionist.

REQUIREMENTS:
1. Complete flow for new patient booking
2. Complete flow for existing patient booking
3. FAQ/quick question branch
4. Safety screening (emergency redirect)
5. Insurance fit-check
6. Slot selection
7. Handoff states for edge cases

FLOW STRUCTURE:

NEW PATIENT PATH:
Entry → Patient Type → Contact Info → Safety Screen → Intent → Insurance → Location Check → Basic Info → Slot Picker → Confirm → End

EXISTING PATIENT PATH:
Entry → Patient Type → Contact Info → Safety Screen → ID Verification → Request Type → [Appointment: Visit Type → Slot Picker → Confirm] | [Other: Handoff]

FAQ PATH:
Entry → FAQ → [Answered] | [Handoff]

JSON FORMAT:
```json
{
  "version": "1.0",
  "flow_id": "healthcare_booking",
  "name": "Healthcare Appointment Booking",
  "description": "Appointment booking flow for medical practices",
  "initial_state": "S1_ENTRY",
  "states": {
    "STATE_ID": {
      "type": "choice|input|system|slot_picker|handoff|end",
      "message": "Message to display",
      "options": [],      // For choice type
      "fields": [],       // For input type
      "action": "",       // For system type
      "config": {},       // Additional config
      "next": {}          // Next state mapping
    }
  }
}
```

COMPLETE STATE LIST:

ENTRY & ROUTING:
- S1_ENTRY: Choice - existing/new/faq
- S2_CONTACT: Input - phone or email for verification

SAFETY:
- S3_SAFETY_CHECK: Choice - emergency symptoms yes/no
- S3A_EMERGENCY_EXIT: End - redirect to 911

EXISTING PATIENT BRANCH:
- S4E_VERIFY_ID: Input - name + DOB
- S4E_LOOKUP: System - check patient in DB
- S4E_NOT_FOUND: Handoff - can't find record
- S5E_REQUEST_TYPE: Choice - appointment/refill/billing/results/other
- S6E_VISIT_TYPE: Choice - annual/follow-up/sick/chronic
- S7E_SLOT_PICKER: SlotPicker - select time
- S8E_CONFIRM: End - booking confirmed

NEW PATIENT BRANCH:
- S4N_INTENT: Choice - PCP/one-time/physical/chronic/other
- S5N_REASON: Input - brief description
- S6N_INSURANCE: Choice - insurance/self-pay/unsure
- S6N_INSURANCE_DETAILS: Input - carrier name, plan type
- S6N_INSURANCE_CHECK: System - fit check
- S6N_INSURANCE_FAIL: Choice - continue as self-pay or stop
- S6N_INSURANCE_FAIL_EXIT: End - graceful exit
- S7N_LOCATION: Choice - location convenient yes/no
- S7N_LOCATION_FAIL: End - location not convenient
- S8N_BASIC_INFO: Input - name, DOB, ZIP
- S9N_SLOT_PICKER: SlotPicker - select time
- S10N_CONFIRM: End - booking confirmed

NON-APPOINTMENT REQUESTS (existing patients):
- S_REFILL: Handoff - prescription refill
- S_BILLING: Handoff - billing question
- S_RESULTS: Handoff - test results
- S_OTHER: Input + Handoff - capture reason

FAQ BRANCH:
- S_FAQ: Input - what's your question
- S_FAQ_RESPONSE: System - lookup answer
- S_FAQ_ANSWERED: End - question answered
- S_FAQ_HANDOFF: Handoff - can't answer

FIELD DEFINITIONS:
```json
{
  "name": "phone",
  "label": "Phone number",
  "type": "tel",
  "validation": "phone",
  "required": true,
  "placeholder": "(555) 123-4567"
}
```

OPTION DEFINITIONS:
```json
{
  "label": "Existing patient",
  "value": "existing",
  "icon": "user-check"
}
```

SLOT PICKER CONFIG:
```json
{
  "days_ahead": 14,
  "slot_duration_field": "visit_type",
  "show_provider": true,
  "allow_any_provider": false
}
```

HANDOFF CONFIG:
```json
{
  "queue": "front_desk",
  "priority": "normal",
  "include_transcript": true,
  "message": "I'll have someone from our team reach out to you."
}
```

Create the complete JSON file with ALL states fully defined. Include:
- Clear, friendly messages (warm tone)
- Proper validation on all input fields
- Logical next-state mappings
- Handoff for all edge cases
- Comments (as description field) for clarity
```

---

## State Message Guidelines

**Tone:** Warm, helpful, like a friendly receptionist

**Examples:**
- Entry: "Hi! Welcome to Sunshine Family Medicine. Are you an existing patient, a new patient, or do you just have a quick question?"
- Safety: "Before we continue, I need to ask - are you experiencing any emergency symptoms like chest pain, difficulty breathing, or severe bleeding?"
- Insurance: "Will you be using health insurance, or would you prefer to self-pay?"
- Confirm: "Great! I've booked your appointment for [date] at [time] with Dr. Johnson. You'll receive a confirmation text shortly."

---

## Verification Checklist

- [ ] JSON is valid (no syntax errors)
- [ ] All states have valid next mappings
- [ ] No orphan states (unreachable)
- [ ] No dead ends (except End/Handoff states)
- [ ] All input fields have validation
- [ ] Emergency path leads to exit
- [ ] Insurance fail has graceful exit option

---

## Test

```python
import json
from pathlib import Path

flow = json.loads(Path("configs/flows/healthcare.json").read_text())

# Verify structure
assert flow["initial_state"] == "S1_ENTRY"
assert "S1_ENTRY" in flow["states"]

# Check all next states exist
for state_id, state in flow["states"].items():
    if "next" in state:
        for next_state in state["next"].values():
            assert next_state in flow["states"], f"Missing state: {next_state}"

print("✅ Flow validation passed")
```

---

## Next Task

After completion, proceed to: **TASK_007: Slot Availability Service**
