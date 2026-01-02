from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.orm import Session
from typing import Dict, Any
import json
import uuid

from app.database import SessionLocal
from app.repositories import (
    CaseRepository, ConversationRepository, IntakeRepository,
    ToolCallRepository
)
from app.services.visa_classifier import VisaClassifierService
from app.services.intake_service import IntakeService
from app.services.document_checklist import DocumentChecklistService
from app.agent.tools import AgentTools
from app.agent.graph import IntakeAgentGraph
from app.agent.state import AgentState
from app.models import CaseStatus, VisaBucket
from app.schemas.intake import UserProfile

router = APIRouter(prefix="/api")


def get_agent_graph(db: Session) -> IntakeAgentGraph:
    case_repo = CaseRepository(db)
    conversation_repo = ConversationRepository(db)
    intake_repo = IntakeRepository(db)
    tool_call_repo = ToolCallRepository(db)
    
    visa_classifier = VisaClassifierService()
    intake_service = IntakeService(intake_repo)
    document_checklist_service = DocumentChecklistService()
    
    tools = AgentTools(
        case_repo=case_repo,
        intake_repo=intake_repo,
        conversation_repo=conversation_repo,
        tool_call_repo=tool_call_repo,
        visa_classifier=visa_classifier,
        intake_service=intake_service,
        document_checklist_service=document_checklist_service,
    )
    
    return IntakeAgentGraph(tools)


@router.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket):
    await websocket.accept()
    
    session_id = None
    case_id = None
    
    try:
        while True:
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            message_type = message_data.get("type", "message")
            
            if message_type == "init":
                session_id = message_data.get("session_id") or str(uuid.uuid4())
                await websocket.send_json({
                    "type": "session",
                    "session_id": session_id
                })
                continue
            
            if not session_id:
                session_id = str(uuid.uuid4())
            
            user_message = message_data.get("message", "")
            
            if not user_message:
                continue
            
            db = SessionLocal()
            try:
                case_repo = CaseRepository(db)
                conversation_repo = ConversationRepository(db)
                
                case = case_repo.get_case_by_session_id(session_id)
                if not case:
                    case = case_repo.create_case(session_id)
                
                case_id = case.id
                
                conversation_repo.add_message(case_id, "user", user_message)
                
                agent_graph = get_agent_graph(db)
                
                messages = [
                    {"role": msg.role, "content": msg.content}
                    for msg in conversation_repo.get_messages(case_id, limit=20)
                ]
                
                state: AgentState = {
                    "session_id": session_id,
                    "case_id": case_id,
                    "messages": messages,
                    "user_profile": UserProfile(),
                    "visa_bucket": case.visa_bucket,
                    "case_status": case.status,
                    "intake_progress": {},
                    "tool_calls": [],
                    "handoff_triggered": False,
                }
                
                updated_state = agent_graph.process_message(state)
                
                assistant_message = updated_state["messages"][-1]["content"]
                
                conversation_repo.add_message(case_id, "assistant", assistant_message)
                
                if updated_state.get("visa_bucket") and not case.visa_bucket:
                    case_repo.update_case_status(
                        case_id,
                        CaseStatus.INTAKE,
                        updated_state["visa_bucket"]
                    )
                
                if updated_state.get("handoff_triggered"):
                    from app.repositories import HandoffRepository
                    handoff_repo = HandoffRepository(db)
                    handoff_repo.create_handoff(
                        case_id,
                        "intake_complete",
                        f"Case {case_id} ready for attorney review"
                    )
                
                await websocket.send_json({
                    "type": "message",
                    "role": "assistant",
                    "content": assistant_message,
                    "case_id": case_id,
                    "status": case.status.value
                })
                
            finally:
                db.close()
                
    except WebSocketDisconnect:
        pass
    except Exception as e:
        await websocket.send_json({
            "type": "error",
            "message": str(e)
        })

