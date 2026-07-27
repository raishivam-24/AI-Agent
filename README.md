# Dispatch — Work Management Agent

A chat-driven agent that creates, assigns, and tracks tasks across
departments — built on the Google Antigravity SDK (Gemini). Starts out as a
single-user personal tracker; the same schema and tools scale to a full
company with multiple departments and people, no rewrite needed.

## How it's built

- **`schema.sql` / `db.py`** — SQLite database: departments, members, tasks,
  and a task-event log. Swap SQLite for Postgres later by changing `db.py`
  only.
- **`tools.py`** — Python functions (create task, reassign, check workload,
  etc.) registered as tools the agent can call. The docstrings are what the
  model reads to decide when to use each one.
- **`agent.py`** — Wires the tools into a `google.antigravity.Agent` with
  system instructions describing how it should behave (don't guess IDs,
  balance workload before assigning, ask when ambiguous).
- **`server.py`** — FastAPI backend exposing `POST /chat`, keeps one agent
  session alive across requests.
- **`frontend/index.html`** — Single-page chat console.

## Running it locally

```bash
pip install -r requirements.txt
export GEMINI_API_KEY="your_api_key_here"
uvicorn server:app --reload
```

Then open http://localhost:8000

## Try it

- "Add a member: Priya, Engineering, lead"
- "Create a task: fix checkout bug, Engineering, high priority, due 2026-08-05"
- "What's on my plate today?" (uses whichever name you tell it you are)
- "Show workload for Engineering" — flags who's overloaded
- "Reassign task 3 to Priya"

## Scaling from personal → company use

1. **Personal (day one):** everything defaults to the `Personal` department.
   Just create tasks; no setup needed.
2. **Small team:** call `add_member` for each teammate and `create_department`
   for each real department. Tasks now get filtered/reported per department.
3. **Company-wide:**
   - Add auth (e.g. a login per person) so `/chat` knows who's asking, instead
     of the model inferring identity from the message.
   - Move `db.py` to Postgres and run it on a real server instead of a local
     SQLite file.
   - Add notification tools (Slack/email) so reassignments and overdue tasks
     ping people automatically — this is a natural fit for the SDK's MCP
     server support or a `triggers=[every(...)]` background check.
   - Tighten the CORS policy in `server.py` before exposing it beyond
     localhost.

## Notes

- The Antigravity SDK is in Research Preview as of mid-2026 — pin your
  `google-antigravity` version and expect the API to move.
- The agent runs with `CapabilitiesConfig()` (full tool access). If you want
  it to ask before certain actions (e.g. reassigning across departments),
  add `policies=[ask_user("reassign_task", handler=...)]` in `agent.py` —
  see the SDK's Hooks/Policies docs.