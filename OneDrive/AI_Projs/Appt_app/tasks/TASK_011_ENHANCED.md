# TASK_011: Chat API Endpoints (ENHANCED)

**Status:** TODO
**Estimated Time:** 2 hours
**Dependencies:** TASK_005 (State Machine), TASK_010 (Chat UI)
**Output Files:** src/app/routers/chat.py
**Design Reference:** [DESIGN_SYSTEM.md](../docs/DESIGN_SYSTEM.md)

---

## Context

Create FastAPI endpoints that power the chat UI built in TASK_010. These endpoints return **HTML fragments** (not JSON) for HTMX to swap into the page. They integrate with the conversation state machine to manage the booking flow.

---

## Requirements

1. Return HTML fragments for HTMX (using Jinja2 templates)
2. Integrate with state machine (from TASK_005)
3. Handle all conversation state types (choice, input, slot_picker, end)
4. Session management with database
5. Error handling with user-friendly messages

---

## API Endpoints

### 1. GET `/api/chat/start`

**Purpose:** Initialize a new chat session

**Query Parameters:**
- `practice_id` (required): UUID of the practice

**Returns:** HTML fragment with initial bot message + first state input

**Flow:**
1. Create new ChatSession in database
2. Load conversation flow for practice
3. Initialize state machine with "entry" state
4. Render initial message
5. Return conversation.html template

**Example Response (HTML):**
```html
<div id="messages" class="space-y-6">
    <div class="flex items-start space-x-3 animate-slide-in-left">
        <!-- Bot welcome message -->
    </div>
</div>

<div id="current-input" hx-swap-oob="innerHTML:#input-area">
    <!-- Choice buttons for first question -->
</div>
```

---

### 2. POST `/api/chat/message`

**Purpose:** Process user input and advance conversation

**Form Data:**
- `session_id` (required): UUID of current session
- `user_input` (required): User's response text

**Returns:** HTML fragment with updated messages + next state input

**Flow:**
1. Load session from database
2. Process user_input through state machine
3. Execute state handler (choice, input, slot_picker, etc.)
4. Update session state in database
5. Add user message to history
6. Get bot response from new state
7. Return conversation.html with all messages

**State-Specific Logic:**

**Choice State:**
- Validate user_input is in allowed options
- Transition to next state based on choice

**Input State:**
- Validate input (phone, email, name patterns)
- Save to session data
- Transition to next state

**Slot Picker State:**
- Parse datetime from user_input
- Call availability service to hold slot
- Save selected slot to session
- Transition to next state

**End State:**
- Call booking service to create appointment
- Create patient/lead records
- Return confirmation screen

---

### 3. GET `/api/chat/session/{session_id}` (Optional)

**Purpose:** Reconnect to existing session

**Returns:** Current conversation state (for page refresh recovery)

---

## Implementation

### File: `src/app/routers/chat.py`

