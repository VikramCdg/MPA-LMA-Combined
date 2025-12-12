# TASK_014: Manual Booking Interface

**Status:** TODO  
**Estimated Time:** 2 hours  
**Dependencies:** TASK_007, TASK_008, TASK_012  
**Output Files:** src/app/templates/dashboard/booking.html

---

## Context

Create the interface for staff to manually book appointments. Uses same slot picker and booking service as chat.

---

## Prompt

```
Create the manual booking interface for 360 Receptionist staff dashboard.

REQUIREMENTS:
1. Patient search (existing) or quick-add (new)
2. Visit type selection
3. Slot picker (reuse chat component)
4. Insurance capture
5. Booking confirmation

FLOW:
1. Search or create patient
2. Select visit type
3. Pick available slot
4. Add notes (optional)
5. Confirm booking

BOOKING.HTML:
```html
{% extends "dashboard/base.html" %}

{% block page_title %}New Booking{% endblock %}

{% block page_content %}
<div class="max-w-2xl mx-auto space-y-6">
    
    <!-- Step Indicator -->
    <div class="flex items-center justify-center space-x-4">
        <div class="step" :class="{ 'active': step >= 1 }">1. Patient</div>
        <div class="step-line"></div>
        <div class="step" :class="{ 'active': step >= 2 }">2. Visit Type</div>
        <div class="step-line"></div>
        <div class="step" :class="{ 'active': step >= 3 }">3. Time</div>
        <div class="step-line"></div>
        <div class="step" :class="{ 'active': step >= 4 }">4. Confirm</div>
    </div>
    
    <!-- Form Container -->
    <div id="booking-form" class="bg-white rounded-lg shadow-sm p-6">
        
        <!-- Step 1: Patient Selection -->
        <div id="step-patient">
            <h2 class="text-lg font-semibold mb-4">Select or Add Patient</h2>
            
            <!-- Search Existing -->
            <div class="mb-4">
                <label class="block text-sm font-medium text-gray-700 mb-1">
                    Search Existing Patient
                </label>
                <input type="text" 
                       name="patient_search"
                       placeholder="Search by name or phone..."
                       hx-get="/dashboard/booking/search-patient"
                       hx-trigger="keyup changed delay:300ms"
                       hx-target="#patient-results"
                       class="w-full px-4 py-2 border rounded-lg">
                <div id="patient-results" class="mt-2"></div>
            </div>
            
            <!-- Or Divider -->
            <div class="flex items-center my-4">
                <div class="flex-1 border-t"></div>
                <span class="px-4 text-sm text-gray-500">or add new patient</span>
                <div class="flex-1 border-t"></div>
            </div>
            
            <!-- New Patient Form -->
            <div class="space-y-4">
                <div class="grid grid-cols-2 gap-4">
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-1">First Name</label>
                        <input type="text" name="first_name" class="w-full px-4 py-2 border rounded-lg" required>
                    </div>
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-1">Last Name</label>
                        <input type="text" name="last_name" class="w-full px-4 py-2 border rounded-lg" required>
                    </div>
                </div>
                
                <div class="grid grid-cols-2 gap-4">
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-1">Phone</label>
                        <input type="tel" name="phone" class="w-full px-4 py-2 border rounded-lg" required>
                    </div>
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-1">Date of Birth</label>
                        <input type="date" name="dob" class="w-full px-4 py-2 border rounded-lg">
                    </div>
                </div>
                
                <div>
                    <label class="block text-sm font-medium text-gray-700 mb-1">Email (optional)</label>
                    <input type="email" name="email" class="w-full px-4 py-2 border rounded-lg">
                </div>
            </div>
            
            <button type="button"
                    hx-post="/dashboard/booking/step/visit-type"
                    hx-target="#booking-form"
                    hx-include="[name='first_name'],[name='last_name'],[name='phone'],[name='dob'],[name='email'],[name='patient_id']"
                    class="mt-6 w-full py-3 bg-blue-500 text-white rounded-lg hover:bg-blue-600">
                Continue
            </button>
        </div>
        
    </div>
</div>
{% endblock %}
```

STEP 2 - VISIT TYPE (returned via HTMX):
```html
<div id="step-visit-type">
    <h2 class="text-lg font-semibold mb-4">Select Visit Type</h2>
    
    <input type="hidden" name="patient_id" value="{{ patient_id }}">
    <input type="hidden" name="patient_name" value="{{ patient_name }}">
    
    <!-- Patient Summary -->
    <div class="mb-4 p-3 bg-gray-50 rounded-lg">
        <p class="font-medium">{{ patient_name }}</p>
        <p class="text-sm text-gray-500">{{ patient_phone }}</p>
    </div>
    
    <!-- Visit Types -->
    <div class="space-y-2">
        {% for vt in visit_types %}
        <label class="flex items-center p-4 border rounded-lg cursor-pointer hover:bg-gray-50
                      has-[:checked]:border-blue-500 has-[:checked]:bg-blue-50">
            <input type="radio" name="visit_type" value="{{ vt.id }}" class="mr-3">
            <div>
                <p class="font-medium">{{ vt.name }}</p>
                <p class="text-sm text-gray-500">{{ vt.duration_minutes }} minutes</p>
            </div>
        </label>
        {% endfor %}
    </div>
    
    <div class="mt-4">
        <label class="block text-sm font-medium text-gray-700 mb-1">Reason for Visit (optional)</label>
        <textarea name="reason" rows="2" class="w-full px-4 py-2 border rounded-lg"></textarea>
    </div>
    
    <button type="button"
            hx-post="/dashboard/booking/step/select-time"
            hx-target="#booking-form"
            hx-include="[name='patient_id'],[name='visit_type'],[name='reason']"
            class="mt-6 w-full py-3 bg-blue-500 text-white rounded-lg hover:bg-blue-600">
        Continue
    </button>
