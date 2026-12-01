# Curiosity Engine: backend

FastAPI + SQLAlchemy + SQLite, with an OpenAI-powered Discoverer, Explorer and Connector.

## Run it

```bash
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env        # then put your OpenAI key in .env
uvicorn app.main:app --reload
```

Open http://localhost:8000/docs. Always run commands from `backend/`.

## Test it

```bash
python3 -m pytest
```

The tests use an in-memory database and a fake AI. They never touch `curiosity.db`
and never call OpenAI, so they are free and need no API key.

## Layout

| Folder | Holds |
|---|---|
| `app/api/routes` | Thin HTTP routes. They call a service and return the result. |
| `app/services` | The logic: discovery, saved items, connections. |
| `app/services/ai` | The only code that talks to OpenAI (`client.py`) and the three AI roles. |
| `app/schemas` | Request and response shapes, and the shapes the AI must return (`ai.py`). |
| `app/models` | Database tables. |
| `tests` | API, model and AI tests. `tests/ai` fakes the OpenAI client. |

## Rules the code follows

- Saving and reading work when the AI is down. Only generation endpoints return 503 or 502.
- Every AI call happens before anything is written, so a failed call leaves no partial data.
- Errors always have the shape `{"detail": "..."}`.
