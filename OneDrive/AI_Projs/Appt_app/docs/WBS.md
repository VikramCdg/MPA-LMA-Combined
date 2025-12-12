# 360 Receptionist - Work Breakdown Structure
**Aligned with:** PRD v2.0, SCHEMA v1.0  
**Total Estimate:** 60-80 hours

---

## Phase 1: Foundation (12-16 hours)

### 1.1 Project Setup
- [ ] TASK_001: Project structure + dependencies
- [ ] TASK_002: Database setup (SQLAlchemy + SQLite/PostgreSQL)
- [ ] TASK_003: Configuration management

### 1.2 Data Models
- [ ] TASK_004: SQLAlchemy models (all 16 tables)
- [ ] TASK_005: Pydantic schemas
- [ ] TASK_006: Seed data script

---

## Phase 2: Conversation Engine (12-16 hours)

### 2.1 State Machine
- [ ] TASK_007: State machine core + session management
- [ ] TASK_008: State handlers (choice, input, system, etc.)

### 2.2 Flows
- [ ] TASK_009: Healthcare booking flow (JSON config)
- [ ] TASK_010: Lead capture flow (JSON config)

### 2.3 Business Logic
- [ ] TASK_011: Insurance fit-check service
- [ ] TASK_012: Slot availability engine
- [ ] TASK_013: Appointment booking service

---

## Phase 3: Chat Interface (8-10 hours)

### 3.1 Chat Widget
- [ ] TASK_014: Chat UI (HTMX + Tailwind)
- [ ] TASK_015: Chat API endpoints

### 3.2 Embedding
- [ ] TASK_016: Embeddable widget + standalone page

---

## Phase 4: Staff Dashboard (16-20 hours)

### 4.1 Layout
- [ ] TASK_017: Dashboard layout + navigation

### 4.2 Lead Management
- [ ] TASK_018: Lead list + Kanban pipeline view
- [ ] TASK_019: Lead detail + actions

### 4.3 Appointments
- [ ] TASK_020: Appointment list view
- [ ] TASK_021: Manual booking interface

### 4.4 Tasks
- [ ] TASK_022: Task/follow-up management

---

## Phase 5: Demo Preparation (8-10 hours)

### 5.1 Data
- [ ] TASK_023: Demo seed data (practice, provider, patients, leads)

### 5.2 Testing
- [ ] TASK_024: End-to-end flow testing
- [ ] TASK_025: Offline functionality verification

### 5.3 Documentation
- [ ] TASK_026: Setup + usage documentation

---

## Phase 6: Optional Integrations (8-12 hours)

- [ ] TASK_027: Twilio SMS integration
- [ ] TASK_028: Google Calendar sync
- [ ] TASK_029: CSV/CRM export

---

## Task Dependencies

```
TASK_001 → TASK_002 → TASK_003
                ↓
           TASK_004 → TASK_005 → TASK_006
                ↓
           TASK_007 → TASK_008 → TASK_009/010
                ↓
           TASK_011/012/013
                ↓
        ┌───────┴───────┐
   TASK_014/015/016   TASK_017/018/019/020/021/022
        └───────┬───────┘
           TASK_023 → TASK_024/025 → TASK_026
```

---

## Quick Reference

| Phase | Tasks | Hours | Priority |
|-------|-------|-------|----------|
| 1. Foundation | 001-006 | 12-16 | Critical |
| 2. Conversation | 007-013 | 12-16 | Critical |
| 3. Chat UI | 014-016 | 8-10 | Critical |
| 4. Dashboard | 017-022 | 16-20 | Critical |
| 5. Demo Prep | 023-026 | 8-10 | High |
| 6. Integrations | 027-029 | 8-12 | Optional |

---

*End of WBS*
