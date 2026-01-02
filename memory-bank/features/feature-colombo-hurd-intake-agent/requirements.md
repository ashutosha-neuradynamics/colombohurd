# Colombo & Hurd Intake Agent (Chat + Automation) — Requirements

## Goal
Build an agentic AI system that chats with prospective clients and **drives the firm’s visa/intake workflow** through structured data capture, document collection, and consultation scheduling, while enforcing **law-firm safe-guards** (no legal advice; human-in-the-loop for attorney decisions and legally binding steps).

## Non-goals (explicit)
- Not an automated “file the visa petition” system.
- Not a substitute for attorney review or legal advice.
- Not a system that provides legal conclusions; it may provide informational guidance and triage suggestions with disclaimers.

## Primary user journey (draft)
1. **Triage / routing**
   - Identify the user’s objective (work, investment, family, etc.), current location, timeline, and basic background.
   - Classify into likely visa buckets (e.g., EB-1A, EB-2 NIW, E-2, L-1, family).
   - Provide 1–2 likely options and explain that an attorney will confirm.
2. **Intake data collection**
   - Collect structured data required by the firm for the selected path.
   - Ask one question at a time, validate answers, and allow “I don’t know” + follow-up.
3. **Documents & evidence**
   - Generate a personalized checklist by visa bucket and profile signals.
   - Support uploads; store and associate uploads with the case record.
4. **Schedule consultation**
   - Offer available times, confirm timezone, book a consult.
   - Send confirmations to user and internal staff.
5. **Handoff to humans**
   - Trigger review by attorney/paralegal when thresholds are met (e.g., intake complete, consult booked).

## Compliance / safety requirements
- The assistant must show **clear disclaimers** that it is not a lawyer and cannot provide legal advice.
- The assistant must support **human-in-the-loop escalation** at defined points:
  - Before retainer engagement
  - Before any filing decisions or legal conclusions
  - If user requests legal advice or sensitive determinations
- Maintain audit logs: questions asked, answers provided, tool calls, and handoff events.

## Functional requirements
### Chat experience
- Streaming responses.
- Session continuity (resume later).
- Multi-step “form filling” mode backed by schemas.

### Case classification (visa routing)
- Input: triage answers + optional resume/CV text.
- Output: ranked visa buckets + confidence + “why” (non-legal, informational) + recommended next questions.

### Intake schemas and validation
- Each case type has a JSON schema (or Pydantic model) with:
  - Required fields
  - Optional fields
  - Validation rules (types, formats, allowed values)
- The agent can:
  - Start an intake for a case type
  - Save answers field-by-field
  - Determine the next missing/most important field
  - Produce a “completeness” score

### Document collection
- Generate a document checklist per case type and user profile.
- Upload documents (web UI) and store metadata:
  - filename, content type, size, upload time, checksum
  - linked case_id and document category

### Scheduling
- Integrate with a scheduling provider (TBD: Calendly / Google Calendar / Microsoft).
- Collect preferred time ranges and timezone.
- Book a meeting and store booking confirmation.

### Notifications
- Email confirmations to:
  - The user
  - The internal team (configurable distribution)
- Templates for: intake started, consult booked, documents requested, handoff triggered.

### Admin / internal review (minimal)
- Internal view to list cases and see:
  - triage summary
  - intake completeness
  - uploaded docs
  - booked consult details

## Data & storage requirements
- Persist:
  - users (or anonymous sessions)
  - conversations (messages + tool calls)
  - cases (case_id, visa bucket, status)
  - intake answers (structured)
  - documents (metadata + storage pointer)
  - scheduling events
- Database: PostgreSQL.

## Tech constraints (as requested)
- Backend: **FastAPI**
- Agent orchestration: **LangGraph**

## Decisions confirmed
1. **Chat surface**: WebSocket API implementation (MVP)
2. **Scheduling provider**: Google Calendar integration
3. **Internal system destination**: Database (DB) storage with email summaries
4. **Document storage**: Local filesystem for development
5. **Supported visa buckets for MVP**: EB-2 NIW and EB-1A


