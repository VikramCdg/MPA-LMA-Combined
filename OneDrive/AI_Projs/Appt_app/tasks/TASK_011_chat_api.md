# TASK_011: Chat API Endpoints

**Status:** TODO  
**Estimated Time:** 2 hours  
**Dependencies:** TASK_005, TASK_010  
**Output Files:** src/app/routers/chat.py

---

## Context

Create FastAPI endpoints that power the chat UI. Endpoints return HTML fragments for HTMX to swap into the page.

---

## Prompt

```
Create the chat API endpoints for 360 Receptionist.

REQUIREMENTS:
1. Return HTML fragments (not JSON) for HTMX
2. Integrate with state machine
3. Handle all state types
4. Auto-scroll to new messages
5. Session management

ENDPOINTS:

GET /api/chat/start
- Query params: practice_id
- Creates new session
- Returns initial state HTML

POST /api/chat/message
- Body: session_id, user_input
- Processes input through state machine
- Returns updated conversation HTML

GET /api/chat/session/{session_id}
- Returns current session state (for reconnection)

ROUTER FILE:
```python
from fastapi import APIRouter, Request, Depends, Form, Query
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.database import get_db
from app.services.state_machine import StateMachine
from app.services.availability import AvailabilityService
from app.services.booking import BookingService
from app.services.insurance import InsuranceService
from app.models import Practice

router = APIRouter(prefix="/api/chat", tags=["chat"])
templates = Jinja2Templates(directory="src/app/templates")

# Initialize services (could use dependency injection)
state_machine = StateMachine("configs/flows/healthcare.json")


