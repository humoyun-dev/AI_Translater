# AI_Translater - FastAPI Auth Starter

This repo contains a minimal FastAPI backend with Postgres and JWT auth.

Features:

- User model: email, first_name, last_name, password (hashed)
- Endpoints: POST /auth/register, POST /auth/token, GET /users/me
- Password hashing (bcrypt), JWT (HS256)
- SQLAlchemy 2.x with Postgres

## Quick start

1. Copy env file and adjust values

```bash
cp .env.example .env
```

2. Start Postgres (optional via Docker)

```bash
# Requires Docker Desktop
docker compose up -d
```

3. Create venv and install deps

```bash
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
```

4. Run the API

```bash
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs

## Try it

Register:

```bash
curl -X POST http://127.0.0.1:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","first_name":"Ali","last_name":"Valiyev","password":"secret123"}'
```

Token (username is the email):

```bash
curl -X POST http://127.0.0.1:8000/auth/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=secret123"
```

Me:

```bash
TOKEN="<paste_access_token>"
curl http://127.0.0.1:8000/users/me -H "Authorization: Bearer $TOKEN"
```

## Notes

- Ensure `.env` DATABASE_URL matches your DB.
- Default docker-compose exposes Postgres on 5432.
- SECRET_KEY should be long and random in production.
