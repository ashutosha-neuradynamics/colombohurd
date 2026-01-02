# Colombo & Hurd Intake Agent — Implementation Plan (TDD, incremental)

## Guiding approach
- Use **LangGraph** to model the workflow as a state machine: triage → selection → intake → docs → scheduling → handoff.
- Use **FastAPI** for APIs, persistence, auth/session, and integrations.
- Implement in **small TDD increments**: each step adds a test, makes it pass, then refactors.

## Milestones / steps

### 0) Repo scaffolding + dev ergonomics
- [x] Create Python project scaffold (FastAPI app layout, dependency management, env config)
- [x] Add test runner setup (pytest) and CI-friendly commands
- [x] Add base lint/format config (only if repo expects it)

**TDD checkpoint:** ✅ a minimal `/health` endpoint test passes.

---

### 1) Data model + persistence (Postgres)
- [x] Define DB models for: `Case`, `ConversationMessage`, `ToolCallLog`, `IntakeAnswer`, `Document`, `Booking`
- [x] Add migrations strategy (Alembic with initial migration)

**Status:** ✅ Complete - All models and repositories implemented.

---

### 2) JSON schemas / Pydantic models for intake
- [x] Create `VisaBucket` enum and a minimal `UserProfile` model
- [x] Create intake models (MVP) for EB-2 NIW and EB-1A
- [x] Implement "completeness" and "next_question" selection logic

**Status:** ✅ Complete - Intake schemas and services implemented.

---

### 3) LangGraph agent core (tooling + state)
- [x] Define graph state (session_id, case_id, visa_bucket, user_profile, intake_progress)
- [x] Implement tool functions (FastAPI services underneath):
  - `get_visa_recommendation(user_profile)`
  - `start_intake(case_type)`
  - `save_answer(section, field, value)`
  - `get_next_question(case_id)`
  - `generate_document_checklist(case_type, profile)`
- [x] Add policy guardrails: disclaimers + advice refusal + handoff triggers

**Status:** ✅ Complete - LangGraph state machine with all tools implemented.

---

### 4) Chat API (WebSocket streaming)
- [x] Implement WebSocket endpoint `/ws/chat` that:
  - loads session state
  - runs LangGraph for one turn
  - streams assistant tokens via WebSocket
  - logs messages + tool calls

**Status:** ✅ Complete - WebSocket chat API implemented.

---

### 5) Document uploads + checklist
- [x] Implement `POST /cases/{case_id}/documents` for uploads
- [x] Store metadata in DB and content in local filesystem (dev)
- [x] Connect checklist categories to upload UI fields

**Status:** ✅ Complete - Document upload API and checklist service implemented.

---

### 6) Scheduling integration (Google Calendar)
- [x] Integrate Google Calendar API
- [x] Implement `POST /cases/{case_id}/bookings` + tool `book_consultation`
- [x] Email confirmation hooks

**Status:** ✅ Complete - Google Calendar service and booking API implemented.

---

### 7) Human handoff + internal notifications
- [x] Define handoff conditions (intake complete, user requests advice, high complexity)
- [x] Notification service (email first; WhatsApp optional later)
- [x] Generate internal summary (triage + intake + docs)

**Status:** ✅ Complete - Handoff API and notification service implemented.

---

### 8) Docker setup
- [x] Dockerfile for application
- [x] docker-compose.yml with PostgreSQL
- [x] Initial database migration
- [x] Environment configuration

**Status:** ✅ Complete - Full Docker setup with database and application containers.

## Decisions confirmed
1. **Visa buckets for MVP**: EB-2 NIW and EB-1A
2. **Scheduling provider**: Google Calendar
3. **CRM/case-management destination**: Database storage
4. **Storage**: Local filesystem for development
5. **Chat surface**: WebSocket API implementation


