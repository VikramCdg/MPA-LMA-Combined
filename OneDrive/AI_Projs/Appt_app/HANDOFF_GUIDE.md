# LLM Handoff Guide - 360 Receptionist

**Purpose:** Seamlessly switch between Claude, ChatGPT, or any LLM without losing context
**Date:** 2025-12-11
**Project:** 360 Receptionist Healthcare Appointment Booking System

---

## Quick Start (For New LLM Session)

### Step 1: Load Context Files

Tell the LLM to read these files in order:

1. **[DESIGN_SYSTEM.md](docs/DESIGN_SYSTEM.md)** - Master design reference (MUST READ FIRST)
2. **[PROGRESS.md](PROGRESS.md)** - Current project status
3. **Task file for current work** (e.g., `tasks/TASK_011_ENHANCED.md`)

### Step 2: Context Prompt Template

```markdown
I'm continuing work on 360 Receptionist, a healthcare appointment booking system.

**Read these files first:**
1. docs/DESIGN_SYSTEM.md (master design system)
2. PROGRESS.md (project status)
3. tasks/TASK_[NUMBER]_ENHANCED.md (current task)

**What's been completed:**
- TASK_010: Chat UI (11 templates with "Soft Medical + Modern Editorial" design)
- Design system established (Newsreader + DM Sans fonts, medical/calm/trust colors)
- [Add any other completed tasks]

**What I need to build:**
[Specify the task number and brief description]

**Design requirements:**
- Follow DESIGN_SYSTEM.md exactly
- Use Newsreader (serif) + DM Sans (sans) fonts
- Use medical/calm/trust color palettes
- Apply glass morphism, gradients, and animations from design system
- HTMX for all interactions (no page reloads)

Please confirm you've read the design system, then I'll provide specifics.
```

---

## Project Structure

```
Appt_app/
├── docs/
│   ├── DESIGN_SYSTEM.md          ⭐ MASTER REFERENCE - READ FIRST
│   ├── PRD.md                      (Product requirements)
│   └── SCHEMA.md                   (Database schema)
├── tasks/
│   ├── TASK_010_ENHANCED.md        ✅ Chat UI (COMPLETE)
│   ├── TASK_011_ENHANCED.md        ⬜ Chat API
│   ├── DASHBOARD_BASE_ENHANCED.md  ⬜ Dashboard layout
│   ├── TASK_012_ENHANCED.md        ⬜ Appointment list
│   ├── TASK_013_ENHANCED.md        ⬜ Lead Kanban
│   ├── TASK_014_ENHANCED.md        ⬜ Manual booking
│   ├── TASK_015_ENHANCED.md        ⬜ Widget
│   ├── TASK_017_ENHANCED.md        ⬜ Tasks
│   ├── TASK_018_ENHANCED.md        ⬜ Patients
│   └── REMAINING_TASKS_SUMMARY.md  (Quick reference)
├── src/app/
│   ├── templates/                  (Jinja2 HTML)
│   ├── routers/                    (FastAPI endpoints)
│   ├── models/                     (SQLAlchemy)
│   ├── schemas/                    (Pydantic)
│   └── services/                   (Business logic)
├── static/
│   └── css/
│       ├── styles.css
│       └── chat.css                ✅ COMPLETE
└── PROGRESS.md                     (Track completed work)
```

---

## Design System Summary (Quick Reference)

### Typography
```html
<link href="https://fonts.googleapis.com/css2?family=Newsreader:wght@400;600;700&family=DM+Sans:wght@400;500;600;700&display=swap">
```
- **Headers**: `font-serif` (Newsreader)
- **Body**: `font-sans` (DM Sans)

### Colors (Tailwind Config)
```javascript
colors: {
    medical: { 50: '#f0f9ff', ..., 900: '#0c4a6e' },  // Blues
    calm:    { 50: '#f8fafc', ..., 900: '#0f172a' },  // Grays
    trust:   { 50: '#ecfdf5', ..., 900: '#064e3b' }   // Greens
}
```

### Primary Button
```html
<button class="px-6 py-3.5 bg-gradient-to-r from-medical-600 to-medical-700 text-white rounded-2xl font-semibold
               hover:from-medical-700 hover:to-medical-800 hover:shadow-lg hover:shadow-medical-600/30
               transition-all duration-200 focus:outline-none focus:ring-4 focus:ring-medical-500/30">
```

### Glass Card
```html
<div class="bg-white/80 backdrop-blur-xl rounded-3xl shadow-2xl shadow-calm-900/10 border border-calm-200/50">
```

---

## Task Workflow

### For ChatGPT Codex:
1. Read DESIGN_SYSTEM.md
2. Read specific TASK_XXX_ENHANCED.md
3. Generate code following design patterns
4. Test locally (`python run.py`)
5. Update PROGRESS.md when complete

### For Claude:
1. Read DESIGN_SYSTEM.md
2. Read specific TASK_XXX_ENHANCED.md
3. Use Read/Write/Edit tools to create files
4. Follow design system exactly
5. Update PROGRESS.md

### For Any LLM:
- **Always check DESIGN_SYSTEM.md first**
- **Never use generic fonts** (Inter, Roboto, Arial)
- **Never use generic colors** (purple gradients on white)
- **Always use** medical/calm/trust palettes
- **Always animate** with `cubic-bezier(0.16, 1, 0.3, 1)`

---

## Common Patterns

### HTMX Navigation (Dashboard)
```html
<a href="/dashboard/appointments"
   hx-get="/dashboard/appointments"
   hx-target="main"
   hx-push-url="true">
    Appointments
</a>
```

