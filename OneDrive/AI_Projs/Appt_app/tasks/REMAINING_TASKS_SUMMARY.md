# Remaining UI Tasks - Enhanced with Design System

All tasks below use the **Soft Medical + Modern Editorial** aesthetic defined in [DESIGN_SYSTEM.md](../docs/DESIGN_SYSTEM.md)

## Quick Reference Links
- **Fonts**: Newsreader (serif) + DM Sans (sans)
- **Colors**: medical/calm/trust palettes
- **Components**: See DESIGN_SYSTEM.md
- **Animations**: slide-in, fade-in-up, check-mark
- **Base Templates**: base.html, dashboard/base.html

---

## TASK_012: Appointment List (ENHANCED)

**File**: `tasks/TASK_012_ENHANCED.md`
**Time**: 3h | **Extends**: dashboard/base.html

### Design Patterns to Use:
- **Cards**: `.dashboard-card` for appointment rows
- **Status Badges**: trust-100 (confirmed), yellow-100 (pending), red-100 (cancelled)
- **Filters**: Buttons with `border-2 border-calm-300` style
- **Table**: Hover rows with `hover:bg-medical-50/30`

### Key Components:
1. Day/Week toggle (button group)
2. Filter dropdowns (provider, status, visit type)
3. Appointment cards/rows with patient info
4. Quick actions (check-in, cancel, reschedule buttons)
5. Time slots visualization

---

## TASK_013: Lead List & Kanban (ENHANCED)

**File**: `tasks/TASK_013_ENHANCED.md`
**Time**: 3h | **Extends**: dashboard/base.html

### Design Patterns:
- **Kanban Columns**: Glass cards with `bg-white/80 backdrop-blur-xl`
- **Lead Cards**: Smaller versions of dashboard-card with drag handles
- **Pipeline Stages**: Color-coded headers (medical-600, trust-600, etc.)
- **Drag Indicator**: Dotted border on hover

### Key Components:
1. List/Kanban view toggle
2. Lead cards (draggable in Kanban)
3. Stage columns (New, Contact Attempted, Qualified, Converted, Discarded)
4. Lead detail slide-over panel
5. Quick action buttons

---

## TASK_014: Manual Booking (ENHANCED)

**File**: `tasks/TASK_014_ENHANCED.md`
**Time**: 2h | **Extends**: dashboard/base.html

### Design Patterns:
- **Step Indicator**: Circles with gradients, connecting lines
- **Patient Search**: Autocomplete with medical-500 highlights
- **Reuse**: Slot picker from chat (chat/components/slot_picker.html)
- **Confirmation**: Similar to chat confirmation but dashboard-styled

### Key Components:
1. Multi-step wizard (Patient → Visit Type → Time → Confirm)
2. Patient search/quick-add
3. Visit type selector (cards with icons)
4. Slot picker (reused from chat)
5. Booking summary

---

## TASK_015: Embeddable Widget (ENHANCED)

**File**: `tasks/TASK_015_ENHANCED.md`
**Time**: 2h | **Standalone JS**

### Design Patterns:
- **Floating Button**: Gradient circle with pulse effect
- **Chat Window**: Slides up from bottom-right
- **iframe**: Loads standalone.html in isolation
- **Close/Minimize**: Icon buttons with smooth transitions

### Key Components:
1. widget.js (creates iframe, handles open/close)
2. Floating action button (FAB)
3. Chat iframe container
4. Embed code generator
5. Cross-origin configuration

---

## TASK_017: Task Management (ENHANCED)

**File**: `tasks/TASK_017_ENHANCED.md`
**Time**: 2h | **Extends**: dashboard/base.html

### Design Patterns:
- **Task Cards**: Checkbox + title + due date + assignee
- **Overdue**: Red accent border
- **Due Today**: Yellow accent
- **Completed**: Strikethrough with green checkmark animation

### Key Components:
1. Task list (grouped by: Overdue, Today, Upcoming)
2. Create task modal
3. Task detail slide-over
4. Completion checkbox with animation
5. Link to leads/patients

---

## TASK_018: Patient List (ENHANCED)

**File**: `tasks/TASK_018_ENHANCED.md`
**Time**: 2h | **Extends**: dashboard/base.html

