# AI_Translater

FastAPI backend scaffold with PostgreSQL and a user registration endpoint.

## Setup

1. Create and activate a Python 3.10+ virtual environment.
2. Copy `.env.example` to `.env` and adjust `DATABASE_URL` if needed.
3. Install dependencies.
4. Run the API.

### Quickstart

```bash
# 1) Create .env
cp .env.example .env

# 2) Install deps
python -m pip install -r requirements.txt

# 3) Run server (default on http://127.0.0.1:8000)
python -m uvicorn app.main:app --reload
```

## API

- GET /health -> {"status": "ok"}
- POST /auth/register -> Create a new user

Request body:

```json
{ "email": "user@example.com", "password": "secret123" }
```

Response:

```json
{ "id": 1, "email": "user@example.com" }
```

Notes:

- For MVP, tables are auto-created on startup.
- Passwords are stored as bcrypt hashes.