@router.get("/start", response_class=HTMLResponse)
async def start_chat(
    request: Request,
    practice_id: UUID = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Initialize a new chat session.
    Returns the initial greeting and options.
    """
    # Get practice info for header
    practice = await db.get(Practice, practice_id)
    if not practice:
        return templates.TemplateResponse(
            "chat/components/error.html",
            {"request": request, "message": "Practice not found"}
        )
    
    # Start new session
    response = await state_machine.start_session(
        practice_id=practice_id,
        channel="chat"
    )
    
    # Build message history
    messages = [
        {"role": "bot", "content": response.message}
    ]
    
    return templates.TemplateResponse(
        "chat/conversation.html",
        {
            "request": request,
            "session_id": response.session_id,
            "messages": messages,
            "state": {
                "type": response.state_type,
                "options": response.options,
                "fields": response.fields,
                "slots": response.slots
            },
            "practice": practice
        }
    )


@router.post("/message", response_class=HTMLResponse)
async def process_message(
    request: Request,
    session_id: str = Form(...),
    user_input: str = Form(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Process user input and return updated conversation.
    """
    # Get current session
    session = await state_machine.get_session(session_id)
    if not session:
        return templates.TemplateResponse(
            "chat/components/error.html",
            {"request": request, "message": "Session expired. Please refresh."}
        )
    
    # Get practice info
    practice = await db.get(Practice, session.practice_id)
    
    # Build message history (load from session)
    messages = await _build_message_history(session)
    
    # Add user message
    messages.append({"role": "user", "content": _format_user_input(user_input)})
    
    # Process through state machine
    response = await state_machine.process_input(session_id, user_input)
    
    # Add bot response
    messages.append({"role": "bot", "content": response.message})
    
    # Handle special states
    state_data = {
        "type": response.state_type,
        "options": response.options,
        "fields": response.fields,
        "slots": None
    }
    
    # If slot picker state, get available slots
    if response.state_type == "slot_picker":
        slots = await _get_slots_for_session(session, db)
        state_data["slots"] = slots
    
    # If end state with booking, get confirmation details
    confirmation = None
    if response.state_type == "end" and response.collected_data.get("appointment_id"):
        confirmation = await _get_confirmation_details(
            response.collected_data["appointment_id"], 
            db
        )
    
    return templates.TemplateResponse(
        "chat/conversation.html",
        {
            "request": request,
            "session_id": session_id,
            "messages": messages,
            "state": state_data,
            "practice": practice,
            "is_terminal": response.is_terminal,
            "confirmation": confirmation,
            "confirmation_number": response.collected_data.get("confirmation_number")
        }
    )


@router.get("/session/{session_id}", response_class=HTMLResponse)
async def get_session(
    request: Request,
    session_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get current session state (for page refresh/reconnection).
    """
    session = await state_machine.get_session(session_id)
    if not session:
        return templates.TemplateResponse(
            "chat/components/error.html",
            {"request": request, "message": "Session not found or expired."}
        )
    
    practice = await db.get(Practice, session.practice_id)
    messages = await _build_message_history(session)
    current_state = await state_machine.get_current_state(session_id)
    
    return templates.TemplateResponse(
        "chat/conversation.html",
        {
            "request": request,
            "session_id": session_id,
            "messages": messages,
            "state": current_state,
            "practice": practice
        }
    )


# Helper functions

async def _build_message_history(session) -> list[dict]:
    """
    Build message history from session state history.
    """
    messages = []
    
    # Reconstruct from state history and collected data
    # This is simplified - in production, store messages in session
    for state_id in session.state_history:
        state_config = state_machine.flow.get_state(state_id)
        if state_config:
            messages.append({
                "role": "bot",
                "content": state_config.get("message", "")
            })
    
    return messages


def _format_user_input(user_input: str) -> str:
    """
    Format user input for display.
    Convert option values to labels if needed.
    """
    # For slot selection, format datetime nicely
    if "T" in user_input and "-" in user_input:
        try:
            from datetime import datetime
            dt = datetime.fromisoformat(user_input)
            return dt.strftime("%A, %B %d at %I:%M %p")
        except:
            pass
    
    return user_input


async def _get_slots_for_session(session, db: AsyncSession) -> list[dict]:
    """
    Get available slots based on session context.
    """
    availability_service = AvailabilityService(db)
    
    # Get visit type from session data
    visit_type = session.collected_data.get("visit_type", "sick_visit")
    patient_type = session.collected_data.get("patient_type", "new")
    
    query = SlotQuery(
        practice_id=session.practice_id,
        visit_type=visit_type,
        patient_type=patient_type
    )
    
    slots = await availability_service.get_available_slots(query)
    return availability_service.format_slots_for_ui(slots)


async def _get_confirmation_details(appointment_id: UUID, db: AsyncSession) -> dict:
    """
    Get appointment confirmation details.
    """
    booking_service = BookingService(db, None)
    return await booking_service._get_appointment_details(appointment_id)
```

STANDALONE PAGE ROUTE (add to main router):
```python
@router.get("/chat", response_class=HTMLResponse)
async def chat_page(
    request: Request,
    practice_id: UUID = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Serve the standalone chat page.
    """
    practice = await db.get(Practice, practice_id)
    if not practice:
        return templates.TemplateResponse(
            "error.html",
            {"request": request, "message": "Practice not found"},
            status_code=404
        )
    
    return templates.TemplateResponse(
        "chat/standalone.html",
        {
            "request": request,
            "practice_id": practice_id,
            "practice": practice
        }
    )
```

ERROR TEMPLATE (chat/components/error.html):
```html
<div class="flex flex-col items-center justify-center p-8 text-center">
    <div class="w-12 h-12 bg-red-100 rounded-full flex items-center justify-center mb-4">
        <svg class="w-6 h-6 text-red-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" 
                  d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
        </svg>
    </div>
    <p class="text-gray-600">{{ message }}</p>
    <button onclick="location.reload()" 
            class="mt-4 px-4 py-2 bg-blue-500 text-white rounded-lg">
        Try Again
    </button>
</div>
```

Create complete router with all endpoints and helper functions.
```

---

## Verification Checklist

- [ ] GET /api/chat/start creates session and returns HTML
- [ ] POST /api/chat/message processes input correctly
- [ ] State transitions work through API
- [ ] Slot picker state returns available slots
- [ ] End state returns confirmation details
- [ ] Session reconnection works
- [ ] Error handling returns user-friendly HTML
- [ ] HTMX swaps work correctly in browser

---

## Test

```bash
# Test start endpoint
curl "http://localhost:8000/api/chat/start?practice_id=XXX"

# Test message endpoint
curl -X POST "http://localhost:8000/api/chat/message" \
  -d "session_id=XXX&user_input=new"
```

---

## Next Task

After completion, proceed to: **TASK_012: Appointment List View**
