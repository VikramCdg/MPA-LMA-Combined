# TASK_012: Appointment List View (Staff Dashboard)

**Status:** TODO  
**Estimated Time:** 3 hours  
**Dependencies:** TASK_001, TASK_002, TASK_010  
**Output Files:** src/app/templates/dashboard/appointments.html, src/app/routers/dashboard.py

---

## Context

Create the appointment list view for the staff dashboard. This is where staff can see all booked appointments - the key feature to "see" appointments after booking.

---

## Prompt

```
Create the appointment list view for 360 Receptionist staff dashboard.

REQUIREMENTS:
1. Day view (default: today)
2. Week view option
3. Filter by status, provider
4. Quick actions: check-in, cancel, reschedule
5. HTMX for all interactions

FILE STRUCTURE:
```
src/app/templates/dashboard/
├── base.html              # Dashboard layout
├── appointments.html      # Appointment list page
├── components/
│   ├── sidebar.html       # Navigation sidebar
│   ├── appointment_row.html
│   ├── appointment_card.html
│   └── filters.html
```

DASHBOARD BASE.HTML:
```html
{% extends "base.html" %}

{% block content %}
<div class="flex h-screen bg-gray-100">
    <!-- Sidebar -->
    {% include "dashboard/components/sidebar.html" %}
    
    <!-- Main Content -->
    <div class="flex-1 flex flex-col overflow-hidden">
        <!-- Header -->
        <header class="bg-white shadow-sm border-b px-6 py-4">
            <div class="flex items-center justify-between">
                <h1 class="text-2xl font-semibold text-gray-800">
                    {% block page_title %}Dashboard{% endblock %}
                </h1>
                <div class="flex items-center space-x-4">
                    <span class="text-gray-600">{{ practice.name }}</span>
                </div>
            </div>
        </header>
        
        <!-- Content Area -->
        <main class="flex-1 overflow-y-auto p-6">
            {% block page_content %}{% endblock %}
        </main>
    </div>
</div>
{% endblock %}
```

SIDEBAR.HTML:
```html
<aside class="w-64 bg-white shadow-sm border-r">
    <div class="p-4 border-b">
        <h2 class="text-lg font-semibold text-gray-800">360 Receptionist</h2>
    </div>
    
    <nav class="p-4 space-y-2">
        <a href="/dashboard/appointments" 
           class="flex items-center px-4 py-2 rounded-lg {% if active == 'appointments' %}bg-blue-50 text-blue-600{% else %}text-gray-600 hover:bg-gray-50{% endif %}">
            <svg class="w-5 h-5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" 
                      d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z"/>
            </svg>
            Appointments
        </a>
        
        <a href="/dashboard/leads" 
           class="flex items-center px-4 py-2 rounded-lg {% if active == 'leads' %}bg-blue-50 text-blue-600{% else %}text-gray-600 hover:bg-gray-50{% endif %}">
            <svg class="w-5 h-5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" 
                      d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z"/>
            </svg>
            Leads
        </a>
        
        <a href="/dashboard/booking" 
           class="flex items-center px-4 py-2 rounded-lg {% if active == 'booking' %}bg-blue-50 text-blue-600{% else %}text-gray-600 hover:bg-gray-50{% endif %}">
            <svg class="w-5 h-5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" 
                      d="M12 6v6m0 0v6m0-6h6m-6 0H6"/>
            </svg>
            New Booking
        </a>
        
        <a href="/dashboard/patients" 
           class="flex items-center px-4 py-2 rounded-lg {% if active == 'patients' %}bg-blue-50 text-blue-600{% else %}text-gray-600 hover:bg-gray-50{% endif %}">
            <svg class="w-5 h-5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" 
                      d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"/>
            </svg>
            Patients
        </a>
    </nav>
</aside>
```

APPOINTMENTS.HTML:
```html
{% extends "dashboard/base.html" %}

{% block page_title %}Appointments{% endblock %}