```python
from fastapi import APIRouter, Request, Depends, Form, Query, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
import logging

from app.database import get_db
from app.models.session import ChatSession
from app.models.practice import Practice
from app.services.state_machine import ConversationStateMachine
from app.services.flow_loader import FlowLoader
from app.services.session import SessionManager
from app.services.booking import BookingService
from app.services.availability import AvailabilityService

router = APIRouter(prefix="/api/chat", tags=["chat"])
templates = Jinja2Templates(directory="src/app/templates")
logger = logging.getLogger(__name__)


@router.get("/start", response_class=HTMLResponse)
async def start_chat(
    request: Request,
    practice_id: UUID = Query(..., description="Practice UUID"),
    db: AsyncSession = Depends(get_db)
):
    """
    Initialize new chat session.
    Returns initial bot message + first state input.
    """
    try:
        # Load practice
        result = await db.execute(
            select(Practice).where(Practice.id == practice_id)
        )
        practice = result.scalar_one_or_none()
        if not practice:
            raise HTTPException(status_code=404, detail="Practice not found")

        # Create session manager
        session_manager = SessionManager(db)

        # Create new chat session
        session = await session_manager.create_session(practice_id)

        # Load conversation flow
        flow_loader = FlowLoader()
        flow = await flow_loader.load_flow(practice.flow_config_path)

        # Initialize state machine
        state_machine = ConversationStateMachine(flow)
        current_state = state_machine.get_state("entry")

        # Update session with initial state
        session.current_state_id = "entry"
        session.state_data = {}
        await db.commit()

        # Prepare context for template
        context = {
            "request": request,
            "session_id": str(session.id),
            "messages": [
                {
                    "role": "bot",
                    "content": current_state.get("message", "Hello! How can I help you today?"),
                    "timestamp": None
                }
            ],
            "state": {
                "type": current_state.get("type", "choice"),
                "options": current_state.get("options", []),
                "fields": current_state.get("fields", [])
            }
        }

        # Return conversation template
        return templates.TemplateResponse(
            "chat/conversation.html",
            context
        )

    except Exception as e:
        logger.error(f"Error starting chat: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to start chat")


@router.post("/message", response_class=HTMLResponse)
async def process_message(
    request: Request,
    session_id: UUID = Form(...),
    user_input: str = Form(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Process user message and return updated conversation.
    """
    try:
        # Load session
        result = await db.execute(
            select(ChatSession).where(ChatSession.id == session_id)
        )
        session = result.scalar_one_or_none()
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")

        # Load practice
        result = await db.execute(
            select(Practice).where(Practice.id == session.practice_id)
        )
        practice = result.scalar_one_or_none()

        # Load conversation flow
        flow_loader = FlowLoader()
        flow = await flow_loader.load_flow(practice.flow_config_path)

        # Initialize state machine
        state_machine = ConversationStateMachine(flow)

        # Get current state
        current_state = state_machine.get_state(session.current_state_id)

        # Process input through state handler
        handler = state_machine.get_handler(current_state["type"])
        result = await handler.process(
            session=session,
            user_input=user_input,
            current_state=current_state,
            db=db
        )

        # Add user message to history
        if not session.message_history:
            session.message_history = []

        session.message_history.append({
            "role": "user",
            "content": user_input,
            "timestamp": None
        })

        # Transition to next state
        next_state_id = result.get("next_state")
        if next_state_id:
            session.current_state_id = next_state_id
            next_state = state_machine.get_state(next_state_id)

            # Add bot response to history
            bot_message = next_state.get("message", "")

            # Handle slot picker - format available slots
            if next_state.get("type") == "slot_picker":
                availability_service = AvailabilityService(db)
                slots = await availability_service.get_available_slots(
                    practice_id=session.practice_id,
                    visit_type_id=session.state_data.get("visit_type_id"),
                    days_ahead=7
                )
                # Format for UI
                formatted_slots = await availability_service.format_slots_for_ui(slots)
            else:
                formatted_slots = None

            session.message_history.append({
                "role": "bot",
                "content": bot_message,
                "timestamp": None
            })

            # Update session data with handler results
            session.state_data.update(result.get("data", {}))

            await db.commit()

            # Handle end state - create booking
            if next_state.get("type") == "end":
                booking_service = BookingService(db)
                confirmation = await booking_service.create_booking_from_session(session)

                # Prepare context for template
                context = {
                    "request": request,
                    "session_id": str(session.id),
                    "messages": session.message_history,
                    "state": {
                        "type": "end"
                    },
                    "details": {
                        "date": confirmation["appointment_date"],
                        "time": confirmation["appointment_time"],
                        "provider_name": confirmation["provider_name"],
                        "visit_type": confirmation["visit_type"]
                    },
                    "confirmation_number": confirmation["confirmation_number"]
                }
            else:
                # Prepare context for next state
                context = {
                    "request": request,
                    "session_id": str(session.id),
                    "messages": session.message_history,
                    "state": {
                        "type": next_state.get("type"),
                        "options": next_state.get("options", []),
                        "fields": next_state.get("fields", [])
                    },
                    "slots": formatted_slots
                }

            # Return conversation template
            return templates.TemplateResponse(
                "chat/conversation.html",
                context
            )
        else:
            raise HTTPException(status_code=500, detail="No next state defined")

    except Exception as e:
        logger.error(f"Error processing message: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/session/{session_id}", response_class=HTMLResponse)
async def get_session(
    request: Request,
    session_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """
    Get current session state (for reconnection after page refresh).
    """
    try:
        result = await db.execute(
            select(ChatSession).where(ChatSession.id == session_id)
        )
        session = result.scalar_one_or_none()
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")

        # Return current conversation state
        context = {
            "request": request,
            "session_id": str(session.id),
            "messages": session.message_history or [],
            "state": {
                "type": session.current_state_id
            }
        }

        return templates.TemplateResponse(
            "chat/conversation.html",
            context
        )

    except Exception as e:
        logger.error(f"Error getting session: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to load session")
```