### Design Patterns:
- **Search Bar**: Large, prominent with icon
- **Patient Cards/Rows**: Avatar + name + contact + insurance
- **Detail Panel**: Slide-over with tabs (Demographics, Visits, Notes)
- **Quick Actions**: Gradient button for "Book Appointment"

### Key Components:
1. Search bar with filters
2. Patient list table/cards
3. Patient detail slide-over
4. Visit history timeline
5. Quick booking button

---

## Universal Design Guidelines

### All Dashboard Pages Must Have:

1. **Page Header**:
```html
<div class="flex items-center justify-between mb-6">
    <h3 class="font-serif text-2xl font-bold text-calm-800">Page Title</h3>
    <button class="px-6 py-3 bg-gradient-to-r from-medical-600 to-medical-700...">
        Primary Action
    </button>
</div>
```

2. **Filter Bar**:
```html
<div class="bg-white rounded-2xl shadow-sm border border-calm-100 p-4 mb-6">
    <div class="flex flex-wrap gap-3">
        <!-- Filter buttons/dropdowns -->
    </div>
</div>
```

3. **Content Cards**:
```html
<div class="dashboard-card">
    <!-- Content -->
</div>
```

4. **Empty States**:
```html
<div class="text-center py-12">
    <div class="w-16 h-16 bg-calm-100 rounded-2xl mx-auto mb-4 flex items-center justify-center">
        <svg><!-- Icon --></svg>
    </div>
    <h4 class="font-serif text-lg font-semibold text-calm-800 mb-2">No Items Found</h4>
    <p class="text-calm-500 mb-4">Description</p>
    <button class="px-6 py-3 bg-gradient-to-r from-medical-600 to-medical-700...">
        Create First Item
    </button>
</div>
```

5. **Loading States**:
```html
<div class="flex items-center justify-center py-12">
    <div class="flex space-x-2">
        <div class="w-3 h-3 bg-medical-500 rounded-full animate-bounce-slow"></div>
        <div class="w-3 h-3 bg-medical-600 rounded-full animate-bounce-slow" style="animation-delay: 150ms;"></div>
        <div class="w-3 h-3 bg-medical-700 rounded-full animate-bounce-slow" style="animation-delay: 300ms;"></div>
    </div>
</div>
```

---

## Color Coding by Feature

| Feature | Primary Color | Use For |
|---------|--------------|---------|
| Appointments | `medical-600` | Buttons, badges, highlights |
| Leads | `trust-600` | Buttons, badges, pipeline stages |
| Patients | `medical-700` | Buttons, badges, accents |
| Tasks | `yellow-600` | Due dates, warnings |
| Success/Confirmed | `trust-500` | Status badges, confirmations |
| Cancelled/Error | `red-500` | Status badges, errors |

---

## HTMX Patterns for All Pages

### List/Grid Views:
```html
<div id="items-container"
     hx-get="/dashboard/items"
     hx-trigger="load"
     hx-swap="innerHTML">
    <!-- Items loaded here -->
</div>
```

### Filters:
```html
<select hx-get="/dashboard/items"
        hx-target="#items-container"
        hx-include="[name='status'],[name='provider']">
    <option>All</option>
</select>
```

### Modals/Slide-overs:
```html
<button hx-get="/dashboard/item/123/detail"
        hx-target="#detail-panel"
        hx-swap="innerHTML">
    View Details
</button>
```

---

## Implementation Order

For any LLM continuing this work:

1. **Read DESIGN_SYSTEM.md** - Get color codes, fonts, components
2. **Review TASK_010_ENHANCED.md** - See working chat UI examples
3. **Review DASHBOARD_BASE_ENHANCED.md** - Get dashboard layout
4. **Build specific task** - Follow patterns from design system
5. **Test responsive** - Mobile, tablet, desktop
6. **Verify consistency** - Fonts, colors, animations match

---

**All design system files reference the same aesthetic:**
- Newsreader serif for headers
- DM Sans for body text
- medical/calm/trust color palettes
- Glass morphism effects
- Cubic-bezier animations
- Rounded-2xl/3xl corners
- Shadow-lg with color tints

**Created:** 2025-12-11
**For use by:** Any LLM (Claude, GPT, etc.)
