"""Servicio del orquestador LangGraph."""

from __future__ import annotations

from typing import TypeVar

from sqlalchemy.orm import Session

from app.agents.exceptions import LLMRequestError, TutorError
from app.agents.types import AgentResponse, TutorExplanation
from app.diagnostics.exceptions import DiagnosticError
from app.orchestrator.exceptions import OrchestratorRoutingError
from app.orchestrator.graph import build_orchestrator_graph
from app.orchestrator.types import AgentName, OrchestratorState
from app.rag.rag_service import RAGService

T = TypeVar("T", TutorExplanation, AgentResponse)


class OrchestratorService:
    """Orquestador: decide qué agente ejecutar según la intención."""

    def __init__(
        self,
        session: Session,
        rag_service: RAGService | None = None,
    ) -> None:
        self._session = session
        self._rag = rag_service
        self._graph = build_orchestrator_graph(session, rag_service)

    def explain_question(
        self,
        question_id: int,
        *,
        student_message: str | None = None,
        selected_option_id: int | None = None,
        top_k: int | None = None,
    ) -> TutorExplanation:
        result = self._invoke(
            {
                "agent_name": AgentName.TUTOR.value,
                "question_id": question_id,
                "student_message": student_message,
                "selected_option_id": selected_option_id,
                "top_k": top_k,
            }
        )
        if not isinstance(result, TutorExplanation):
            raise OrchestratorRoutingError("El orquestador no devolvió una respuesta de tutor.")
        return result

    def analyze_diagnostic(self, student_exam_id: int) -> AgentResponse:
        return self._invoke_agent(
            AgentName.DIAGNOSTIC,
            {"student_exam_id": student_exam_id},
        )

    def motivate_student(
        self,
        student_exam_id: int,
        *,
        student_message: str | None = None,
    ) -> AgentResponse:
        return self._invoke_agent(
            AgentName.MOTIVATOR,
            {
                "student_exam_id": student_exam_id,
                "student_message": student_message,
            },
        )

    def parent_report(self, student_exam_id: int) -> AgentResponse:
        return self._invoke_agent(
            AgentName.PARENTS,
            {"student_exam_id": student_exam_id},
        )

    def _invoke_agent(self, agent_name: AgentName, payload: OrchestratorState) -> AgentResponse:
        payload = {**payload, "agent_name": agent_name.value}
        result = self._invoke(payload)
        if not isinstance(result, AgentResponse):
            raise OrchestratorRoutingError(
                f"El orquestador no devolvió una respuesta del agente {agent_name.value}."
            )
        return result

    def _invoke(self, initial_state: OrchestratorState) -> TutorExplanation | AgentResponse:
        try:
            final_state = self._graph.invoke(initial_state)
        except (TutorError, DiagnosticError):
            raise
        except Exception as exc:
            raise LLMRequestError(str(exc)) from exc

        if final_state.get("error"):
            raise OrchestratorRoutingError(final_state["error"])

        result = final_state.get("result")
        if result is None:
            raise OrchestratorRoutingError("El orquestador no produjo resultado.")

        return result
