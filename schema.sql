-- Work Agent DB schema
-- Designed to start with a single person and scale to multiple departments/employees.

CREATE TABLE IF NOT EXISTS departments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,          -- e.g. 'Personal', 'Engineering', 'Sales'
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    department_id INTEGER REFERENCES departments(id),
    role TEXT,                          -- e.g. 'lead', 'contributor'
    weekly_capacity_hours REAL DEFAULT 40,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    department_id INTEGER REFERENCES departments(id),
    assignee_id INTEGER REFERENCES members(id),
    status TEXT NOT NULL DEFAULT 'todo',      -- todo | in_progress | blocked | done
    priority TEXT NOT NULL DEFAULT 'medium',  -- low | medium | high | urgent
    estimated_hours REAL,
    due_date TEXT,                             -- ISO date
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS task_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id INTEGER REFERENCES tasks(id),
    event TEXT NOT NULL,                -- e.g. 'created', 'reassigned', 'status_changed'
    detail TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

-- A default 'Personal' department so the agent works out of the box for solo use.
INSERT OR IGNORE INTO departments (id, name) VALUES (1, 'Personal');