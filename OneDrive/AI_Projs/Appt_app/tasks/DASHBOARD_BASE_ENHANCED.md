# Dashboard Base Layout (ENHANCED)

**Status:** TODO
**Estimated Time:** 1.5 hours
**Dependencies:** None (Foundation for all dashboard tasks)
**Output Files:**
- `src/app/templates/dashboard/base.html`
- `src/app/templates/dashboard/components/sidebar.html`
- `static/css/dashboard.css`
**Design Reference:** [DESIGN_SYSTEM.md](../docs/DESIGN_SYSTEM.md)

---

## Context

Create the base dashboard layout that all staff views will extend. Uses the same "Soft Medical + Modern Editorial" aesthetic as the chat UI, with a professional sidebar navigation and responsive design.

---

## Requirements

1. Sidebar navigation with icons
2. Top header with user profile/logout
3. Main content area (responsive)
4. Mobile-friendly (collapsible sidebar)
5. Consistent with chat UI design system
6. HTMX for navigation (no page reloads)

---

## File Structure

```
src/app/templates/dashboard/
├── base.html                 # Main dashboard layout
├── components/
│   ├── sidebar.html          # Navigation sidebar
│   ├── header.html           # Top header bar
│   └── user_menu.html        # User dropdown
```

---

## Implementation

### 1. Dashboard Base Template

**File:** `src/app/templates/dashboard/base.html`

```html
{% extends "base.html" %}

{% block title %}{% block page_title %}Dashboard{% endblock %} - 360 Receptionist{% endblock %}

{% block content %}
<div class="flex h-screen bg-gradient-to-br from-calm-50 via-medical-50 to-trust-50 overflow-hidden">

    <!-- Sidebar -->
    <aside id="sidebar"
           class="w-64 bg-white/80 backdrop-blur-xl border-r border-calm-200/50
                  flex flex-col shadow-xl shadow-calm-900/5
                  transition-transform duration-300
                  lg:translate-x-0 -translate-x-full fixed lg:static inset-y-0 left-0 z-40">
        {% include "dashboard/components/sidebar.html" %}
    </aside>

    <!-- Overlay for mobile -->
    <div id="sidebar-overlay"
         class="fixed inset-0 bg-calm-900/50 backdrop-blur-sm z-30 lg:hidden hidden"
         onclick="toggleSidebar()"></div>

    <!-- Main Content Area -->
    <div class="flex-1 flex flex-col overflow-hidden">

        <!-- Top Header -->
        <header class="bg-white/60 backdrop-blur-xl border-b border-calm-200/50 shadow-sm">
            {% include "dashboard/components/header.html" %}
        </header>

        <!-- Page Content -->
        <main class="flex-1 overflow-y-auto custom-scrollbar">
            <div class="max-w-7xl mx-auto p-6 space-y-6">
                <!-- Page-specific content injected here -->
                {% block page_content %}
                <div class="text-center py-12">
                    <p class="text-calm-400">Content goes here</p>
                </div>
                {% endblock %}
            </div>
        </main>
    </div>
</div>

<!-- Mobile Sidebar Toggle Script -->
<script>
    function toggleSidebar() {
        const sidebar = document.getElementById('sidebar');
        const overlay = document.getElementById('sidebar-overlay');

        sidebar.classList.toggle('-translate-x-full');
        overlay.classList.toggle('hidden');
    }

    // Close sidebar on mobile when clicking nav link
    document.addEventListener('htmx:afterSwap', function() {
        if (window.innerWidth < 1024) {
            toggleSidebar();
        }
    });
</script>
{% endblock %}
```

---

### 2. Sidebar Navigation

**File:** `src/app/templates/dashboard/components/sidebar.html`

