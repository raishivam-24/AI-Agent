# Phase 1 — Dispatch Repository Audit

**Project:** Dispatch  
**Repository:** https://github.com/raishivam-24/AI-Agent  
**Audited ref:** main  
**Audit date:** 2026-12-09  
**Status:** Audit and migration assessment complete

## 1. Executive summary

The repository contains a small, single-user work-management prototype. It provides a chat-driven FastAPI endpoint, a Google Antigravity agent, Python task-management tools, a SQLite data-access layer, a SQL schema, and a single-page HTML frontend.

It is a useful proof of concept, but it does not yet implement the finalized Dispatch SaaS architecture:

- Product: Dispatch
- AI: Gemini-first through a provider-independent adapter
- Database: shared PostgreSQL with organization_id and PostgreSQL Row-Level Security (RLS)
- Operating model: human employees and AI agents
- Autonomy: controlled, with backend-enforced permissions and human approvals

The recommended approach is to retain the prototype as a behavioral reference while introducing the new architecture in small, testable increments.

## 2. Repository snapshot

The default branch is main. The repository currently exposes one branch and one initial commit, titled First commit.

Observed root files and directories:

| Path | Observed purpose |
|---|---|
| README.md | Prototype overview and local run instructions |
| agent.py | Creates the Google Antigravity agent |
| db.py | SQLite data-access functions |
| schema.sql | SQLite schema for departments, members, tasks and task events |
| tools.py | Functions exposed to the agent |
| server.py | FastAPI application and chat endpoint |
| frontend/index.html | Single-page chat interface |
| requirements.txt | Three unpinned Python dependencies |
| work_agent.db | Committed SQLite database file |
| __pycache__/ | Committed Python bytecode files |

The observed source tree contains no visible test directory, migration framework, frontend package manifest, CI workflow, or deployment configuration.

## 3. Current implementation assessment

### Backend and API

- FastAPI exposes POST /chat.
- The request and response models contain only a message and reply.
- The agent is initialized during application lifespan and held in a module-level variable.
- The frontend is served through FastAPI static files.
- CORS currently allows every origin, method and header.

**Assessment:** Suitable for a local prototype, but not ready for authenticated multi-user traffic. The shared agent lifecycle, request identity, CORS policy, error handling and API boundaries need redesign before SaaS exposure.

### AI integration

- agent.py imports Agent, LocalAgentConfig and CapabilitiesConfig from google.antigravity.
- The configured agent receives the complete tool list.
- The README describes the implementation as using the Google Antigravity SDK (Gemini).
- The current implementation is directly coupled to that SDK rather than to a Dispatch-owned provider interface.

**Assessment:** Keep the current adapter as a prototype/reference. Introduce a provider contract before adding more agents. Gemini should be the first implementation behind that contract; department agents and business services must not import provider-specific SDK types directly.

### Database

- The current schema uses SQLite-specific types and syntax, including INTEGER PRIMARY KEY AUTOINCREMENT and INSERT OR IGNORE.
- Existing entities are departments, members, tasks and task events.
- There is no organization or tenant identifier.
- There are no PostgreSQL migrations or RLS policies.
- The data-access module opens SQLite connections directly.

**Assessment:** The existing database is not a safe foundation for multi-tenant SaaS. Create a PostgreSQL schema and migration path. Do not attempt a blind SQLite-to-PostgreSQL text replacement.

### Frontend

- The frontend is one static HTML document.
- It is a chat console rather than a multi-workspace SaaS application.
- The current visual theme is dark.
- The finalized Dispatch direction is a white-background Next.js and TypeScript application with a reusable design system and purposeful motion.

**Assessment:** Treat the existing page as a prototype reference. Build the new frontend in a separate application structure after API contracts and authentication are established.

### Security and tenancy

Observed gaps:

- No authentication or session-to-user identity.
- No organization membership model.
- No role-based access control or resource authorization.
- No tenant-scoped data model or PostgreSQL RLS.
- The agent is configured with broad capabilities and its complete tool list.
- CORS is permissive.
- No visible audit or approval subsystem.