{% block page_content %}
<div class="space-y-6">
    <!-- Date Navigation & Filters -->
    <div class="bg-white rounded-lg shadow-sm p-4">
        <div class="flex items-center justify-between">
            <!-- Date Navigation -->
            <div class="flex items-center space-x-4">
                <button hx-get="/dashboard/appointments?date={{ prev_date }}"
                        hx-target="#appointment-list"
                        hx-swap="innerHTML"
                        class="p-2 hover:bg-gray-100 rounded-lg">
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/>
                    </svg>
                </button>
                
                <div class="text-center">
                    <h2 class="text-lg font-semibold">{{ display_date }}</h2>
                    <p class="text-sm text-gray-500">{{ appointment_count }} appointments</p>
                </div>
                
                <button hx-get="/dashboard/appointments?date={{ next_date }}"
                        hx-target="#appointment-list"
                        hx-swap="innerHTML"
                        class="p-2 hover:bg-gray-100 rounded-lg">
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"/>
                    </svg>
                </button>
                
                <button hx-get="/dashboard/appointments?date=today"
                        hx-target="#appointment-list"
                        hx-swap="innerHTML"
                        class="px-3 py-1 text-sm bg-blue-100 text-blue-600 rounded-lg hover:bg-blue-200">
                    Today
                </button>
            </div>
            
            <!-- View Toggle -->
            <div class="flex items-center space-x-2">
                <button class="px-3 py-1 text-sm {% if view == 'day' %}bg-gray-200{% endif %} rounded-lg"
                        hx-get="/dashboard/appointments?view=day&date={{ current_date }}"
                        hx-target="#appointment-list">
                    Day
                </button>
                <button class="px-3 py-1 text-sm {% if view == 'week' %}bg-gray-200{% endif %} rounded-lg"
                        hx-get="/dashboard/appointments?view=week&date={{ current_date }}"
                        hx-target="#appointment-list">
                    Week
                </button>
            </div>
            
            <!-- Filters -->
            <div class="flex items-center space-x-2">
                <select name="status" 
                        hx-get="/dashboard/appointments"
                        hx-target="#appointment-list"
                        hx-include="[name='date']"
                        class="px-3 py-2 border rounded-lg text-sm">
                    <option value="">All Statuses</option>
                    <option value="scheduled">Scheduled</option>
                    <option value="confirmed">Confirmed</option>
                    <option value="checked_in">Checked In</option>
                    <option value="completed">Completed</option>
                    <option value="no_show">No Show</option>
                    <option value="cancelled">Cancelled</option>
                </select>
            </div>
        </div>
    </div>
    
    <!-- Appointment List -->
    <div id="appointment-list" class="space-y-3">
        {% if appointments %}
            {% for appt in appointments %}
                {% include "dashboard/components/appointment_card.html" %}
            {% endfor %}
        {% else %}
            <div class="bg-white rounded-lg shadow-sm p-8 text-center text-gray-500">
                <svg class="w-12 h-12 mx-auto mb-4 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" 
                          d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z"/>
                </svg>
                <p>No appointments scheduled for this day.</p>
            </div>
        {% endif %}
    </div>
</div>
{% endblock %}
```

APPOINTMENT_CARD.HTML:
```html
<div class="bg-white rounded-lg shadow-sm p-4 flex items-center justify-between
            {% if appt.status == 'checked_in' %}border-l-4 border-green-500{% endif %}
            {% if appt.status == 'cancelled' %}opacity-50{% endif %}">
    
    <!-- Time & Status -->
    <div class="flex items-center space-x-4">
        <div class="text-center w-20">
            <p class="text-lg font-semibold text-gray-800">
                {{ appt.scheduled_datetime.strftime('%I:%M') }}
            </p>
            <p class="text-xs text-gray-500">
                {{ appt.scheduled_datetime.strftime('%p') }}
            </p>
        </div>
        
        <!-- Status Badge -->
        <span class="px-2 py-1 text-xs rounded-full
            {% if appt.status == 'scheduled' %}bg-blue-100 text-blue-600{% endif %}
            {% if appt.status == 'confirmed' %}bg-green-100 text-green-600{% endif %}
            {% if appt.status == 'checked_in' %}bg-purple-100 text-purple-600{% endif %}
            {% if appt.status == 'completed' %}bg-gray-100 text-gray-600{% endif %}
            {% if appt.status == 'no_show' %}bg-red-100 text-red-600{% endif %}
            {% if appt.status == 'cancelled' %}bg-gray-100 text-gray-400{% endif %}">
            {{ appt.status | replace('_', ' ') | title }}
        </span>
    </div>
    
    <!-- Patient Info -->
    <div class="flex-1 px-4">
        <p class="font-medium text-gray-800">
            {{ appt.patient.first_name }} {{ appt.patient.last_name }}
        </p>
        <p class="text-sm text-gray-500">
            {{ appt.visit_type | replace('_', ' ') | title }} · {{ appt.duration_minutes }} min
        </p>
        {% if appt.reason_for_visit %}
        <p class="text-sm text-gray-400 truncate max-w-md">
            {{ appt.reason_for_visit }}
        </p>
        {% endif %}
    </div>
    
    <!-- Contact -->
    <div class="text-sm text-gray-500 w-40">
        <p>{{ appt.patient.phone_mobile }}</p>
        <p class="text-xs">{{ appt.source }}</p>
    </div>
    
    <!-- Actions -->
    <div class="flex items-center space-x-2">
        {% if appt.status == 'scheduled' or appt.status == 'confirmed' %}
        <button hx-post="/dashboard/appointments/{{ appt.id }}/check-in"
                hx-target="closest div"
                hx-swap="outerHTML"
                class="px-3 py-1 text-sm bg-green-500 text-white rounded-lg hover:bg-green-600">
            Check In
        </button>
        {% endif %}
        
        {% if appt.status not in ['completed', 'cancelled', 'no_show'] %}
        <button hx-get="/dashboard/appointments/{{ appt.id }}/reschedule"
                hx-target="#modal"
                class="px-3 py-1 text-sm border border-gray-300 rounded-lg hover:bg-gray-50">
            Reschedule
        </button>
        
        <button hx-post="/dashboard/appointments/{{ appt.id }}/cancel"
                hx-confirm="Cancel this appointment?"
                hx-target="closest div"
                hx-swap="outerHTML"
                class="px-3 py-1 text-sm text-red-600 hover:bg-red-50 rounded-lg">
            Cancel
        </button>
        {% endif %}
    </div>