```html
<!-- Logo/Branding -->
<div class="p-6 border-b border-calm-100">
    <div class="flex items-center space-x-3">
        <div class="w-10 h-10 bg-gradient-to-br from-medical-600 to-medical-700 rounded-2xl
                    flex items-center justify-center shadow-lg shadow-medical-500/30">
            <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                      d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z"/>
            </svg>
        </div>
        <div>
            <h1 class="font-serif text-lg font-bold text-calm-800">360 Receptionist</h1>
            <p class="text-xs text-calm-500 font-medium">Staff Dashboard</p>
        </div>
    </div>
</div>

<!-- Navigation Menu -->
<nav class="flex-1 p-4 space-y-2 overflow-y-auto custom-scrollbar">

    <!-- Dashboard Home -->
    <a href="/dashboard"
       class="nav-link group flex items-center space-x-3 px-4 py-3 rounded-xl
              text-calm-700 hover:bg-medical-50 hover:text-medical-700
              transition-all duration-200"
       hx-get="/dashboard"
       hx-target="main"
       hx-push-url="true">
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6"/>
        </svg>
        <span class="font-medium">Dashboard</span>
    </a>

    <!-- Appointments -->
    <a href="/dashboard/appointments"
       class="nav-link group flex items-center space-x-3 px-4 py-3 rounded-xl
              text-calm-700 hover:bg-medical-50 hover:text-medical-700
              transition-all duration-200"
       hx-get="/dashboard/appointments"
       hx-target="main"
       hx-push-url="true">
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z"/>
        </svg>
        <span class="font-medium">Appointments</span>
        <span class="ml-auto bg-medical-100 text-medical-700 px-2 py-0.5 rounded-lg text-xs font-semibold">
            12
        </span>
    </a>

    <!-- Leads -->
    <a href="/dashboard/leads"
       class="nav-link group flex items-center space-x-3 px-4 py-3 rounded-xl
              text-calm-700 hover:bg-medical-50 hover:text-medical-700
              transition-all duration-200"
       hx-get="/dashboard/leads"
       hx-target="main"
       hx-push-url="true">
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z"/>
        </svg>
        <span class="font-medium">Leads</span>
        <span class="ml-auto bg-trust-100 text-trust-700 px-2 py-0.5 rounded-lg text-xs font-semibold">
            8
        </span>
    </a>

    <!-- Patients -->
    <a href="/dashboard/patients"
       class="nav-link group flex items-center space-x-3 px-4 py-3 rounded-xl
              text-calm-700 hover:bg-medical-50 hover:text-medical-700
              transition-all duration-200"
       hx-get="/dashboard/patients"
       hx-target="main"
       hx-push-url="true">
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"/>
        </svg>
        <span class="font-medium">Patients</span>
    </a>

    <!-- Divider -->
    <div class="py-2">
        <div class="border-t border-calm-200"></div>
    </div>

    <!-- New Booking -->
    <a href="/dashboard/booking/new"
       class="nav-link group flex items-center space-x-3 px-4 py-3 rounded-xl
              bg-gradient-to-r from-medical-600 to-medical-700 text-white
              hover:from-medical-700 hover:to-medical-800
              shadow-lg shadow-medical-600/30
              transition-all duration-200"
       hx-get="/dashboard/booking/new"
       hx-target="main"
       hx-push-url="true">
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M12 4v16m8-8H4"/>
        </svg>
        <span class="font-semibold">New Booking</span>
    </a>

    <!-- Tasks -->
    <a href="/dashboard/tasks"
       class="nav-link group flex items-center space-x-3 px-4 py-3 rounded-xl
              text-calm-700 hover:bg-medical-50 hover:text-medical-700
              transition-all duration-200"
       hx-get="/dashboard/tasks"
       hx-target="main"
       hx-push-url="true">
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4"/>
        </svg>
        <span class="font-medium">Tasks</span>
        <span class="ml-auto bg-yellow-100 text-yellow-700 px-2 py-0.5 rounded-lg text-xs font-semibold">
            5
        </span>
    </a>

</nav>

<!-- Footer / Practice Selector -->
<div class="p-4 border-t border-calm-100">
    <div class="bg-calm-50 rounded-xl p-3">
        <p class="text-xs font-medium text-calm-500 mb-1">Active Practice</p>
        <div class="flex items-center space-x-2">
            <div class="w-8 h-8 bg-medical-100 rounded-lg flex items-center justify-center">
                <svg class="w-4 h-4 text-medical-700" fill="currentColor" viewBox="0 0 20 20">
                    <path d="M10.707 2.293a1 1 0 00-1.414 0l-7 7a1 1 0 001.414 1.414L4 10.414V17a1 1 0 001 1h2a1 1 0 001-1v-2a1 1 0 011-1h2a1 1 0 011 1v2a1 1 0 001 1h2a1 1 0 001-1v-6.586l.293.293a1 1 0 001.414-1.414l-7-7z"/>
                </svg>
            </div>
            <div class="flex-1 min-w-0">
                <p class="text-sm font-semibold text-calm-800 truncate">{{ practice.name|default('Demo Clinic') }}</p>
            </div>
        </div>
    </div>
</div>
```

---

### 3. Top Header

**File:** `src/app/templates/dashboard/components/header.html`

