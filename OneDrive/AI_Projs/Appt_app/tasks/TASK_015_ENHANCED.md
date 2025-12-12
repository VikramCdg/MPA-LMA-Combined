# TASK_015: Embeddable Chat Widget (ENHANCED)

**Status:** TODO | **Time:** 2h | **Design:** [DESIGN_SYSTEM.md](../docs/DESIGN_SYSTEM.md)
**Files:** `static/js/widget.js`, `static/css/widget.css`
**LLM:** ChatGPT/Claude

## Context
JavaScript widget that practices embed on their websites. Loads chat in iframe with slide-up animation.

## Embed Code
```html
<script src="https://app.360receptionist.com/widget.js"
        data-practice-id="your-practice-id-here"></script>
```

## Key Features
- **Floating Action Button (FAB)**: Gradient circle with pulse animation
- **iframe Chat**: Loads standalone.html
- **Slide-up Animation**: Smooth cubic-bezier transition
- **Mobile Fullscreen**: 100vh on mobile devices
- **CORS Configuration**: Allow embedding on any domain

**See REMAINING_TASKS_SUMMARY.md for full widget.js code**

*Gradient FAB | Pulse animation | iframe isolation | CORS*
