# TASK_017: Task Management (ENHANCED)

**Status:** TODO | **Time:** 2h | **Design:** [DESIGN_SYSTEM.md](../docs/DESIGN_SYSTEM.md)
**Files:** `dashboard/tasks.html`, `routers/tasks.py`
**LLM:** ChatGPT/Claude

## Context
To-do list for lead follow-ups. Auto-creates tasks when lead enters "follow_up_needed" stage.

## Design Patterns
- **Overdue Tasks**: Red left border `border-l-4 border-red-500`
- **Due Today**: Yellow left border `border-l-4 border-yellow-500`
- **Completed**: Strikethrough with green checkmark animation
- **Groups**: Overdue → Today → Upcoming

## Key Features
- Checkbox toggles completion with animation
- Task groups (overdue, today, upcoming)
- Link tasks to leads or patients
- Create new task modal
- Due date management

**See REMAINING_TASKS_SUMMARY.md for full implementation**

*Color-coded borders | Checkbox animation | Auto-create from leads*