</div>
```

STEP 3 - TIME SELECTION:
```html
<div id="step-time">
    <h2 class="text-lg font-semibold mb-4">Select Appointment Time</h2>
    
    <input type="hidden" name="patient_id" value="{{ patient_id }}">
    <input type="hidden" name="visit_type" value="{{ visit_type }}">
    
    <!-- Slot Picker (reuse from chat) -->
    <div class="max-h-80 overflow-y-auto space-y-4">
        {% for day in slots %}
        <div>
            <h4 class="text-sm font-semibold text-gray-600 sticky top-0 bg-white py-1">
                {{ day.date }}
            </h4>
            <div class="grid grid-cols-4 gap-2 mt-2">
                {% for slot in day.slots %}
                <label class="text-center p-2 border rounded-lg cursor-pointer hover:bg-gray-50
                              has-[:checked]:border-blue-500 has-[:checked]:bg-blue-50">
                    <input type="radio" name="slot_datetime" value="{{ slot.datetime_iso }}" class="hidden">
                    <span class="text-sm">{{ slot.time }}</span>
                </label>
                {% endfor %}
            </div>
        </div>
        {% endfor %}
    </div>
    
    <button type="button"
            hx-post="/dashboard/booking/step/confirm"
            hx-target="#booking-form"
            hx-include="[name='patient_id'],[name='visit_type'],[name='reason'],[name='slot_datetime']"
            class="mt-6 w-full py-3 bg-blue-500 text-white rounded-lg hover:bg-blue-600">
        Continue
    </button>
</div>
```

STEP 4 - CONFIRMATION:
```html
<div id="step-confirm">
    <h2 class="text-lg font-semibold mb-4">Confirm Booking</h2>
    
    <div class="space-y-4 mb-6">
        <div class="p-4 bg-gray-50 rounded-lg">
            <h3 class="font-medium text-gray-700">Patient</h3>
            <p>{{ patient_name }}</p>
            <p class="text-sm text-gray-500">{{ patient_phone }}</p>
        </div>
        
        <div class="p-4 bg-gray-50 rounded-lg">
            <h3 class="font-medium text-gray-700">Appointment</h3>
            <p>{{ visit_type_name }}</p>
            <p class="text-sm text-gray-500">{{ formatted_datetime }}</p>
            <p class="text-sm text-gray-500">with {{ provider_name }}</p>
        </div>
        
        {% if reason %}
        <div class="p-4 bg-gray-50 rounded-lg">
            <h3 class="font-medium text-gray-700">Reason</h3>
            <p class="text-sm">{{ reason }}</p>
        </div>
        {% endif %}
    </div>
    
    <button type="button"
            hx-post="/dashboard/booking/complete"
            hx-target="#booking-form"
            hx-include="[name='patient_id'],[name='visit_type'],[name='reason'],[name='slot_datetime']"
            class="w-full py-3 bg-green-500 text-white rounded-lg hover:bg-green-600">
        Confirm Booking
    </button>
</div>
```

ROUTER ENDPOINTS:
```python
@router.get("/booking", response_class=HTMLResponse)
async def booking_page(request: Request, practice_id: UUID, db: AsyncSession = Depends(get_db)):
    """Manual booking page."""
    practice = await db.get(Practice, practice_id)
    return templates.TemplateResponse(
        "dashboard/booking.html",
        {"request": request, "practice": practice, "active": "booking"}
    )

@router.get("/booking/search-patient", response_class=HTMLResponse)
async def search_patient(request: Request, patient_search: str, practice_id: UUID, db: AsyncSession = Depends(get_db)):
    """Search for existing patients."""
    query = select(Patient).where(
        Patient.practice_id == practice_id,
        or_(
            Patient.first_name.ilike(f"%{patient_search}%"),
            Patient.last_name.ilike(f"%{patient_search}%"),
            Patient.phone_mobile.ilike(f"%{patient_search}%")
        )
    ).limit(5)
    
    result = await db.execute(query)
    patients = result.scalars().all()
    
    return templates.TemplateResponse(
        "dashboard/components/patient_search_results.html",
        {"request": request, "patients": patients}
    )

@router.post("/booking/step/visit-type", response_class=HTMLResponse)
@router.post("/booking/step/select-time", response_class=HTMLResponse)
@router.post("/booking/step/confirm", response_class=HTMLResponse)
@router.post("/booking/complete", response_class=HTMLResponse)
# Implement step handlers...
```

Create complete templates and step handlers.
```

---

## Verification Checklist

- [ ] Patient search finds existing patients
- [ ] New patient form captures info
- [ ] Visit type selection works
- [ ] Slot picker displays available times
- [ ] Confirmation shows all details
- [ ] Booking completes successfully
- [ ] New appointment appears in list
- [ ] Form validation works

---

## Next Task

After completion, proceed to: **TASK_015: Widget Embed**
