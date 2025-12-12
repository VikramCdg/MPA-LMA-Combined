# TASK_014: Manual Booking Interface (ENHANCED)

**Status:** TODO | **Time:** 2h | **Design:** [DESIGN_SYSTEM.md](../docs/DESIGN_SYSTEM.md)
**Files:** `dashboard/booking.html`, `routers/booking.py`
**LLM:** ChatGPT/Claude

## Context
Multi-step wizard for staff to book appointments manually. Reuses slot picker from TASK_010 chat UI.

## Steps
1. **Patient Search/Quick-Add** - Autocomplete or create new patient
2. **Visit Type** - Card selector with icons
3. **Time Slot** - Reuse `chat/components/slot_picker.html`
4. **Confirmation** - Similar to chat confirmation

## Key Points
- **Reuse slot picker** from chat UI (TASK_010)
- Progress indicator with gradient circles
- Patient search with autocomplete
- Visit type as visual cards

**See REMAINING_TASKS_SUMMARY.md for full implementation details**

*Reuses slot picker | Multi-step wizard | Patient autocomplete*
