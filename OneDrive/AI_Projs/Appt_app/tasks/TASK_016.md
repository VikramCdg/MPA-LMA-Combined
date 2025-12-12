# TASK_016: Lead Capture Flow (Non-Healthcare)

**Status:** TODO
**Estimated Time:** 2 hours
**Dependencies:** TASK_005, TASK_006
**Output Files:** configs/flows/lead_capture.json

---

## Flow

```
Entry → Contact Info → Service Selection → Details Capture → Urgency → Preferred Callback → Confirm → End
```

---

## State Definitions

| State       | Type   | Purpose                                          |
| ----------- | ------ | ------------------------------------------------ |
| S1_ENTRY    | choice | New or returning customer                        |
| S2_CONTACT  | input  | Phone (required), Email (optional)               |
| S3_SERVICE  | choice | Service type - loaded from business config       |
| S4_DETAILS  | input  | Dynamic fields - loaded from service_type config |
| S5_URGENCY  | choice | Emergency / Today / This Week / Flexible         |
| S6_CALLBACK | choice | Morning / Afternoon / Evening / Anytime          |
| S7_CONFIRM  | system | Create lead, notify staff                        |
| S8_END      | end    | "We'll call you within X hours"                  |

---

## Configuration Model

```json
{
  "flow_id": "lead_capture",
  "version": "1.0",
  "initial_state": "S1_ENTRY",
  "settings": {
    "response_time_hours": 2,
    "otp_enabled": false,
    "collect_address": true
  },
  "service_types": [
    {
      "id": "plumbing",
      "label": "Plumbing",
      "detail_fields": [
        {
          "name": "address",
          "label": "Service Address",
          "type": "text",
          "required": true
        },
        {
          "name": "problem",
          "label": "Describe the issue",
          "type": "textarea",
          "required": true
        }
      ]
    }
  ],
  "states": {}
}
```

**Key:** `service_types` and `detail_fields` are configured per business. Flow engine reads these dynamically.

---

## Prompt for Claude Code

```
Create lead capture conversation flow for 360 Receptionist.

REQUIREMENTS:
1. JSON config file at configs/flows/lead_capture.json
2. Flow: Entry → Contact → Service → Details → Urgency → Callback Preference → Confirm → End
3. No slot picker - creates lead for staff callback
4. Service types loaded from config (not hardcoded)
5. Detail fields per service type loaded from config
6. States use same format as healthcare flow (TASK_006)

CONFIG STRUCTURE:
- settings: response_time_hours, otp_enabled, collect_address
- service_types: array of {id, label, detail_fields[]}
- detail_fields: array of {name, label, type, required, options[]}
- states: same structure as healthcare flow

FIELD TYPES SUPPORTED:
- text, textarea, tel, email, select, radio, checkbox

SAMPLE SERVICE TYPES (for demo):
1. General Inquiry - no extra fields
2. Plumbing - address, problem description
3. HVAC - address, system type (heating/cooling), problem description

STATE MESSAGES:
- Warm, professional tone
- Entry: "Hi! How can we help you today?"
- Confirm: "Got it! We'll call you back within {response_time_hours} hours."

OUTPUT:
- Single JSON file
- Valid JSON, no syntax errors
- All states have proper next mappings

Reference TASK_006 healthcare flow for structure.
```

---

## Verification

- [ ] JSON valid
- [ ] All states reachable
- [ ] Service types configurable
- [ ] Detail fields load per service type
- [ ] Creates lead (not appointment)
- [ ] No slot picker state

---

## Next Task

TASK_017: Task/Follow-up Management
