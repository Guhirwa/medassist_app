# MedAssist

MedAssist is a stateful AI study assistant for doctors and medical
students, built on FastAPI and the Anthropic API. It demonstrates:

- **Conversation memory**: each session tracks its own message history
  and turn count.
- **Context retention across interruptions**: the assistant keeps track
  of the disease/topic a student is studying even after an off-topic
  tangent, without needing to be reminded.
- **Domain-restricted responses**: a hardened system prompt keeps
  answers medical-only, while still handling borderline health-adjacent
  questions (e.g. nutrition, symptom triage) with a reasonable answer
  instead of a flat refusal.

## Project Structure

```
medassist_app/
├── app/
│   ├── __init__.py       # marks app/ as a Python package
│   ├── main.py            # FastAPI app instance + all endpoint definitions
│   ├── config.py          # loads env vars into a validated Settings object
│   ├── models.py          # pydantic request/response schemas
│   ├── session_store.py   # in-memory conversation session storage
│   ├── chat_service.py    # Claude API call logic (used by POST /chat)
│   └── system_prompt.py   # the MedAssist system prompt constant
├── requirements.txt        # Python dependencies
├── .env.example            # template for required environment variables
└── .gitignore               # excludes .env, __pycache__, .venv, notebooks checkpoints
```

## Setup

```bash
# 1. Clone the repo
git clone <repo-url>
cd medassist_app

# 2. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
cp .env.example .env
# then edit .env and set:
#   ANTHROPIC_API_KEY=<your real key>
#   MODEL_NAME=<e.g. claude-haiku-4-5>

# 5. Run the server
uvicorn app.main:app --reload
```

The API is now available at `http://127.0.0.1:8000`, with interactive docs
at `http://127.0.0.1:8000/docs`.

## API Usage

### `GET /health`
Basic liveness check.

```bash
curl http://127.0.0.1:8000/health
```

### `POST /sessions`
Create a new, empty conversation session.

```bash
curl -X POST http://127.0.0.1:8000/sessions
```

### `POST /chat`
Send a message within a session and get Claude's reply.

```bash
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id": "<session_id>", "message": "What causes asthma?"}'
```

### `GET /sessions/{session_id}/history`
Fetch a session's full conversation history.

```bash
curl http://127.0.0.1:8000/sessions/<session_id>/history
```

### `DELETE /sessions/{session_id}`
Reset a session's history back to empty.

```bash
curl -X DELETE http://127.0.0.1:8000/sessions/<session_id>
```

## Design Notes

The system prompt (`app/system_prompt.py`) enforces:

- **Medical-only scope**: declines clearly unrelated questions (weather,
  sports, trivia) in one sentence and immediately resumes the topic
  already under discussion.
- **Cross-interruption topic memory**: keeps the student's chosen
  disease in focus across interruptions and ambiguous follow-ups, without
  asking them to repeat themselves.

This behavior was designed in `DESIGN.md` and then iteratively
stress-tested and hardened against real conversation transcripts; see
`DESIGN.md` for the original system prompt design and sample transcript.

## Known Limitations

- **Sessions are in-memory only**: all conversation history resets
  whenever the server restarts, and does not scale across multiple
  server instances/workers.
- **Not a substitute for real clinical judgment**: MedAssist is a study
  aid; it is not a substitute for supervised clinical judgment or
  licensed medical advice.
- **No authentication**: there is currently no auth layer.