# Colombo & Hurd Intake Agent

AI agentic system for automating visa intake workflow at Colombo & Hurd Law Firm.

## Tech Stack

- **Backend**: FastAPI
- **Frontend**: React + TypeScript
- **Agent Orchestration**: LangGraph
- **Database**: PostgreSQL
- **Chat**: WebSocket API
- **Scheduling**: Google Calendar

## Quick Start with Docker

1. Create a `.env` file in the root directory:
```env
DATABASE_URL=postgresql://colombohurd:colombohurd@db:5432/colombohurd
OPENAI_API_KEY=your_openai_api_key_here
GOOGLE_CALENDAR_CLIENT_ID=your_google_client_id
GOOGLE_CALENDAR_CLIENT_SECRET=your_google_client_secret
SECRET_KEY=your_secret_key_for_sessions
ENVIRONMENT=development
DOCUMENT_STORAGE_PATH=./storage/documents
INTERNAL_NOTIFICATION_EMAILS=admin@colombohurdlaw.com
```

2. Build and start all services:
```bash
docker-compose up --build
```

3. Access the application:
   - **Frontend**: http://localhost:3000
   - **Backend API**: http://localhost:8000
   - **API Docs**: http://localhost:8000/docs

## Manual Setup

### Backend

1. Install dependencies:
```bash
pip install -e ".[dev]"
```

2. Set up environment variables (create `.env`):
```env
DATABASE_URL=postgresql://user:password@localhost/colombohurd
OPENAI_API_KEY=your_key_here
GOOGLE_CALENDAR_CLIENT_ID=your_client_id
GOOGLE_CALENDAR_CLIENT_SECRET=your_client_secret
```

3. Run database migrations:
```bash
alembic upgrade head
```

4. Start the server:
```bash
uvicorn app.main:app --reload
```

### Frontend

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm start
```

The frontend will open at `http://localhost:3000`

## API Endpoints

### WebSocket Chat
- `ws://localhost:8000/api/ws/chat` - Real-time chat interface

### REST API
- `GET /health` - Health check
- `POST /api/cases/{case_id}/documents` - Upload document
- `GET /api/cases/{case_id}/documents` - List documents
- `POST /api/cases/{case_id}/bookings` - Create booking
- `GET /api/cases/{case_id}/bookings` - List bookings
- `POST /api/cases/{case_id}/handoff` - Trigger handoff to attorney

## Project Structure

```
colobohurd/
├── app/                    # Backend FastAPI application
│   ├── agent/             # LangGraph state machine
│   ├── api/               # FastAPI routes
│   ├── models.py          # SQLAlchemy models
│   ├── repositories.py    # Data access layer
│   ├── schemas/           # Pydantic models
│   ├── services/          # Business logic
│   └── main.py            # FastAPI app
├── frontend/               # React frontend application
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── hooks/        # Custom hooks
│   │   └── types/        # TypeScript types
│   └── public/
├── alembic/               # Database migrations
├── docker-compose.yml     # Docker orchestration
└── pyproject.toml         # Python dependencies
```

## Features

- **Visa Classification**: EB-2 NIW and EB-1A support
- **Intake Forms**: Structured data collection
- **Document Management**: Upload and checklist generation
- **Scheduling**: Google Calendar integration
- **Notifications**: Email notifications for handoffs
- **Human-in-the-loop**: Attorney review triggers
- **Real-time Chat**: WebSocket-based chat interface
- **Modern UI**: Professional, responsive design

## Development

See `memory-bank/features/feature-colombo-hurd-intake-agent/` for detailed requirements and implementation plan.