</div>
```

ROUTER (src/app/routers/dashboard.py):
```python
from fastapi import APIRouter, Request, Depends, Query
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import date, datetime, timedelta
from uuid import UUID

from app.database import get_db
from app.models import Appointment, Patient, Provider, Practice

router = APIRouter(prefix="/dashboard", tags=["dashboard"])
templates = Jinja2Templates(directory="src/app/templates")


@router.get("/appointments", response_class=HTMLResponse)
async def appointments_page(
    request: Request,
    practice_id: UUID = Query(...),
    date_str: str = Query(None, alias="date"),
    view: str = Query("day"),
    status: str = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Appointment list view.
    """
    # Parse date
    if date_str == "today" or not date_str:
        target_date = date.today()
    else:
        target_date = date.fromisoformat(date_str)
    
    # Get practice
    practice = await db.get(Practice, practice_id)
    
    # Build query
    query = (
        select(Appointment)
        .join(Patient, Appointment.patient_id == Patient.id)
        .where(Appointment.practice_id == practice_id)
        .order_by(Appointment.scheduled_datetime)
    )
    
    # Date filter
    if view == "day":
        query = query.where(func.date(Appointment.scheduled_datetime) == target_date)
    else:  # week
        week_start = target_date - timedelta(days=target_date.weekday())
        week_end = week_start + timedelta(days=6)
        query = query.where(func.date(Appointment.scheduled_datetime) >= week_start)
        query = query.where(func.date(Appointment.scheduled_datetime) <= week_end)
    
    # Status filter
    if status:
        query = query.where(Appointment.status == status)
    
    result = await db.execute(query)
    appointments = result.scalars().all()
    
    # Load patient data for each appointment
    for appt in appointments:
        await db.refresh(appt, ["patient"])
    
    return templates.TemplateResponse(
        "dashboard/appointments.html",
        {
            "request": request,
            "practice": practice,
            "appointments": appointments,
            "appointment_count": len(appointments),
            "current_date": target_date.isoformat(),
            "display_date": target_date.strftime("%A, %B %d, %Y"),
            "prev_date": (target_date - timedelta(days=1)).isoformat(),
            "next_date": (target_date + timedelta(days=1)).isoformat(),
            "view": view,
            "active": "appointments"
        }
    )


@router.post("/appointments/{appointment_id}/check-in", response_class=HTMLResponse)
async def check_in_appointment(
    request: Request,
    appointment_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Mark appointment as checked in."""
    appt = await db.get(Appointment, appointment_id)
    if appt:
        appt.status = "checked_in"
        appt.checked_in_at = datetime.now()
        await db.commit()
        await db.refresh(appt, ["patient"])
    
    return templates.TemplateResponse(
        "dashboard/components/appointment_card.html",
        {"request": request, "appt": appt}
    )


@router.post("/appointments/{appointment_id}/cancel", response_class=HTMLResponse)
async def cancel_appointment(
    request: Request,
    appointment_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Cancel appointment."""
    appt = await db.get(Appointment, appointment_id)
    if appt:
        appt.status = "cancelled"
        appt.cancelled_at = datetime.now()
        await db.commit()
        await db.refresh(appt, ["patient"])
    
    return templates.TemplateResponse(
        "dashboard/components/appointment_card.html",
        {"request": request, "appt": appt}
    )
```

Create complete templates and router code.
```

---

## Verification Checklist

- [ ] Appointments page loads
- [ ] Day navigation works (prev/next)
- [ ] Today button works
- [ ] Appointments display with correct info
- [ ] Status badges show correctly
- [ ] Check-in action updates status
- [ ] Cancel action updates status
- [ ] Empty state displays when no appointments
- [ ] Filter by status works

---

## Test

1. Run seed data to create appointments
2. Start server: `python run.py`
3. Open: http://localhost:8000/dashboard/appointments?practice_id=XXX
4. Verify appointments from seed data appear
5. Book a new appointment via chat
6. Refresh appointments page - new booking should appear

---

## Next Task

After completion, proceed to: **TASK_013: Lead List View**
