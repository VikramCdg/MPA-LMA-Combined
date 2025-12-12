# TASK_001: Project Setup + Dependencies

**Status:** TODO  
**Estimated Time:** 2 hours  
**Dependencies:** None  
**Output Files:** Project structure, requirements.txt, run.py, docker-compose.yml

---

## Context

You are setting up the 360 Receptionist project - an appointment booking and lead management system for medical practices.

**Tech Stack:**

- Python 3.11+ / FastAPI
- SQLite (demo) / PostgreSQL (production)
- HTMX + Tailwind CSS (frontend)
- Redis (optional)

**Key Requirements:**

- Must run with single command: `python run.py`
- SQLite by default (no external DB needed for demo)
- Docker option for full stack

---

## Prompt

```
Create the project structure for 360 Receptionist with these requirements:

PROJECT STRUCTURE:
```

Appt_App/
├── src/
│ └── app/
│ ├── **init**.py
│ ├── main.py # FastAPI app
│ ├── config.py # Settings (pydantic-settings)
│ ├── database.py # SQLAlchemy async setup
│ ├── models/
│ │ └── **init**.py
│ ├── schemas/
│ │ └── **init**.py
│ ├── routers/
│ │ ├── **init**.py
│ │ ├── chat.py
│ │ ├── leads.py
│ │ ├── appointments.py
│ │ ├── patients.py
│ │ └── dashboard.py
│ ├── services/
│ │ └── **init**.py
│ ├── interfaces/
│ │ └── **init**.py
│ └── templates/
│ └── base.html
├── static/
│ ├── css/
│ │ └── styles.css
│ └── js/
├── configs/
│ └── flows/
├── data/ # SQLite DB stored here
├── tests/
│ └── **init**.py
├── run.py # Entry point
├── requirements.txt
├── docker-compose.yml
├── Dockerfile
├── .env.example
└── README.md

```

REQUIREMENTS.TXT:
```

fastapi>=0.109.0
uvicorn[standard]>=0.27.0
sqlalchemy[asyncio]>=2.0.25
aiosqlite>=0.19.0
asyncpg>=0.29.0
pydantic>=2.5.0
pydantic-settings>=2.1.0
python-dotenv>=1.0.0
jinja2>=3.1.3
python-multipart>=0.0.6
httpx>=0.26.0
redis>=5.0.1
aioredis>=2.0.1

```

RUN.PY:
- Check if data/ directory exists, create if not
- Set PYTHONPATH to include src/
- Run uvicorn on app.main:app
- Default port 8000, host 0.0.0.0
- Auto-reload in dev mode

CONFIG.PY (using pydantic-settings):
- DATABASE_URL: default "sqlite+aiosqlite:///data/360receptionist.db"
- REDIS_URL: optional
- SECRET_KEY: for sessions
- DEBUG: bool
- DEMO_MODE: bool, default True
- OTP_ENABLED: bool, default False
- Load from .env file

MAIN.PY:
- FastAPI app with title "360 Receptionist"
- CORS middleware (allow all origins for demo)
- Mount static files
- Include all routers with prefixes:
  - /api/chat
  - /api/leads
  - /api/appointments
  - /api/patients
  - /dashboard
- Startup event: create DB tables
- Health check endpoint: GET /health

DATABASE.PY:
- Async SQLAlchemy engine
- Async session maker
- get_db dependency
- create_tables() function
- Support both SQLite and PostgreSQL based on DATABASE_URL

DOCKER-COMPOSE.YML:
- appbot service (builds from Dockerfile)
- postgres service (optional, commented out for demo)
- redis service (optional, commented out for demo)
- Volume for data persistence

Provide complete, working code for all files. Code should be production-quality with proper error handling and comments.
```

---

## Verification Checklist

After completing this task, verify:

- [ ] `python run.py` starts server without errors
- [ ] http://localhost:8000/health returns {"status": "ok"}
- [ ] http://localhost:8000/docs shows FastAPI swagger UI
- [ ] data/360receptionist.db file is created
- [ ] No import errors in any module

---

## Files to Create

| File                  | Purpose                  |
| --------------------- | ------------------------ |
| src/app/main.py       | FastAPI application      |
| src/app/config.py     | Configuration management |
| src/app/database.py   | Database connection      |
| src/app/routers/\*.py | API route stubs          |
| run.py                | Entry point              |
| requirements.txt      | Dependencies             |
| docker-compose.yml    | Docker setup             |
| .env.example          | Environment template     |

---

## Next Task

After completion, proceed to: **TASK_002: Database Setup**