```html
<div class="flex items-center justify-between px-6 py-4">

    <!-- Mobile Menu Toggle -->
    <button onclick="toggleSidebar()"
            class="lg:hidden w-10 h-10 bg-white rounded-xl flex items-center justify-center
                   border-2 border-calm-200 hover:border-medical-500 transition-colors">
        <svg class="w-5 h-5 text-calm-700" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16"/>
        </svg>
    </button>

    <!-- Page Title -->
    <div class="flex-1 lg:block hidden">
        <h2 class="font-serif text-2xl font-bold text-calm-800">
            {% block page_title %}Dashboard{% endblock %}
        </h2>
    </div>

    <!-- Right Side: Search + Notifications + User -->
    <div class="flex items-center space-x-4">

        <!-- Search (optional) -->
        <div class="hidden md:block">
            <div class="relative">
                <input type="text"
                       placeholder="Search..."
                       class="w-64 pl-10 pr-4 py-2 border-2 border-calm-200 rounded-xl
                              focus:border-medical-500 focus:ring-4 focus:ring-medical-500/20 focus:outline-none
                              transition-all">
                <svg class="w-5 h-5 text-calm-400 absolute left-3 top-2.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                          d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
                </svg>
            </div>
        </div>

        <!-- Notifications -->
        <button class="relative w-10 h-10 bg-white rounded-xl flex items-center justify-center
                       border-2 border-calm-200 hover:border-medical-500 transition-colors">
            <svg class="w-5 h-5 text-calm-700" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                      d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9"/>
            </svg>
            <!-- Notification Badge -->
            <span class="absolute -top-1 -right-1 w-5 h-5 bg-red-500 text-white text-xs
                         rounded-full flex items-center justify-center font-bold">3</span>
        </button>

        <!-- User Menu -->
        <div class="relative">
            <button class="flex items-center space-x-3 bg-white rounded-xl px-3 py-2
                           border-2 border-calm-200 hover:border-medical-500 transition-colors">
                <div class="w-8 h-8 bg-gradient-to-br from-medical-600 to-medical-700 rounded-lg
                            flex items-center justify-center">
                    <span class="text-white font-semibold text-sm">{{ user.initials|default('AD') }}</span>
                </div>
                <div class="hidden md:block text-left">
                    <p class="text-sm font-semibold text-calm-800">{{ user.name|default('Admin User') }}</p>
                    <p class="text-xs text-calm-500">{{ user.role|default('Staff') }}</p>
                </div>
                <svg class="w-4 h-4 text-calm-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"/>
                </svg>
            </button>

            <!-- Dropdown Menu (implement with Alpine.js or HTMX) -->
        </div>
    </div>
</div>
```

---

### 4. Custom Dashboard CSS

**File:** `static/css/dashboard.css`

```css
/* Dashboard-specific styles */

/* Active nav link */
.nav-link.active {
    @apply bg-medical-100 text-medical-700 font-semibold;
}

/* Smooth transitions */
.nav-link {
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
}

/* Custom scrollbar for sidebar */
.custom-scrollbar {
    scrollbar-width: thin;
    scrollbar-color: #cbd5e1 transparent;
}

.custom-scrollbar::-webkit-scrollbar {
    width: 6px;
}

.custom-scrollbar::-webkit-scrollbar-track {
    background: transparent;
}

.custom-scrollbar::-webkit-scrollbar-thumb {
    background: linear-gradient(to bottom, #cbd5e1, #94a3b8);
    border-radius: 3px;
}

/* Card hover effects for dashboard cards */
.dashboard-card {
    @apply bg-white rounded-2xl shadow-lg shadow-calm-200/50 border border-calm-100 p-6;
    @apply hover:shadow-xl hover:shadow-medical-600/10 transition-shadow duration-300;
}

/* Stat card */
.stat-card {
    @apply bg-gradient-to-br from-white to-calm-50 rounded-2xl p-6;
    @apply border-2 border-calm-100 hover:border-medical-200 transition-colors;
}

/* Mobile sidebar transitions */
@media (max-width: 1024px) {
    #sidebar {
        transition: transform 0.3s cubic-bezier(0.16, 1, 0.3, 1);
    }
}
```

---

## Usage Example

Other dashboard pages extend this base:

```html
{% extends "dashboard/base.html" %}

{% block page_title %}Appointments{% endblock %}

{% block page_content %}
<div class="space-y-6">
    <h3 class="font-serif text-xl font-bold text-calm-800">Today's Appointments</h3>

    <!-- Your page content here -->
</div>
{% endblock %}
```

---

## Router Setup

**File:** `src/app/routers/dashboard.py`

```python
from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db

router = APIRouter(prefix="/dashboard", tags=["dashboard"])
templates = Jinja2Templates(directory="src/app/templates")


@router.get("", response_class=HTMLResponse)
async def dashboard_home(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """Dashboard home page"""
    context = {
        "request": request,
        "practice": {"name": "Demo Clinic"},
        "user": {"name": "Admin User", "initials": "AU", "role": "Staff"}
    }
    return templates.TemplateResponse(
        "dashboard/home.html",
        context
    )
```

**Register in `main.py`:**
```python
from app.routers import dashboard
app.include_router(dashboard.router)
```

---

## Verification Checklist

- [ ] Sidebar displays all navigation links
- [ ] Mobile sidebar toggles correctly
- [ ] HTMX navigation works (no page reloads)
- [ ] Active link highlights properly
- [ ] Header shows user info and notifications
- [ ] Responsive at 768px, 1024px, 1280px
- [ ] Scrollbars are styled consistently
- [ ] Colors match design system (medical/calm/trust)
- [ ] Fonts use Newsreader + DM Sans

---

## Next Steps

Use this base layout for:
- TASK_012: Appointment List
- TASK_013: Lead List & Kanban
- TASK_014: Manual Booking
- TASK_017: Task Management
- TASK_018: Patient List

---

*Design System: Soft Medical + Modern Editorial aesthetic*
*Created: 2025-12-11*
