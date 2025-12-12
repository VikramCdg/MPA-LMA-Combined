# TASK_005: State Machine Core

**Status:** TODO  
**Estimated Time:** 4 hours  
**Dependencies:** TASK_001, TASK_002  
**Output Files:** src/app/services/state_machine.py, src/app/services/session.py, src/app/services/handlers/*.py

---

## Context

Build the conversation engine that powers both chat and voice interactions. The state machine reads flow definitions from JSON and manages conversation state in the database.

---

## Prompt

```
Create the conversation state machine for 360 Receptionist.

ARCHITECTURE:
```
StateMachine (orchestrator)
    ├── SessionManager (state persistence)
    ├── FlowLoader (JSON config reader)
    └── StateHandlers (one per state type)
        ├── ChoiceHandler
        ├── InputHandler
        ├── SystemHandler
        ├── SlotPickerHandler
        ├── HandoffHandler
        └── EndHandler
```

FILE STRUCTURE:
```
src/app/services/
├── __init__.py
├── state_machine.py      # Main orchestrator
├── session.py            # Session management
├── flow_loader.py        # Load JSON flows
└── handlers/
    ├── __init__.py
    ├── base.py           # Abstract handler
    ├── choice.py
    ├── input.py
    ├── system.py
    ├── slot_picker.py
    ├── handoff.py
    └── end.py
```

STATE TYPES:
1. `choice` - Present options, user selects one
2. `input` - Collect text/data with validation
3. `system` - Internal logic, no user interaction
4. `slot_picker` - Show available appointment slots
5. `handoff` - Transfer to staff queue
6. `end` - Terminal state with final message

JSON FLOW FORMAT:
```json
{
  "version": "1.0",
  "states": {
    "S1_ENTRY": {
      "type": "choice",
      "message": "Hi! Are you an existing patient or a new patient?",
      "options": [
        {"label": "Existing patient", "value": "existing"},
        {"label": "New patient", "value": "new"},
        {"label": "Quick question", "value": "faq"}
      ],
      "next": {
        "existing": "S2_EXISTING_VERIFY",
        "new": "S2_NEW_CONTACT",
        "faq": "S5_FAQ"
      }
    },
    "S2_NEW_CONTACT": {
      "type": "input",
      "message": "Great! What's the best phone number to reach you?",
      "fields": [
        {"name": "phone", "label": "Phone number", "validation": "phone", "required": true}
      ],
      "next": "S3_NEW_NAME"
    },
    "S10_SLOT_PICKER": {
      "type": "slot_picker",
      "message": "Here are available times. Please select one:",
      "config": {
        "days_ahead": 14,
        "slot_duration": 30
      },
      "next": "S11_CONFIRM"
    }
  }
}
```

SESSION DATA STRUCTURE:
```python
class SessionData:
    session_id: str
    practice_id: UUID
    channel: str  # "chat" or "voice"
    current_state: str
    state_history: list[str]
    collected_data: dict  # All user inputs
    started_at: datetime
    last_activity: datetime
```

STATE MACHINE CLASS:
```python
class StateMachine:
    def __init__(self, flow_path: str):
        self.flow = FlowLoader.load(flow_path)
        self.handlers = {
            "choice": ChoiceHandler(),
            "input": InputHandler(),
            "system": SystemHandler(),
            "slot_picker": SlotPickerHandler(),
            "handoff": HandoffHandler(),
            "end": EndHandler()
        }
    
    async def start_session(
        self, 
        practice_id: UUID, 
        channel: str = "chat"
    ) -> StateResponse:
        """Initialize new conversation session"""
        pass
    
    async def process_input(
        self, 
        session_id: str, 
        user_input: str
    ) -> StateResponse:
        """Process user input and return next state"""
        pass
    
    async def get_session(self, session_id: str) -> SessionData:
        """Retrieve current session state"""
        pass
```

STATE RESPONSE:
```python
@dataclass
class StateResponse:
    session_id: str
    state_id: str
    state_type: str
    message: str
    options: list[dict] | None = None      # For choice states
    fields: list[dict] | None = None       # For input states
    slots: list[dict] | None = None        # For slot_picker
    is_terminal: bool = False
    handoff_queue: str | None = None
    collected_data: dict | None = None     # Data collected so far
```

BASE HANDLER:
```python
from abc import ABC, abstractmethod

class BaseStateHandler(ABC):
    @abstractmethod
    async def enter(self, state_config: dict, session: SessionData) -> StateResponse:
        """Called when entering this state"""
        pass
    
    @abstractmethod
    async def process(
        self, 
        state_config: dict, 
        session: SessionData, 
        user_input: str
    ) -> tuple[str, dict]:
        """Process input, return (next_state_id, data_to_store)"""
        pass
    
    def validate_input(self, value: str, validation: str) -> bool:
        """Validate user input based on validation type"""
        pass
```

SESSION MANAGER:
```python
class SessionManager:
    def __init__(self, db_session):
        self.db = db_session
    
    async def create(self, practice_id: UUID, channel: str) -> SessionData:
        """Create new session in database"""
        pass
    
    async def get(self, session_id: str) -> SessionData | None:
        """Retrieve session from database"""
        pass
    
    async def update(self, session_id: str, **kwargs) -> SessionData:
        """Update session data"""
        pass
    
    async def add_to_history(self, session_id: str, state_id: str):
        """Append state to history"""
        pass
    
    async def store_data(self, session_id: str, key: str, value: any):
        """Store collected data"""
        pass
```

INPUT VALIDATION TYPES:
- phone: US phone format
- email: Valid email
- date: MM/DD/YYYY or YYYY-MM-DD
- text: Any non-empty string
- name: Letters, spaces, hyphens only
- zip: 5 or 9 digit ZIP

SYSTEM STATE LOGIC:
System states run code without user interaction:
```json
{
  "type": "system",
  "action": "check_insurance_fit",
  "next": {
    "accepted": "S5_LOCATION",
    "not_accepted": "S5_INSURANCE_FAIL",
    "unclear": "S5_INSURANCE_MANUAL"
  }
}
```

Available system actions:
- check_insurance_fit
- lookup_patient
- check_availability
- create_lead
- create_appointment

Provide complete, working code for all files with:
- Proper async/await patterns
- Error handling
- Logging
- Type hints
- Docstrings
```

---

## Verification Checklist

- [ ] StateMachine loads JSON flow without errors
- [ ] Session creates and persists to database
- [ ] Choice handler returns options correctly
- [ ] Input handler validates phone/email
- [ ] State transitions work correctly
- [ ] Collected data accumulates across states
- [ ] System states execute without user input
- [ ] End states mark session complete

---

## Test Code

```python
import asyncio
from app.services.state_machine import StateMachine
from app.database import async_session

async def test_flow():
    sm = StateMachine("configs/flows/healthcare.json")
    
    # Start session
    response = await sm.start_session(practice_id, channel="chat")
    print(f"State: {response.state_id}")
    print(f"Message: {response.message}")
    print(f"Options: {response.options}")
    
    # Select "new patient"
    response = await sm.process_input(response.session_id, "new")
    print(f"State: {response.state_id}")
    print(f"Fields: {response.fields}")

asyncio.run(test_flow())
```

---

## Next Task

After completion, proceed to: **TASK_006: Healthcare Flow JSON**
