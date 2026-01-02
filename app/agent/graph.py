from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from app.agent.state import AgentState
from app.agent.tools import AgentTools
from app.models import CaseStatus
from app.schemas.intake import UserProfile
from app.config import settings


class IntakeAgentGraph:
    DISCLAIMER = (
        "IMPORTANT DISCLAIMER: I am an AI assistant helping with intake information collection. "
        "I am NOT a lawyer and cannot provide legal advice. All information provided is for "
        "intake purposes only. An attorney will review your case and provide legal guidance."
    )

    def __init__(self, tools: AgentTools):
        self.tools = tools
        self.llm = ChatOpenAI(model="gpt-4", temperature=0.7, api_key=settings.openai_api_key)
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        workflow = StateGraph(AgentState)

        # Router node ensures a single-step execution per user message.
        workflow.add_node("route", self._route_node)
        workflow.add_node("triage", self._triage_node)
        workflow.add_node("classify", self._classify_node)
        workflow.add_node("intake", self._intake_node)
        workflow.add_node("documents", self._documents_node)
        workflow.add_node("scheduling", self._scheduling_node)
        workflow.add_node("handoff", self._handoff_node)

        workflow.set_entry_point("route")

        workflow.add_conditional_edges(
            "route",
            self._route_next,
            {
                "triage": "triage",
                "classify": "classify",
                "intake": "intake",
                "documents": "documents",
                "scheduling": "scheduling",
                "handoff": "handoff",
                "end": END,
            },
        )

        # Single-step: once a node runs, end the invocation. The next user message
        # will trigger the next step via routing.
        workflow.add_edge("triage", END)
        workflow.add_edge("classify", END)
        workflow.add_edge("intake", END)
        workflow.add_edge("documents", END)
        workflow.add_edge("scheduling", END)
        workflow.add_edge("handoff", END)

        return workflow.compile()

    def _route_node(self, state: AgentState) -> AgentState:
        return state

    def _route_next(self, state: AgentState) -> str:
        status = state.get("case_status", CaseStatus.TRIAGE)

        # If we have enough data to classify while still in triage, do that.
        if status == CaseStatus.TRIAGE:
            user_profile = state.get("user_profile")
            if user_profile and user_profile.profession and user_profile.objective:
                return "classify"
            return "triage"

        if status == CaseStatus.INTAKE:
            return "intake"
        if status == CaseStatus.DOCUMENTS:
            return "documents"
        if status == CaseStatus.SCHEDULED:
            return "scheduling"
        if status == CaseStatus.HANDOFF:
            return "handoff"

        return "triage"

    def _triage_node(self, state: AgentState) -> AgentState:
        messages = state.get("messages", [])
        if not messages:
            return state

        last_message = messages[-1]
        if last_message.get("role") != "user":
            return state

        system_prompt = f"""{self.DISCLAIMER}

You are helping a potential client with visa intake. Start by asking:
1. Why are you seeking a visa? (work, investment, family, etc.)
2. What is your profession?
3. Where are you currently located?
4. What is your timeline?

Be friendly, professional, and collect this information naturally through conversation."""

        llm_messages = [SystemMessage(content=system_prompt)]
        for msg in messages[-5:]:
            if msg["role"] == "user":
                llm_messages.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "assistant":
                llm_messages.append(AIMessage(content=msg["content"]))

        response = self.llm.invoke(llm_messages)

        state["messages"].append({"role": "assistant", "content": response.content})

        return state

    def _classify_node(self, state: AgentState) -> AgentState:
        user_profile = state.get("user_profile")
        if not user_profile:
            user_profile = UserProfile()

        result = self.tools.get_visa_recommendation_tool(user_profile)
        recommendations = result["recommendations"]

        if recommendations:
            rec_text = "\n\n".join(
                [
                    f"**{r['visa_bucket'].value}** (Confidence: {r['confidence']:.0%})\n"
                    f"{r['reason']}"
                    for r in recommendations
                ]
            )

            response = f"{result['message']}\n\n{rec_text}\n\nWould you like to proceed with one of these options?"
        else:
            response = "I need more information to recommend a visa type. Let's continue with some questions."

        state["messages"].append({"role": "assistant", "content": response})

        return state

    def _intake_node(self, state: AgentState) -> AgentState:
        case_id = state.get("case_id")
        visa_bucket = state.get("visa_bucket")

        if not case_id or not visa_bucket:
            return state

        next_q = self.tools.get_next_question_tool(case_id, visa_bucket)

        if next_q:
            response = next_q["question"]
        else:
            completeness = self.tools.intake_service.calculate_completeness(case_id, visa_bucket)
            if completeness.completeness_score >= 0.7:
                response = "Great! We have enough information to proceed. Let's move on to document collection."
            else:
                response = "I need a bit more information. Let me ask you a few more questions."

        state["messages"].append({"role": "assistant", "content": response})

        return state

    def _documents_node(self, state: AgentState) -> AgentState:
        case_id = state.get("case_id")
        visa_bucket = state.get("visa_bucket")
        user_profile = state.get("user_profile") or UserProfile()

        if not case_id or not visa_bucket:
            return state

        checklist_result = self.tools.generate_document_checklist_tool(
            case_id, visa_bucket, user_profile
        )

        checklist_text = "\n".join(
            [
                f"- {doc['document']} ({'Required' if doc['required'] else 'Optional'})"
                for doc in checklist_result["checklist"]
            ]
        )

        response = f"{checklist_result['message']}\n\n{checklist_text}\n\nYou can upload documents now or schedule a consultation."

        state["messages"].append({"role": "assistant", "content": response})

        return state

    def _scheduling_node(self, state: AgentState) -> AgentState:
        response = "Would you like to schedule a consultation? Please let me know your preferred time and timezone."

        state["messages"].append({"role": "assistant", "content": response})

        return state

    def _handoff_node(self, state: AgentState) -> AgentState:
        response = (
            "Thank you for providing this information. Your case has been flagged for attorney review. "
            "You will receive an email confirmation shortly with next steps."
        )

        state["messages"].append({"role": "assistant", "content": response})

        state["handoff_triggered"] = True

        return state

    def process_message(self, state: AgentState) -> AgentState:
        # Ensure we never recurse/loop within a single user turn.
        return self.graph.invoke(state, config={"recursion_limit": 25})