**Assessment:** These are launch blockers, not optional enhancements. The backend policy layer must authorize every agent tool call and every protected user action. An agent must never approve its own sensitive action or grant itself permissions.

### Quality and operations

- No visible automated tests.
- Dependencies in requirements.txt are not pinned.
- No visible CI workflow, structured observability setup, worker process or deployment configuration.
- Python bytecode is committed.
- A SQLite database binary is committed.

**Assessment:** Establish test, dependency, repository hygiene and operational conventions before feature expansion.

## 4. Risk register

| Priority | Finding | Required response |
|---|---|---|
| Critical | No authentication or tenant isolation | Implement identity, organization membership and RLS before multi-user data |
| Critical | Broad agent tool access | Introduce scoped agent identities and a deterministic policy engine |
| High | Permissive CORS | Replace wildcard origins with explicit environment configuration |
| High | Shared process-level agent instance | Design request-scoped identity and durable agent-run orchestration |
| High | Committed SQLite database | Inspect its contents and determine whether it contains real or sensitive data |
| Medium | Committed Python bytecode | Remove generated artifacts from version control and add ignore rules |
| Medium | No visible automated tests | Add unit, integration and authorization tests |
| Medium | Unpinned dependencies | Add reproducible dependency constraints and lock strategy |
| Medium | Dark single-page frontend | Migrate to the approved white-background Next.js application |

## 5. Keep, refactor, replace

| Existing component | Decision | Reason |
|---|---|---|
| Task and workload behavior | Keep as reference | Useful prototype behavior |
| Agent instructions | Refactor | Move business rules into versioned agent configuration |
| tools.py functions | Refactor | Replace direct data calls with authorized application services |
| Google Antigravity integration | Isolate | Preserve Gemini-first direction without provider lock-in |
| SQLite schema and db.py | Replace incrementally | PostgreSQL, tenant keys, migrations and RLS are required |
| FastAPI application | Refactor | Retain FastAPI, establish modular API boundaries |
| Static HTML frontend | Replace incrementally | Next.js, TypeScript and the approved design system |
| Committed database and bytecode | Investigate and clean | Avoid shipping runtime state and generated artifacts |

## 6. Target migration sequence

1. Establish repository conventions, environment configuration, dependency management and automated checks.
2. Create the modular FastAPI application structure without deleting the prototype prematurely.
3. Introduce PostgreSQL, migration tooling, organization-scoped data models and RLS.
4. Add authentication, memberships, roles and backend authorization.
5. Introduce the provider-independent AI contract and Gemini adapter.
6. Move agent tools behind authorized application services.
7. Add durable agent runs, background workers, approvals and audit records.
8. Build the Next.js frontend against versioned API contracts.
9. Add integrations through organization-scoped connector adapters.
10. Validate tenant isolation, permissions, retries, observability and production readiness.

## 7. Phase 1 exit criteria

This repository-audit phase is complete when:

- The current repository structure and implementation have been inspected.
- The existing prototype's capabilities and limitations are documented.
- Architecture gaps and security risks are recorded.
- Keep/refactor/replace decisions are documented.
- A migration sequence is established.
- The next implementation phase can begin without guessing about the existing system.

**Phase 1 result:** Complete — repository audit and migration assessment. This does not mean authentication, PostgreSQL migration, RLS or the full SaaS foundation have already been implemented.

## 8. Validation boundaries

This audit was performed by inspecting the repository's GitHub metadata, source files and committed tree. No local checkout was created, no application code was executed, and no automated tests or deployment checks were run as part of this audit.

The SQLite database contents were not inspected. Its presence in the public repository is recorded as a risk requiring a separate review before removal or history rewriting.

## 9. Next phase

**Phase 2 — SaaS foundation implementation**

Proposed scope:

- Backend project structure and configuration.
- PostgreSQL connection and migration framework.
- Initial organization, user and membership schema.
- Tenant context propagation.
- PostgreSQL RLS policies and isolation tests.
- Authentication and authorization foundations.
- Environment-specific configuration and secure secret handling.

Phase 2 should not begin by granting AI agents broad database access. The organization and policy boundaries must be established first.
