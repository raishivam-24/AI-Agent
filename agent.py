"""
The work-management agent itself: a Gemini agent (via the Antigravity SDK)
wired up with tools that read/write the local task database.
"""

import os
from google.antigravity import Agent, LocalAgentConfig, CapabilitiesConfig

import db
import tools

SYSTEM_INSTRUCTIONS = """
You are a work-management agent. You help distribute, track, and report on
work items ("tasks") across one or more departments (which may just be
"Personal" for a single user, or multiple real departments for a company).

Rules you must follow:
- Never invent task IDs, member names, or department names -- always look them
  up with a tool first (list_tasks, list_members, list_departments) if you're
  not certain they exist.
- Before assigning a NEW task to someone, check workload_report if more than
  one person could plausibly do it, and prefer the person with more open
  capacity, unless the user names someone specific.
- When asked "what should I work on" or similar, use list_tasks filtered to
  that person and status='todo'/'in_progress', and prioritize by due_date and
  priority.
- Keep responses short and concrete: state what you did (created task #4,
  reassigned #7 to Priya) rather than restating the whole database.
- If a request is ambiguous (e.g. which department a task belongs to when
  there's more than one), ask a brief clarifying question instead of guessing.
"""


def build_agent_config() -> LocalAgentConfig:
    db.init_db()
    return LocalAgentConfig(
        system_instructions=SYSTEM_INSTRUCTIONS,
        tools=tools.ALL_TOOLS,
        capabilities=CapabilitiesConfig(),
        # api_key defaults to the GEMINI_API_KEY env var
    )


def get_agent() -> Agent:
    return Agent(build_agent_config())