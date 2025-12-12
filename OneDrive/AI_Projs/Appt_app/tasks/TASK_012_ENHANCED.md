# TASK_012: Appointment List View (ENHANCED)

**Status:** TODO
**Estimated Time:** 3 hours
**Dependencies:** Dashboard Base Layout
**Output Files:**
- `src/app/templates/dashboard/appointments.html`
- `src/app/templates/dashboard/components/appointment_card.html`
- `src/app/routers/appointments.py` (API endpoints)
**Design Reference:** [DESIGN_SYSTEM.md](../docs/DESIGN_SYSTEM.md)
**LLM:** ChatGPT Codex or Claude

---

## Context

Create the appointment list view for staff to see all booked appointments. This is the primary view where staff manage their daily schedule - checking patients in, canceling, or rescheduling appointments.

**Aesthetic:** Soft Medical + Modern Editorial (same as chat UI)

---

## Requirements

1. **Day View** (default: today's appointments)
2. **Week View** option (toggle)
3. **Filters** by status, provider, visit type
4. **Quick Actions** on each appointment:
   - Check-in button
   - Cancel button
   - Reschedule button
   - View patient details
5. **Status Management** (pending → confirmed → checked_in → completed)
6. **HTMX** for all interactions (no page reloads)
7. **Mobile Responsive**

---

## Design Patterns

### Colors
- **Confirmed**: `bg-trust-100 text-trust-700` (green)
- **Pending**: `bg-yellow-100 text-yellow-700`
- **Checked In**: `bg-medical-100 text-medical-700` (blue)
- **Completed**: `bg-calm-100 text-calm-500` (gray)
- **Cancelled**: `bg-red-100 text-red-700`

### Components
- **Cards**: `.dashboard-card` from DESIGN_SYSTEM.md
- **Buttons**: Gradient primary, outlined secondary
- **Time Slots**: Timeline visualization with colored dots

---

## Implementation

### 1. Main Appointments Page

**File:** `src/app/templates/dashboard/appointments.html`

```html
{% extends "dashboard/base.html" %}

{% block page_title %}Appointments{% endblock %}

{% block page_content %}
<div class="space-y-6">

    <!-- Page Header -->
    <div class="flex items-center justify-between">
        <div>
            <h3 class="font-serif text-2xl font-bold text-calm-800">Appointments</h3>
            <p class="text-calm-500 mt-1">Manage your practice schedule</p>
        </div>
        <a href="/dashboard/booking/new"
           class="px-6 py-3.5 bg-gradient-to-r from-medical-600 to-medical-700 text-white rounded-2xl font-semibold
                  hover:from-medical-700 hover:to-medical-800 hover:shadow-lg hover:shadow-medical-600/30
                  transition-all duration-200">
            <span class="flex items-center space-x-2">
                <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
                </svg>
                <span>New Booking</span>
            </span>
        </a>
    </div>

    <!-- Filters & Controls -->
    <div class="bg-white rounded-2xl shadow-sm border border-calm-100 p-4">
        <div class="flex flex-wrap items-center gap-4">

            <!-- View Toggle: Day/Week -->
            <div class="flex bg-calm-100 rounded-xl p-1">
                <button class="px-4 py-2 rounded-lg bg-white text-medical-700 font-semibold shadow-sm"
                        hx-get="/dashboard/appointments?view=day"
                        hx-target="#appointments-container"
                        hx-swap="innerHTML">
                    Day
                </button>
                <button class="px-4 py-2 rounded-lg text-calm-600 font-medium hover:text-medical-700 transition-colors"
                        hx-get="/dashboard/appointments?view=week"
                        hx-target="#appointments-container"
                        hx-swap="innerHTML">
                    Week
                </button>
            </div>

            <!-- Date Picker -->
            <div class="flex items-center space-x-2">
                <button class="w-10 h-10 border-2 border-calm-300 rounded-xl hover:border-medical-500 transition-colors">
                    <svg class="w-5 h-5 mx-auto text-calm-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/>
                    </svg>
                </button>
                <input type="date"
                       value="{{ selected_date|default('2025-12-11') }}"
                       class="px-4 py-2 border-2 border-calm-200 rounded-xl focus:border-medical-500 focus:outline-none"
                       hx-get="/dashboard/appointments"
                       hx-target="#appointments-container"
                       hx-trigger="change">
                <button class="w-10 h-10 border-2 border-calm-300 rounded-xl hover:border-medical-500 transition-colors">
                    <svg class="w-5 h-5 mx-auto text-calm-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"/>
                    </svg>
                </button>
                <button class="px-4 py-2 border-2 border-calm-300 rounded-xl text-calm-700 font-medium hover:border-medical-500 transition-colors"
                        hx-get="/dashboard/appointments?date=today"
                        hx-target="#appointments-container">
                    Today
                </button>
            </div>

            <!-- Divider -->
            <div class="h-8 w-px bg-calm-200"></div>

            <!-- Status Filter -->
            <select name="status"
                    class="px-4 py-2 border-2 border-calm-200 rounded-xl focus:border-medical-500 focus:outline-none"
                    hx-get="/dashboard/appointments"
                    hx-target="#appointments-container"
                    hx-include="[name='provider'],[name='visit_type']">
                <option value="">All Statuses</option>
                <option value="pending">Pending</option>
                <option value="confirmed">Confirmed</option>
                <option value="checked_in">Checked In</option>
                <option value="completed">Completed</option>
                <option value="cancelled">Cancelled</option>
            </select>

            <!-- Provider Filter -->
            <select name="provider"
                    class="px-4 py-2 border-2 border-calm-200 rounded-xl focus:border-medical-500 focus:outline-none"
                    hx-get="/dashboard/appointments"
                    hx-target="#appointments-container"
                    hx-include="[name='status'],[name='visit_type']">
                <option value="">All Providers</option>
                {% for provider in providers %}
                <option value="{{ provider.id }}">{{ provider.name }}</option>
                {% endfor %}
            </select>

            <!-- Visit Type Filter -->
            <select name="visit_type"
                    class="px-4 py-2 border-2 border-calm-200 rounded-xl focus:border-medical-500 focus:outline-none"
                    hx-get="/dashboard/appointments"
                    hx-target="#appointments-container"
                    hx-include="[name='status'],[name='provider']">
                <option value="">All Types</option>
                {% for vtype in visit_types %}
                <option value="{{ vtype.id }}">{{ vtype.name }}</option>
                {% endfor %}
            </select>

        </div>
    </div>

    <!-- Appointments Container -->
    <div id="appointments-container"
         hx-get="/dashboard/appointments/list"
         hx-trigger="load"
         hx-swap="innerHTML">
        <!-- Appointments loaded here -->
        <div class="flex items-center justify-center py-12">
            <div class="flex space-x-2">
                <div class="w-3 h-3 bg-medical-500 rounded-full animate-bounce-slow"></div>
                <div class="w-3 h-3 bg-medical-600 rounded-full animate-bounce-slow" style="animation-delay: 150ms;"></div>
                <div class="w-3 h-3 bg-medical-700 rounded-full animate-bounce-slow" style="animation-delay: 300ms;"></div>
            </div>
        </div>
    </div>

</div>
{% endblock %}
```

---

### 2. Appointment Card Component

**File:** `src/app/templates/dashboard/components/appointment_card.html`

```html
<div class="dashboard-card group hover:shadow-xl hover:shadow-medical-600/10 transition-shadow">
    <div class="flex items-start justify-between">

        <!-- Time & Provider -->
        <div class="flex items-start space-x-4">
            <!-- Time -->
            <div class="text-center">
                <p class="font-serif text-2xl font-bold text-medical-700">{{ appointment.start_time|time('%I') }}</p>
                <p class="text-sm text-calm-500">{{ appointment.start_time|time('%M %p') }}</p>
            </div>

            <!-- Appointment Details -->
            <div class="flex-1">
                <div class="flex items-center space-x-2 mb-2">
                    <h4 class="font-serif text-lg font-semibold text-calm-800">
                        {{ appointment.patient.first_name }} {{ appointment.patient.last_name }}
                    </h4>
                    <!-- Status Badge -->
                    {% if appointment.status == 'confirmed' %}
                    <span class="px-3 py-1 bg-trust-100 text-trust-700 rounded-xl text-xs font-semibold">
                        Confirmed
                    </span>
                    {% elif appointment.status == 'pending' %}
                    <span class="px-3 py-1 bg-yellow-100 text-yellow-700 rounded-xl text-xs font-semibold">
                        Pending
                    </span>
                    {% elif appointment.status == 'checked_in' %}
                    <span class="px-3 py-1 bg-medical-100 text-medical-700 rounded-xl text-xs font-semibold">
                        Checked In
                    </span>
                    {% elif appointment.status == 'completed' %}
                    <span class="px-3 py-1 bg-calm-100 text-calm-600 rounded-xl text-xs font-semibold">
                        Completed
                    </span>
                    {% elif appointment.status == 'cancelled' %}
                    <span class="px-3 py-1 bg-red-100 text-red-700 rounded-xl text-xs font-semibold">
                        Cancelled
                    </span>
                    {% endif %}
                </div>

                <div class="space-y-1 text-sm text-calm-600">
                    <p class="flex items-center space-x-2">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"/>
                        </svg>
                        <span>{{ appointment.provider.name }}</span>
                    </p>
                    <p class="flex items-center space-x-2">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"/>
                        </svg>
                        <span>{{ appointment.visit_type.name }}</span>
                    </p>
                    <p class="flex items-center space-x-2">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z"/>
                        </svg>
                        <span>{{ appointment.patient.phone }}</span>
                    </p>
                    {% if appointment.notes %}
                    <p class="flex items-start space-x-2 text-calm-500 italic">
                        <svg class="w-4 h-4 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 8h10M7 12h4m1 8l-4-4H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-3l-4 4z"/>
                        </svg>
                        <span>{{ appointment.notes }}</span>
                    </p>
                    {% endif %}
                </div>
            </div>
        </div>

        <!-- Quick Actions -->
        <div class="flex flex-col space-y-2 opacity-0 group-hover:opacity-100 transition-opacity">

            {% if appointment.status == 'confirmed' %}
            <!-- Check In -->
            <button class="px-4 py-2 bg-medical-600 text-white rounded-xl text-sm font-semibold hover:bg-medical-700 transition-colors"
                    hx-post="/dashboard/appointments/{{ appointment.id }}/checkin"
                    hx-target="closest .dashboard-card"
                    hx-swap="outerHTML">
                Check In
            </button>
            {% endif %}

            <!-- Reschedule -->
            <button class="px-4 py-2 border-2 border-calm-300 text-calm-700 rounded-xl text-sm font-semibold hover:border-medical-500 hover:text-medical-700 transition-colors"
                    hx-get="/dashboard/appointments/{{ appointment.id }}/reschedule"
                    hx-target="#modal-container"
                    hx-swap="innerHTML">
                Reschedule
            </button>

            <!-- Cancel -->
            <button class="px-4 py-2 border-2 border-red-300 text-red-700 rounded-xl text-sm font-semibold hover:bg-red-50 transition-colors"
                    hx-post="/dashboard/appointments/{{ appointment.id }}/cancel"
                    hx-confirm="Are you sure you want to cancel this appointment?"
                    hx-target="closest .dashboard-card"
                    hx-swap="outerHTML">
                Cancel
            </button>

            <!-- View Details -->
            <button class="px-4 py-2 border-2 border-calm-300 text-calm-700 rounded-xl text-sm font-semibold hover:border-medical-500 hover:text-medical-700 transition-colors"
                    hx-get="/dashboard/patients/{{ appointment.patient.id }}"
                    hx-target="#detail-panel"
                    hx-swap="innerHTML">
                Details
            </button>
        </div>

    </div>
</div>
```

---

### 3. Empty State

```html
<!-- Show when no appointments -->
<div class="text-center py-12">
    <div class="w-16 h-16 bg-calm-100 rounded-2xl mx-auto mb-4 flex items-center justify-center">
        <svg class="w-8 h-8 text-calm-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z"/>
        </svg>
    </div>
    <h4 class="font-serif text-lg font-semibold text-calm-800 mb-2">No Appointments Today</h4>
    <p class="text-calm-500 mb-4">There are no appointments scheduled for this date.</p>
    <a href="/dashboard/booking/new"
       class="inline-flex items-center px-6 py-3 bg-gradient-to-r from-medical-600 to-medical-700 text-white rounded-2xl font-semibold hover:shadow-lg">
        <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
        </svg>
        Schedule Appointment
    </a>
</div>
```

---

### 4. API Router

**File:** `src/app/routers/appointments.py`

```python
from fastapi import APIRouter, Request, Depends, Form, Query
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import date, datetime
from uuid import UUID

from app.database import get_db
from app.models.appointment import Appointment
from app.models.patient import Patient
from app.models.provider import Provider
from app.models.practice import VisitType

router = APIRouter(prefix="/dashboard/appointments", tags=["appointments"])
templates = Jinja2Templates(directory="src/app/templates")


@router.get("", response_class=HTMLResponse)
async def appointments_page(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """Render appointments page"""
    # Get providers and visit types for filters
    providers = (await db.execute(select(Provider))).scalars().all()
    visit_types = (await db.execute(select(VisitType))).scalars().all()

    context = {
        "request": request,
        "providers": providers,
        "visit_types": visit_types,
        "selected_date": date.today().isoformat()
    }
    return templates.TemplateResponse(
        "dashboard/appointments.html",
        context
    )


@router.get("/list", response_class=HTMLResponse)
async def appointments_list(
    request: Request,
    selected_date: date = Query(default_factory=date.today),
    status: str = Query(None),
    provider_id: UUID = Query(None),
    visit_type_id: UUID = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """Get filtered appointments list"""
    query = select(Appointment).where(
        Appointment.scheduled_start >= datetime.combine(selected_date, datetime.min.time()),
        Appointment.scheduled_start < datetime.combine(selected_date, datetime.max.time())
    )

    if status:
        query = query.where(Appointment.status == status)
    if provider_id:
        query = query.where(Appointment.provider_id == provider_id)
    if visit_type_id:
        query = query.where(Appointment.visit_type_id == visit_type_id)

    query = query.order_by(Appointment.scheduled_start)
    result = await db.execute(query)
    appointments = result.scalars().all()

    context = {
        "request": request,
        "appointments": appointments
    }

    if not appointments:
        return templates.TemplateResponse(
            "dashboard/components/empty_appointments.html",
            context
        )

    # Render appointment cards
    return templates.TemplateResponse(
        "dashboard/components/appointment_list.html",
        context
    )


@router.post("/{appointment_id}/checkin", response_class=HTMLResponse)
async def checkin_appointment(
    request: Request,
    appointment_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Check in a patient"""
    result = await db.execute(
        select(Appointment).where(Appointment.id == appointment_id)
    )
    appointment = result.scalar_one_or_none()

    if appointment:
        appointment.status = "checked_in"
        await db.commit()
        await db.refresh(appointment)

    context = {"request": request, "appointment": appointment}
    return templates.TemplateResponse(
        "dashboard/components/appointment_card.html",
        context
    )


@router.post("/{appointment_id}/cancel", response_class=HTMLResponse)
async def cancel_appointment(
    request: Request,
    appointment_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Cancel an appointment"""
    result = await db.execute(
        select(Appointment).where(Appointment.id == appointment_id)
    )
    appointment = result.scalar_one_or_none()

    if appointment:
        appointment.status = "cancelled"
        await db.commit()
        await db.refresh(appointment)

    context = {"request": request, "appointment": appointment}
    return templates.TemplateResponse(
        "dashboard/components/appointment_card.html",
        context
    )
```

**Register in `main.py`:**
```python
from app.routers import appointments
app.include_router(appointments.router)
```

---

## Testing

1. Start server: `python run.py`
2. Visit: `http://localhost:8000/dashboard/appointments`
3. Test filters (date, status, provider)
4. Test quick actions (check-in, cancel)
5. Test responsive layout (mobile, tablet, desktop)

---

## Verification Checklist

- [ ] Page loads with today's appointments
- [ ] Date picker changes displayed appointments
- [ ] Status filter works (pending, confirmed, etc.)
- [ ] Provider filter works
- [ ] Visit type filter works
- [ ] Check-in button updates status
- [ ] Cancel button updates status
- [ ] Empty state displays when no appointments
- [ ] Mobile responsive (sidebar collapses)
- [ ] Uses design system colors/fonts
- [ ] Animations smooth (hover effects, transitions)

---

## Next Task

**TASK_014: Manual Booking Interface**

---

*Design: Soft Medical + Modern Editorial | Fonts: Newsreader + DM Sans | Colors: medical/calm/trust*
*Created: 2025-12-11 | For: ChatGPT Codex / Claude*