---

## Register Router

### Update `src/app/main.py`:

```python
from app.routers import chat

app.include_router(chat.router)
```

---

## Testing

### 1. Start Server
```bash
python run.py
```

### 2. Test in Browser

**Visit:**
```
http://localhost:8000/chat/standalone?practice_id=<UUID>
```

**Expected Flow:**
1. Page loads → HTMX calls `/api/chat/start`
2. Initial message displays with choice buttons
3. Click button → HTMX posts to `/api/chat/message`
4. Conversation updates with new message + next input
5. Continue until confirmation screen

### 3. Test with cURL

```bash
# Start chat
curl "http://localhost:8000/api/chat/start?practice_id=<UUID>"

# Send message
curl -X POST "http://localhost:8000/api/chat/message" \
  -d "session_id=<UUID>" \
  -d "user_input=Book%20an%20appointment"
```

---

## Error Handling

### User-Friendly Error Messages

```python
# Invalid input
if not user_input.strip():
    context["error"] = "Please provide a response"

# Session expired
if session.created_at < datetime.now() - timedelta(hours=24):
    context["error"] = "Your session has expired. Please start a new chat."

# Slot no longer available
if not slot_available:
    context["error"] = "Sorry, that time slot is no longer available. Please choose another."
```

Display errors in template:
```html
{% if error %}
<div class="p-4 bg-red-50 border-2 border-red-200 rounded-2xl text-red-700">
    {{ error }}
</div>
{% endif %}
```

---

## State Handler Integration

The API calls handlers from TASK_005 state machine:

**Handler Methods:**
- `ChoiceHandler.process()` - Validates choice, stores selection
- `InputHandler.process()` - Validates text input (phone, email, name)
- `SlotPickerHandler.process()` - Validates datetime, holds slot
- `SystemHandler.process()` - Calls external services (insurance check)
- `EndHandler.process()` - Triggers booking creation

Each handler returns:
```python
{
    "next_state": "state_id",
    "data": {"key": "value"}  # Saved to session.state_data
}
```

---

## Verification Checklist

- [ ] `/api/chat/start` creates session and returns initial state
- [ ] Choice buttons post to `/api/chat/message` correctly
- [ ] Input forms validate and advance conversation
- [ ] Slot picker displays available times
- [ ] Confirmation screen shows booking details
- [ ] Error messages display for invalid input
- [ ] Session persists in database
- [ ] HTMX swap-oob updates input area correctly
- [ ] Auto-scroll works (see standalone.html script)

---

## Next Task

After completion: **TASK_015: Embeddable Widget**

Or continue with dashboard: **Dashboard Base Layout + TASK_012: Appointment List**

---

## Notes

- **Session Expiry:** Consider adding cleanup job for old sessions (>24h)
- **Rate Limiting:** Add rate limit middleware for production
- **Logging:** Log all state transitions for debugging
- **Caching:** Consider caching flow configs per practice
- **Validation:** Add Pydantic models for form validation
- **CORS:** Configure if widget will be on different domain

---

*Design System Reference: Uses medical/calm/trust colors, Newsreader + DM Sans fonts*
*Created: 2025-12-11*
