"""
Tools the agent can call. Each function's docstring and type hints are what
the model reads to decide when and how to call it -- keep them precise.
"""

import db


def create_department(name: str) -> dict:
    """Create a new department (or team/category). Use this before assigning
    tasks to a department that doesn't exist yet."""
    return db.create_department(name)


def list_departments() -> list[dict]:
    """List every department currently tracked."""
    return db.list_departments()


def add_member(name: str, department_name: str, role: str = "contributor",
                weekly_capacity_hours: float = 40) -> dict:
    """Add a person to a department, with their weekly capacity in hours
    (used to compute workload). Creates the department if it doesn't exist."""
    return db.create_member(name, department_name, role, weekly_capacity_hours)


def list_members(department_name: str | None = None) -> list[dict]:
    """List people, optionally filtered to one department."""
    return db.list_members(department_name)


def create_task(title: str, department_name: str = "Personal", description: str = "",
                 assignee_name: str | None = None, priority: str = "medium",
                 estimated_hours: float | None = None, due_date: str | None = None) -> dict:
    """Create a new task/work item. priority is one of: low, medium, high, urgent.
    due_date should be an ISO date string like '2026-08-01' if given.
    If assignee_name is omitted, the task is created unassigned."""
    return db.create_task(title, department_name, description, assignee_name,
                           priority, estimated_hours, due_date)


def update_task_status(task_id: int, status: str) -> dict:
    """Update a task's status. status is one of: todo, in_progress, blocked, done."""
    return db.update_task_status(task_id, status)


def reassign_task(task_id: int, assignee_name: str) -> dict:
    """Reassign an existing task to a different person by name."""
    return db.reassign_task(task_id, assignee_name)


def list_tasks(department_name: str | None = None, status: str | None = None,
               assignee_name: str | None = None) -> list[dict]:
    """List tasks, optionally filtered by department, status
    (todo/in_progress/blocked/done), and/or assignee name."""
    return db.list_tasks(department_name, status, assignee_name)


def workload_report(department_name: str | None = None) -> list[dict]:
    """Get each person's open task hours vs. their weekly capacity, so you can
    see who is overloaded and who has room, optionally scoped to one department.
    Use this before assigning a new task if you want to balance workload."""
    return db.workload_report(department_name)


ALL_TOOLS = [
    create_department,
    list_departments,
    add_member,
    list_members,
    create_task,
    update_task_status,
    reassign_task,
    list_tasks,
    workload_report,
]