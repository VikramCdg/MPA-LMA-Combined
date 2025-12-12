# LLM Switch Prompts - 360 Receptionist

**Purpose:** Copy-paste prompts to seamlessly switch between Claude Code, ChatGPT Codex, or any LLM
**Project:** 360 Receptionist Healthcare Appointment Booking System
**Updated:** 2025-12-11

---

## 🔄 Quick Switch Menu

**Choose your destination:**
- [Switch to ChatGPT Codex](#switch-to-chatgpt-codex) (for building tasks)
- [Switch to Claude Code](#switch-to-claude-code) (come back here)
- [Switch to Any Other LLM](#switch-to-any-other-llm) (generic prompt)

---

## 📱 Switch to ChatGPT Codex

### When to Use:
- Building TASK_011 (Chat API)
- Building any backend/API tasks
- When you want to use ChatGPT's code generation

### Prompt Template:

```markdown
I'm working on 360 Receptionist, a healthcare appointment booking system with a distinctive "Soft Medical + Modern Editorial" design aesthetic.

**IMPORTANT: Read these files first (in order):**

1. **docs/DESIGN_SYSTEM.md** - Master design reference with all colors, fonts, components
2. **PROGRESS.md** - Current project status
3. **tasks/TASK_011_ENHANCED.md** - The task I need you to build

**Project Context:**

This is a FastAPI + HTMX + Tailwind healthcare booking system. We avoid generic AI aesthetics.

**Design System Summary:**
- Fonts: Newsreader (serif headers) + DM Sans (sans body) - NOT Inter/Roboto/Arial
- Colors: Custom palettes (medical blues, calm grays, trust greens) - NOT purple gradients
- Style: Glass morphism, gradient buttons, atmospheric effects
- Animations: cubic-bezier(0.16, 1, 0.3, 1) easing

**What's Already Complete:**
- ✅ TASK_010: Chat UI (11 HTML templates with distinctive design)
- ✅ Design system established in DESIGN_SYSTEM.md
- ✅ All enhanced task files created

**What I Need You to Build:**

Build **TASK_011: Chat API Endpoints** according to the specifications in tasks/TASK_011_ENHANCED.md.

This task creates FastAPI endpoints that:
- Return HTML fragments for HTMX (not JSON)
- Integrate with the conversation state machine
- Power the chat UI we already built
- Follow the design system patterns

**Key Requirements:**
1. Read DESIGN_SYSTEM.md to understand the aesthetic
2. Read TASK_011_ENHANCED.md for complete implementation details
3. Follow the code examples provided in the task file
4. Return HTML using Jinja2 templates
5. Use HTMX swap patterns (hx-swap-oob for input area)
6. Integrate with existing state machine (src/app/services/state_machine.py)

**Files to Create:**
- src/app/routers/chat.py (main router with 3 endpoints)

**Testing:**
After implementation, I'll test with:
```bash
python run.py
# Visit: http://localhost:8000/chat/standalone
```

**Questions?**
Check DESIGN_SYSTEM.md or TASK_011_ENHANCED.md - they have complete examples.

Please confirm you've read the design system and task file, then provide the implementation.
```

---

## 🤖 Switch to Claude Code

### When to Use:
- Coming back from ChatGPT
- Need to continue building UI tasks
- Want to use Read/Write/Edit tools
- Building dashboard or templates

### Prompt Template:

```markdown
I'm continuing work on 360 Receptionist, a healthcare appointment booking system.

**IMPORTANT: Read these files using your Read tool:**

1. **docs/DESIGN_SYSTEM.md** - Master design reference (READ THIS FIRST)
2. **PROGRESS.md** - Check what's been completed
3. **tasks/TASK_[NUMBER]_ENHANCED.md** - The specific task to build

**Project Context:**

FastAPI + HTMX + Tailwind healthcare booking system with "Soft Medical + Modern Editorial" design aesthetic.

**Design System (Quick Reference):**
- Typography: Newsreader (serif) + DM Sans (sans) - NOT Inter/Roboto
- Colors: medical/calm/trust palettes (blues/grays/greens) - NOT purple gradients
- Components: Glass morphism, gradient buttons, cubic-bezier animations
- All patterns documented in docs/DESIGN_SYSTEM.md

**What's Been Completed:**
- ✅ TASK_010: Chat UI (11 templates with distinctive design)
- ✅ Design system created (DESIGN_SYSTEM.md)
- ✅ All ENHANCED task files created
- [Add any tasks completed by ChatGPT here]

**Current State:**
- Last worked on: [TASK_NUMBER]
- Git status: [run `git status` to check]
- Server status: [is it running? any errors?]

**What I Need:**

Build **TASK_[NUMBER]: [Task Name]** according to tasks/TASK_[NUMBER]_ENHANCED.md.

**Your Workflow:**
1. Use Read tool to read DESIGN_SYSTEM.md
2. Use Read tool to read TASK_[NUMBER]_ENHANCED.md
3. Use Write/Edit tools to create the required files
4. Follow the design patterns exactly (fonts, colors, components)
5. Test with: `python run.py`
6. Update PROGRESS.md when complete

**Files This Task Creates:**
[List from the ENHANCED.md file]

**Design Consistency Check:**
- [ ] Uses Newsreader + DM Sans fonts
- [ ] Uses medical/calm/trust color palette
- [ ] Buttons have gradient backgrounds
- [ ] Cards use glass morphism or solid with borders
- [ ] Animations use cubic-bezier(0.16, 1, 0.3, 1)
- [ ] HTMX for interactions (no page reloads)
- [ ] Mobile responsive

Please start by reading DESIGN_SYSTEM.md, then let me know what you find and we'll proceed with the task.
```

### Alternative (If Returning Mid-Task):

```markdown
I'm returning to continue work on 360 Receptionist with Claude Code.

**Read these files:**
1. docs/DESIGN_SYSTEM.md
2. PROGRESS.md
3. HANDOFF_GUIDE.md

**Situation:**
I was working on TASK_[NUMBER] with [ChatGPT/other LLM]. Here's what's been done:

[Describe current state - what files were created, what's working, what's left]

**What I Need:**
Continue where we left off. [Specific request - complete the task, fix an issue, add a feature, etc.]

**Design System:**
We have a distinctive "Soft Medical + Modern Editorial" aesthetic. All patterns are in DESIGN_SYSTEM.md. Please maintain consistency with existing UI.

Let's pick up where we left off. What should we tackle first?
```

---

## 🌐 Switch to Any Other LLM

### Generic Prompt (Works with GPT-4, Gemini, etc.):

```markdown
I'm building a healthcare appointment booking system called 360 Receptionist.

**Design System:**
We have a custom design aesthetic called "Soft Medical + Modern Editorial" documented in docs/DESIGN_SYSTEM.md.

Key design elements:
- Fonts: Newsreader (serif for headers), DM Sans (sans for body)
- Colors: Three custom palettes
  - medical: Blues (#f0f9ff to #0c4a6e)
  - calm: Grays (#f8fafc to #0f172a)
  - trust: Greens (#ecfdf5 to #064e3b)
- Style: Glass morphism effects (bg-white/80 backdrop-blur-xl)
- Buttons: Gradient backgrounds (from-medical-600 to-medical-700)
- Animations: cubic-bezier(0.16, 1, 0.3, 1) easing

**Task to Build:**
[Describe the task - reference the TASK_XXX_ENHANCED.md file]

**Important Files:**
1. docs/DESIGN_SYSTEM.md - Complete design system reference
2. tasks/TASK_XXX_ENHANCED.md - Detailed task specifications
3. PROGRESS.md - What's already complete

**Technical Stack:**
- Backend: FastAPI (Python)
- Frontend: HTMX + Tailwind CSS (no React/Vue)
- Templates: Jinja2
- Database: SQLAlchemy (async)
- Design: Server-rendered HTML with HTMX for interactivity

**Requirements:**
- Follow the design system exactly (fonts, colors, components)
- Use HTMX for all interactions (no page reloads)
- Mobile responsive
- Return HTML fragments for HTMX endpoints (not JSON)

[Add specific implementation requests]

Please confirm you understand the design system, then I'll provide more details.
```

---

## 📋 Task-Specific Quick Prompts

### For TASK_011 (Chat API):
```
Build TASK_011 Chat API. Read: docs/DESIGN_SYSTEM.md, tasks/TASK_011_ENHANCED.md. Create FastAPI router returning HTML for HTMX. Integrate with state machine. Follow design system.
```

### For Dashboard Base:
```
Build Dashboard Base Layout. Read: docs/DESIGN_SYSTEM.md, tasks/DASHBOARD_BASE_ENHANCED.md. Create dashboard template with sidebar, navigation, responsive layout. Use glass morphism and gradient buttons from design system.
```

### For TASK_012 (Appointments):
```
Build TASK_012 Appointment List. Read: docs/DESIGN_SYSTEM.md, tasks/TASK_012_ENHANCED.md. Extends dashboard base. Day/week views, filters, status badges (trust-100 confirmed, yellow-100 pending). HTMX interactions.
```

---

## 🔧 Troubleshooting Prompts

### If LLM Doesn't Follow Design System:

```markdown
STOP. You're using generic design patterns (Inter font, standard blue colors).

This project has a CUSTOM design system. Please:

1. Read docs/DESIGN_SYSTEM.md in full
2. Use ONLY these fonts: Newsreader (serif), DM Sans (sans)
3. Use ONLY these colors: medical/calm/trust palettes (defined in DESIGN_SYSTEM.md)
4. Copy button/card patterns EXACTLY from DESIGN_SYSTEM.md

Do not use:
- ❌ Inter, Roboto, Arial fonts
- ❌ Generic Tailwind colors (blue-500, gray-500)
- ❌ Standard rounded corners (use rounded-2xl or rounded-3xl)
- ❌ Solid backgrounds (use gradients or glass morphism)

Please re-read DESIGN_SYSTEM.md and regenerate following the exact patterns.
```

### If LLM Can't Find Files:

```markdown
The files you need are in these exact locations:

- docs/DESIGN_SYSTEM.md (master design reference)
- tasks/TASK_[NUMBER]_ENHANCED.md (task specifications)
- PROGRESS.md (completion status)
- HANDOFF_GUIDE.md (switching guide)

Please use your file reading capability to access these files. They contain:
- Complete design patterns
- Working code examples
- Implementation details
- Testing instructions

Try reading docs/DESIGN_SYSTEM.md first and confirm what you see.
```

---

## 📝 After Completing a Task

### Update Prompt for Next Task:

```markdown
Task complete! Now update PROGRESS.md:

Change this line:
| TASK_[NUMBER] [Name] | ⬜ TODO | - | - | - |

To:
| TASK_[NUMBER] [Name] | ✅ DONE | [ChatGPT Codex/Claude/etc] | 2025-12-11 | [Brief note about implementation] |

Then tell me what's next. Check PROGRESS.md for the next TODO task.
```

---

## 🎯 Best Practices

### When Switching TO ChatGPT:
- ✅ Be specific about task number
- ✅ Mention design system file
- ✅ Provide context about what's complete
- ✅ Include testing instructions

### When Switching TO Claude:
- ✅ Use "Read tool" language
- ✅ Mention file operations (Read/Write/Edit)
- ✅ Reference specific file paths
- ✅ Ask Claude to confirm what it reads

### When Switching BACK:
- ✅ State what the other LLM completed
- ✅ Mention any issues encountered
- ✅ Update PROGRESS.md status
- ✅ Include git status if relevant

---

## 🚨 Emergency Recovery Prompt

### If Design System Gets Lost:

```markdown
EMERGENCY: Design system reference needed.

The master design file is at: docs/DESIGN_SYSTEM.md

If that's not accessible, core design principles are:

**Typography:**
```html
<link href="https://fonts.googleapis.com/css2?family=Newsreader:wght@400;600;700&family=DM+Sans:wght@400;500;600;700&display=swap">
```
- Headers: font-serif (Newsreader)
- Body: font-sans (DM Sans)

**Colors (Tailwind):**
```javascript
colors: {
    medical: { 50: '#f0f9ff', 600: '#0284c7', 700: '#0369a1' },
    calm: { 50: '#f8fafc', 600: '#475569', 800: '#1e293b' },
    trust: { 50: '#ecfdf5', 500: '#10b981', 600: '#059669' }
}
```

**Primary Button:**
```html
<button class="px-6 py-3.5 bg-gradient-to-r from-medical-600 to-medical-700 text-white rounded-2xl font-semibold hover:shadow-lg">
```

Working examples in: tasks/TASK_010_ENHANCED.md (completed chat UI)

Please restore design system consistency.
```

---

## 📚 Additional Resources

**Full Documentation:**
- [DESIGN_SYSTEM.md](../docs/DESIGN_SYSTEM.md) - Master reference
- [HANDOFF_GUIDE.md](../HANDOFF_GUIDE.md) - Detailed switching guide
- [REMAINING_TASKS_SUMMARY.md](REMAINING_TASKS_SUMMARY.md) - Quick patterns

**Completed Examples:**
- [TASK_010_ENHANCED.md](TASK_010_ENHANCED.md) - Working chat UI (reference for design)
- static/css/chat.css - All animation keyframes

**Git Commands:**
```bash
# Check status
git status

# See what changed
git diff

# Commit after task complete
git add .
git commit -m "feat: Complete TASK_XXX [task name]"
```

---

## ✅ Success Checklist

Before switching away:
- [ ] Current task status clear (complete/partial/blocked)
- [ ] Files created are committed or documented
- [ ] PROGRESS.md updated
- [ ] Any issues noted for next LLM

After switching back:
- [ ] Read DESIGN_SYSTEM.md to refresh context
- [ ] Check PROGRESS.md for latest status
- [ ] Review what previous LLM completed
- [ ] Verify design consistency

---

**Last Updated:** 2025-12-11
**Maintained For:** Seamless switching between Claude Code, ChatGPT Codex, and any LLM
**Project:** 360 Receptionist
