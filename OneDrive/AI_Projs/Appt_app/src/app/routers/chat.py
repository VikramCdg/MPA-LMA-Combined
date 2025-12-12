from __future__ import annotations

import logging
from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Form, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.services.availability import AvailabilityService, SlotQuery, format_slots_for_ui
from app.services.booking import BookingRequest, BookingResult, BookingService
from app.services.state_machine import StateMachine
from app.services.session import SessionManager

router = APIRouter(prefix="/api/chat", tags=["chat"])
templates = Jinja2Templates(directory="src/app/templates")
logger = logging.getLogger(__name__)

FLOW_PATH = "configs/flows/healthcare.json"


def _build_messages(session_data: dict, new_user_msg: str | None, bot_msg: str) -> list[dict]:
    messages = session_data.get("messages", []) if isinstance(session_data, dict) else []
    if new_user_msg:
        messages.append({"role": "user", "content": new_user_msg, "timestamp": None})
    messages.append({"role": "bot", "content": bot_msg, "timestamp": None})
    return messages


@router.get("/start", response_class=HTMLResponse, summary="Start chat session")
async def start_chat(
    request: Request,
    practice_id: UUID = Query(..., description="Practice UUID"),
    db: AsyncSession = Depends(get_db),
):
    """
    Initialize a new chat session and return the first state as an HTML fragment.
    """
    try:
        state_machine = StateMachine(FLOW_PATH)
        response = await state_machine.start_session(practice_id=practice_id, channel="chat")

        # store initial message history
        messages = [{"role": "bot", "content": response.message, "timestamp": None}]
        await state_machine.session_manager.store_data(response.session_id, "messages", messages)

        slots = None
        if response.state_type == "slot_picker":
            availability = AvailabilityService(db)
            raw_slots = await availability.get_available_slots(
                SlotQuery(practice_id=practice_id, visit_type=None)
            )
            slots = format_slots_for_ui(raw_slots)

        context = {
            "request": request,
            "session_id": str(response.session_id),
            "messages": messages,
            "state": {
                "type": response.state_type,
                "options": response.options or [],
                "fields": response.fields or [],
                "slots": slots or response.slots or [],
            },
        }
        return templates.TemplateResponse("chat/conversation.html", context)
    except Exception as exc:  # noqa: BLE001
        logger.error("Error starting chat: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to start chat")


@router.post("/message", response_class=HTMLResponse, summary="Process chat input")
async def process_message(
    request: Request,
    session_id: UUID = Form(...),
    user_input: str = Form(...),
    db: AsyncSession = Depends(get_db),
):
    """
    Process user input, advance the state machine, and return updated conversation HTML.
    """
    state_machine = StateMachine(FLOW_PATH)
    session_manager = state_machine.session_manager
    error = None
    try:
        session = await session_manager.get(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")

        # Run state machine transition
        try:
            response = await state_machine.process_input(session_id=session_id, user_input=user_input)
        except ValueError as ve:
            error = str(ve)
            response = await state_machine._build_response(session, session.current_state or session.state_history[-1])

        updated_session = await session_manager.get(session_id)
        collected = updated_session.collected_data if updated_session else {}

        messages = collected.get("messages", [])
        messages.append({"role": "user", "content": user_input, "timestamp": None})
        bot_message = response.message or ""

        slots = None
        if response.state_type == "slot_picker":
            availability = AvailabilityService(db)
            query = SlotQuery(
                practice_id=updated_session.practice_id,
                provider_id=collected.get("provider_id"),
                visit_type=collected.get("visit_type"),
            )
            raw_slots = await availability.get_available_slots(query)
            slots = format_slots_for_ui(raw_slots)
        elif response.state_type == "end":
            # attempt booking
            booking_result = await _attempt_booking(collected, updated_session, db)
            if not booking_result.success:
                error = booking_result.error_message or "Unable to book right now."
            else:
                bot_message = (
                    f"All set! Confirmation: {booking_result.confirmation_number}. "
                    f"{booking_result.appointment_details.get('date')} at "
                    f"{booking_result.appointment_details.get('time')} with "
                    f"{booking_result.appointment_details.get('provider_name')}"
                )
                collected["confirmation"] = booking_result.appointment_details

        messages.append({"role": "bot", "content": bot_message, "timestamp": None})
        await session_manager.store_data(session_id, "messages", messages)
        if collected.get("confirmation"):
            await session_manager.store_data(session_id, "confirmation", collected["confirmation"])

        context = {
            "request": request,
            "session_id": str(session_id),
            "messages": messages,
            "state": {
                "type": response.state_type,
                "options": response.options or [],
                "fields": response.fields or [],
                "slots": slots or response.slots or [],
            },
            "error": error,
            "confirmation": collected.get("confirmation"),
        }
        return templates.TemplateResponse("chat/conversation.html", context)
    except HTTPException:
        raise
    except Exception as exc:  # noqa: BLE001
        logger.error("Error processing chat message: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to process message")


async def _attempt_booking(collected: dict, session, db: AsyncSession):
    """
    Build a BookingRequest from collected session data and run booking.
    """
    slot_raw = collected.get("selected_slot")
    visit_type = collected.get("visit_type") or collected.get("visit_type_requested")
    provider_id = collected.get("provider_id")
    try:
        slot_dt = datetime.fromisoformat(slot_raw) if slot_raw else None
    except Exception:
        slot_dt = None

    first_name = collected.get("first_name")
    last_name = collected.get("last_name")
    full_name = collected.get("full_name")
    if not first_name and full_name:
        parts = full_name.split(" ", 1)
        first_name = parts[0]
        if len(parts) > 1:
            last_name = parts[1]

    if not (slot_dt and visit_type and (first_name or full_name) and collected.get("phone")):
        return BookingResult(success=False, error_message="Missing details to book.")

    booking_service = BookingService(db, AvailabilityService(db))
    booking_request = BookingRequest(
        practice_id=session.practice_id,
        session_id=str(session.session_id),
        patient_type=collected.get("patient_type", "new"),
        first_name=first_name or "Guest",
        last_name=last_name or "",
        phone=collected.get("phone"),
        email=collected.get("email"),
        provider_id=provider_id,
        slot_datetime=slot_dt,
        visit_type=visit_type,
        reason_for_visit=collected.get("reason_for_visit"),
        insurance_carrier=collected.get("insurance_carrier"),
        insurance_plan_type=collected.get("insurance_plan_type"),
        source=collected.get("source", "chat"),
    )
    return await booking_service.create_booking(booking_request)
