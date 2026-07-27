"""
Thin SQLite data-access layer for the work agent.
Swap this module out for Postgres/MySQL later without touching agent.py or tools.py,
as long as the function signatures stay the same.
"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).parent / "work_agent.db"
SCHEMA_PATH = Path(__file__).parent / "schema.sql"


def init_db():
    with get_conn() as conn:
        conn.executescript(SCHEMA_PATH.read_text())


@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def _row_to_dict(row):
    return dict(row) if row else None


# ---------- Departments ----------

def create_department(name: str) -> dict:
    with get_conn() as conn:
        cur = conn.execute("INSERT OR IGNORE INTO departments (name) VALUES (?)", (name,))
        row = conn.execute("SELECT * FROM departments WHERE name = ?", (name,)).fetchone()
        return _row_to_dict(row)


def list_departments() -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM departments ORDER BY name").fetchall()
        return [dict(r) for r in rows]


# ---------- Members ----------

def create_member(name: str, department_name: str, role: str = "contributor",
                   weekly_capacity_hours: float = 40) -> dict:
    with get_conn() as conn:
        dept = conn.execute("SELECT id FROM departments WHERE name = ?", (department_name,)).fetchone()
        if not dept:
            conn.execute("INSERT INTO departments (name) VALUES (?)", (department_name,))
            dept = conn.execute("SELECT id FROM departments WHERE name = ?", (department_name,)).fetchone()
        conn.execute(
            "INSERT INTO members (name, department_id, role, weekly_capacity_hours) VALUES (?, ?, ?, ?)",
            (name, dept["id"], role, weekly_capacity_hours),
        )
        row = conn.execute("SELECT * FROM members WHERE name = ? ORDER BY id DESC LIMIT 1", (name,)).fetchone()
        return _row_to_dict(row)


def list_members(department_name: str | None = None) -> list[dict]:
    with get_conn() as conn:
        if department_name:
            rows = conn.execute("""
                SELECT m.*, d.name AS department_name FROM members m
                JOIN departments d ON d.id = m.department_id
                WHERE d.name = ?
            """, (department_name,)).fetchall()
        else:
            rows = conn.execute("""
                SELECT m.*, d.name AS department_name FROM members m
                JOIN departments d ON d.id = m.department_id
            """).fetchall()
        return [dict(r) for r in rows]


# ---------- Tasks ----------

def create_task(title: str, department_name: str = "Personal", description: str = "",
                 assignee_name: str | None = None, priority: str = "medium",
                 estimated_hours: float | None = None, due_date: str | None = None) -> dict:
    with get_conn() as conn:
        dept = conn.execute("SELECT id FROM departments WHERE name = ?", (department_name,)).fetchone()
        if not dept:
            conn.execute("INSERT INTO departments (name) VALUES (?)", (department_name,))
            dept = conn.execute("SELECT id FROM departments WHERE name = ?", (department_name,)).fetchone()

        assignee_id = None
        if assignee_name:
            member = conn.execute("SELECT id FROM members WHERE name = ?", (assignee_name,)).fetchone()
            assignee_id = member["id"] if member else None

        cur = conn.execute("""
            INSERT INTO tasks (title, description, department_id, assignee_id, priority, estimated_hours, due_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (title, description, dept["id"], assignee_id, priority, estimated_hours, due_date))
        task_id = cur.lastrowid
        conn.execute("INSERT INTO task_events (task_id, event, detail) VALUES (?, 'created', ?)",
                     (task_id, f"Created in {department_name}"))
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return _row_to_dict(row)


def update_task_status(task_id: int, status: str) -> dict:
    valid = {"todo", "in_progress", "blocked", "done"}
    if status not in valid:
        raise ValueError(f"status must be one of {valid}")
    with get_conn() as conn:
        conn.execute("UPDATE tasks SET status = ?, updated_at = ? WHERE id = ?",
                     (status, datetime.now().isoformat(), task_id))
        conn.execute("INSERT INTO task_events (task_id, event, detail) VALUES (?, 'status_changed', ?)",
                     (task_id, status))
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return _row_to_dict(row)


def reassign_task(task_id: int, assignee_name: str) -> dict:
    with get_conn() as conn:
        member = conn.execute("SELECT id FROM members WHERE name = ?", (assignee_name,)).fetchone()
        if not member:
            raise ValueError(f"No member named {assignee_name}. Create them first.")
        conn.execute("UPDATE tasks SET assignee_id = ?, updated_at = ? WHERE id = ?",
                     (member["id"], datetime.now().isoformat(), task_id))
        conn.execute("INSERT INTO task_events (task_id, event, detail) VALUES (?, 'reassigned', ?)",
                     (task_id, assignee_name))
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return _row_to_dict(row)


def list_tasks(department_name: str | None = None, status: str | None = None,
               assignee_name: str | None = None) -> list[dict]:
    query = """
        SELECT t.*, d.name AS department_name, m.name AS assignee_name
        FROM tasks t
        LEFT JOIN departments d ON d.id = t.department_id
        LEFT JOIN members m ON m.id = t.assignee_id
        WHERE 1=1
    """
    params = []
    if department_name:
        query += " AND d.name = ?"
        params.append(department_name)
    if status:
        query += " AND t.status = ?"
        params.append(status)
    if assignee_name:
        query += " AND m.name = ?"
        params.append(assignee_name)
    query += " ORDER BY t.priority DESC, t.due_date ASC"

    with get_conn() as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]


def workload_report(department_name: str | None = None) -> list[dict]:
    """Open task hours per person, vs. their weekly capacity."""
    query = """
        SELECT m.name AS assignee_name, d.name AS department_name,
               m.weekly_capacity_hours,
               COALESCE(SUM(t.estimated_hours), 0) AS open_hours,
               COUNT(t.id) AS open_tasks
        FROM members m
        JOIN departments d ON d.id = m.department_id
        LEFT JOIN tasks t ON t.assignee_id = m.id AND t.status != 'done'
        WHERE 1=1
    """
    params = []
    if department_name:
        query += " AND d.name = ?"
        params.append(department_name)
    query += " GROUP BY m.id ORDER BY open_hours DESC"

    with get_conn() as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]