# 360 Receptionist - Product Requirements Document
**Version:** 2.0  
**Date:** December 2025  
**Status:** Development Ready

---

## 1. Product Overview

### 1.1 Summary
| Item | Value |
|------|-------|
| Product Name | 360 Receptionist |
| Company | Kwiknode |
| Components | AppBot (Chat), Voice AI (Vapi), Staff Dashboard, Mini-LMS |
| Primary Domain | Healthcare (medical practices) |
| Secondary Mode | Lead capture (general business) |

### 1.2 Business Objectives
1. Capture missed leads/appointments 24/7
2. Process and prioritize inquiries automatically
3. Provide staff dashboard for lead/appointment management
4. Work offline for demos (no internet dependency)
5. Integrate with existing EHR/CRM via API hooks

### 1.3 Business Modes
| Mode | Primary Output | Target |
|------|---------------|--------|
| `healthcare` | Booked appointments | Medical practices |
| `lead_capture` | Qualified leads | Home services, professional services |
| `hybrid` | Both | Multi-service businesses |

---

## 2. Technology Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3.11+ / FastAPI |
| Database | SQLite (demo) / PostgreSQL (production) |
| Cache | Redis (optional for demo) |
| Frontend | HTMX + Tailwind CSS + Alpine.js |
| Voice AI | Vapi (external, writes to same DB) |
| SMS | Twilio (optional) |
| Calendar | Google Calendar API (optional) |

---

## 3. Deployment Modes

### 3.1 Demo/Local (Primary for v1)
- Single command: `python run.py` or `docker-compose up`
- SQLite database (zero setup)
- No internet required for core functions
- Skip OTP in demo mode

### 3.2 Production (Future)
- PostgreSQL + Redis
- Twilio SMS enabled
- Google Calendar sync
- Multi-tenant capable

---

## 4. Core Modules

### 4.1 Conversation Engine
- JSON-configured state machine
- Supports: chat, voice (same flows)
- State types: choice, input, otp, system, slot_picker, handoff, end
- Session stored in DB (SQLite/PostgreSQL)

### 4.2 Chat Widget (AppBot)
- Embeddable JS widget
- Standalone page option
- HTMX-powered, server-rendered

### 4.3 Staff Dashboard
- Lead queue with pipeline view (Kanban)
- Appointment list (day/week view)
- Manual booking interface
- Patient records
- Task/follow-up management

### 4.4 Mini-LMS (Lead Management)
- Pipeline stages: New → Contacted → Follow-up → Qualified → Converted/Lost
- Next Action + Due Date per lead
- De-duplication on create
- CSV export / CRM push

---

## 5. Data Entities

Reference: `docs/SCHEMA.md` for complete field definitions.

| Entity | Purpose |
|--------|---------|
| practice | Business configuration, settings |
| provider | Doctors/service providers |
| patient | Patient records (healthcare) |
| lead | Pre-conversion tracking, pipeline |
| appointment | Booked appointments |
| visit_type | Appointment type config |
| insurance_carrier | Accepted insurance list |
| availability_template | Recurring schedules |
| availability_override | Schedule exceptions |
| communication_log | All touchpoints |
| task | Follow-up actions |
| staff | Dashboard users |
| faq | Knowledge base |
| conversation_session | Chat/voice state |
| calendar_integration | External calendar sync |
| audit_log | Change tracking |

---

## 6. User Flows

### 6.1 New Patient Booking (Healthcare)
```
Entry → Patient Type → OTP → Safety Screen → Intent → Insurance Check → Location Check → Basic Info → Slot Picker → Confirm
```

### 6.2 Existing Patient Booking
```
Entry → Patient Type → OTP → Safety Screen → ID Lookup → Request Type → [Appointment: Slot Picker → Confirm] | [Other: Handoff]
```

### 6.3 Lead Capture (General Business)
```
Entry → Service Needed → Contact Info → Job Description → Urgency → Preferred Callback → Confirm → Lead Created
```

### 6.4 Staff Manual Booking
```
Patient Search/Create → Visit Type → Slot Picker → Insurance → Confirm
```

---

## 7. Integration Interfaces

All external integrations abstracted via interfaces:

| Interface | v1 Implementation |
|-----------|-------------------|
| IPatientLookup | Mock/internal DB |
| IInsuranceCheck | Config list lookup |
| ISlotProvider | Internal availability engine |
| IAppointmentWriter | Internal DB |
| INotificationSender | Console log (Twilio optional) |
| ICalendarSync | None (Google optional) |
| ICRMExport | CSV export |

---

## 8. Configuration

### 8.1 Practice Settings (JSON)
```json
{
  "business_mode": "healthcare",
  "otp_enabled": false,
  "demo_mode": true,
  "default_appointment_duration": 30,
  "languages": ["en"]
}
```

### 8.2 Conversation Flows
- Stored in `configs/flows/healthcare.json`
- Swappable per domain

---

## 9. Demo Requirements

### 9.1 Must Work
- [ ] Chat widget books appointment
- [ ] Lead captured and visible in dashboard
- [ ] Staff can view/manage leads (Kanban)
- [ ] Staff can manually book appointment
- [ ] Appointment list shows bookings
- [ ] Works offline (no internet)

### 9.2 Nice to Have
- [ ] Google Calendar sync
- [ ] SMS confirmation
- [ ] Multiple providers

### 9.3 Demo Data
- 1 practice profile
- 1 provider (Dr. Sarah Johnson)
- 10 sample patients
- 5 sample leads (various stages)
- 1 week of availability slots
- Insurance list (6 carriers)
- 5 visit types

---

## 10. Non-Functional Requirements

| Requirement | Target |
|-------------|--------|
| Startup time | <5 seconds (SQLite) |
| Response time | <500ms per request |
| Offline capable | Yes (core functions) |
| Mobile responsive | Yes |
| Browser support | Chrome, Firefox, Safari, Edge |

---

## 11. Future Roadmap (Post-Demo)

| Version | Features |
|---------|----------|
| v1.1 | Twilio SMS, Google Calendar |
| v1.2 | Real-time insurance eligibility API |
| v1.3 | Payment collection |
| v2.0 | Multi-tenant SaaS, roles/permissions |

---

## 12. File Structure

```
360receptionist/
├── docs/
│   ├── PRD.md
│   ├── SCHEMA.md
│   └── WBS.md
├── tasks/
│   └── TASK_xxx_*.md
├── configs/
│   ├── flows/
│   │   └── healthcare.json
│   └── demo_data/
│       └── seed.json
├── src/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── routers/
│   │   ├── services/
│   │   └── interfaces/
│   ├── templates/
│   ├── static/
│   └── tests/
├── run.py
├── requirements.txt
├── docker-compose.yml
└── PROGRESS.md
```

---

*End of PRD*
