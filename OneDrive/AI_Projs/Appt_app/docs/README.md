# 360 Receptionist – Developer Guide

FastAPI + HTMX + Tailwind “Soft Medical + Modern Editorial” appointment/lead system.

## Stack & Design
- Backend: FastAPI, SQLAlchemy (async), SQLite (default), optional Postgres.
- Frontend: Jinja2 templates, HTMX for interactivity, Tailwind-based styles.
- Design system: Newsreader (serif headers) + DM Sans (body), medical/calm/trust palettes, glass/gradient components, cubic-bezier animations. See `docs/DESIGN_SYSTEM.md`.

## Setup
1) Prereqs: Python 3.11+, pip/venv.
2) Install: `pip install -r requirements.txt`
3) Env: copy `.env` or set:
   - `HOST` (default 0.0.0.0), `PORT` (default 8000), `DATABASE_URL` (defaults to sqlite+aiosqlite:///data/360receptionist.db), `DEBUG=true/false`.
4) Seed demo data: `python seed.py` (loads Sunshine Family Medicine practice, provider, insurance, visit types, patients, leads, appointments, availability, FAQ).
5) Run: `python run.py`

## Key URLs
- Health: `/health`
- Chat standalone: `/chat/standalone?practice_id=<uuid>`
- Chat API: `/api/chat/start`, `/api/chat/message`
- Dashboard pages: `/dashboard/*` (appointments, leads, patients, tasks, booking)

## Flows & Services
- Conversation engine: `configs/flows/healthcare.json` (healthcare booking), state machine in `src/app/services/state_machine.py`.
- Lead capture (non-healthcare): to be added as `configs/flows/lead_capture.json`.
- Availability/holds: `src/app/services/availability.py`
- Booking: `src/app/services/booking.py`
- Insurance fit-check: `src/app/services/insurance.py`
- Auto-tasks: `src/app/services/auto_tasks.py`

## Tests
- All tests: `pytest`
- Offline smoke: `pytest tests/test_offline.py` (blocks outbound HTTP, seeds, books via services)
- E2E smoke: `pytest tests/test_e2e.py` (health, chat start, booking service)

## Files of Interest
- Flows: `configs/flows/healthcare.json`
- Seed: `seed.py`, data in `configs/demo_data/seed.json`
- Templates: `src/app/templates/chat/*`, `src/app/templates/dashboard/*`
- Widget: `static/js/widget.js`, `static/css/widget.css`

## Deployment Notes
- Set HOST/PORT via env.
- CORS/iframe: widget loads `/chat/standalone`; ensure domain allowed if you restrict CORS.
- Static assets served from `static/`; adjust reverse proxy to serve `/static`.
- DB: use Postgres URL (asyncpg) in `DATABASE_URL` for production.

## Handoff
- Switching LLMs: see `tasks/SWITCH_LLM.md`.
- Design reference: `docs/DESIGN_SYSTEM.md`.
- Progress: `PROGRESS.md`.