### HTMX Form Submit
```html
<form hx-post="/api/endpoint"
      hx-target="#result-container"
      hx-swap="innerHTML">
    <!-- Form fields -->
</form>
```

### Status Badges
```html
<!-- Confirmed -->
<span class="px-3 py-1 bg-trust-100 text-trust-700 rounded-xl text-xs font-semibold">Confirmed</span>

<!-- Pending -->
<span class="px-3 py-1 bg-yellow-100 text-yellow-700 rounded-xl text-xs font-semibold">Pending</span>

<!-- Cancelled -->
<span class="px-3 py-1 bg-red-100 text-red-700 rounded-xl text-xs font-semibold">Cancelled</span>
```

---

## Testing Checklist

Before marking task complete:

- [ ] Reads DESIGN_SYSTEM.md and follows it
- [ ] Uses Newsreader + DM Sans fonts
- [ ] Uses medical/calm/trust colors
- [ ] Buttons have gradient backgrounds
- [ ] Cards use glass morphism or solid white with border
- [ ] Animations use cubic-bezier easing
- [ ] HTMX works (no page reloads)
- [ ] Mobile responsive (test at 640px, 1024px)
- [ ] Focus states visible (ring-4)
- [ ] Runs without errors: `python run.py`
- [ ] Updates PROGRESS.md

---

## File Locations Reference

### Templates
```
src/app/templates/
├── base.html                    # Root (fonts, colors, Tailwind config)
├── chat/
│   ├── standalone.html          # Chat page
│   ├── conversation.html        # Message container
│   └── components/              # Reusable components
└── dashboard/
    ├── base.html                # Dashboard layout (extends base.html)
    ├── appointments.html        # Appointments page
    └── components/              # Dashboard components
```

### Routers (FastAPI)
```
src/app/routers/
├── chat.py          # /api/chat/* endpoints
├── dashboard.py     # /dashboard/* pages
├── appointments.py  # /dashboard/appointments/*
└── leads.py         # /dashboard/leads/*
```

### CSS
```
static/css/
├── styles.css       # Global styles
├── chat.css         # Chat animations (COMPLETE)
└── dashboard.css    # Dashboard styles (create when building dashboard)
```

---

## Priority Order

**Recommended implementation sequence:**

1. ✅ **TASK_010** - Chat UI (COMPLETE)
2. ⬜ **TASK_011** - Chat API (makes chat functional)
3. ⬜ **DASHBOARD_BASE** - Layout (foundation for dashboard)
4. ⬜ **TASK_012** - Appointments (most important staff view)
5. ⬜ **TASK_014** - Manual Booking (completes appointment workflow)
6. ⬜ **TASK_013** - Leads/Kanban (Mini-LMS)
7. ⬜ **TASK_015** - Widget (embeddable on websites)
8. ⬜ **TASK_017** - Tasks (follow-ups)
9. ⬜ **TASK_018** - Patients (directory)

---

## If You Get Stuck

### Design Questions:
- **Check DESIGN_SYSTEM.md first** - all components documented
- **Look at TASK_010_ENHANCED.md** - working examples of chat UI
- **Check REMAINING_TASKS_SUMMARY.md** - quick patterns reference

### Technical Questions:
- **HTMX patterns** - see TASK_011_ENHANCED.md or TASK_012_ENHANCED.md
- **Database models** - see `src/app/models/`
- **Pydantic schemas** - see `src/app/schemas/`
- **State machine** - see `src/app/services/state_machine.py`

### Can't Find Something:
```bash
# Search for pattern in codebase
grep -r "pattern" src/

# Find all templates
find src/app/templates -name "*.html"

# Find all routers
find src/app/routers -name "*.py"
```

---

## Updating PROGRESS.md

When you complete a task:

1. Change status from ⬜ TODO to ✅ DONE
2. Add LLM used (ChatGPT Codex, Claude Sonnet 4.5, etc.)
3. Add completion date
4. Add notes about any issues or decisions

Example:
```markdown
| TASK_011 Chat API | ✅ DONE | ChatGPT Codex | 2025-12-11 | Added HTMX endpoints, tested with chat UI |
```

---

## Switching Between LLMs Mid-Task

If you need to switch LLMs while working on a task:

1. **Document current state** in task notes
2. **Commit code** to git with clear message
3. **Update PROGRESS.md** with partial completion status
4. **New LLM reads:**
   - DESIGN_SYSTEM.md
   - PROGRESS.md
   - Specific TASK file
   - Git diff to see what was started

---

## Emergency Recovery

If design system gets lost or corrupted:

1. **Master files are in:**
   - `docs/DESIGN_SYSTEM.md`
   - `tasks/TASK_010_ENHANCED.md` (working examples)
   - `static/css/chat.css` (all animations)

2. **Fonts are:**
   - Newsreader (serif) for headers
   - DM Sans (sans) for body

3. **Colors are:**
   - medical (blues) for primary actions
   - calm (grays) for neutral
   - trust (greens) for success

4. **Templates reference base.html** which has Tailwind config

---

## Success Criteria

A task is complete when:

1. ✅ Code runs without errors
2. ✅ Follows DESIGN_SYSTEM.md patterns
3. ✅ Uses correct fonts (Newsreader + DM Sans)
4. ✅ Uses correct colors (medical/calm/trust)
5. ✅ HTMX works (verified in browser)
6. ✅ Mobile responsive
7. ✅ PROGRESS.md updated
8. ✅ Matches aesthetic of existing UI (TASK_010)

---

**Remember:** The design system is your source of truth. When in doubt, check DESIGN_SYSTEM.md!

**Last Updated:** 2025-12-11
**Maintained For:** Claude Code, ChatGPT Codex, or any LLM
