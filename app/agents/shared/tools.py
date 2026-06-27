"""Tools ADK compartidas: MySQL y ChromaDB."""

from __future__ import annotations

from typing import Any

from app.agents.shared.runtime import get_agent_runtime
from app.core.config import settings
from app.diagnostics.diagnostic_service import DiagnosticService
from app.recommendations.recommendation_service import RecommendationService


def search_subtopic_material(
    query: str,
    subtopic_id: int,
    top_k: int | None = None,
) -> dict[str, Any]:
    """Busca material de referencia indexado en ChromaDB para un subtema."""
    runtime = get_agent_runtime()
    results = runtime.rag_service.search(
        query=query,
        top_k=top_k or settings.tutor_rag_top_k,
        subtopic_id=subtopic_id,
    )

    fragments = []
    for result in results:
        source = {
            "id": result.id,
            "score": result.score,
            "text": result.text,
            "metadata": result.metadata,
        }
        runtime.rag_sources.append(source)
        fragments.append(source)

    if not fragments:
        return {
            "subtopic_id": subtopic_id,
            "fragments": [],
            "message": "No se encontró material indexado para este subtema.",
        }

    return {
        "subtopic_id": subtopic_id,
        "fragments": fragments,
        "message": f"Se encontraron {len(fragments)} fragmentos relevantes.",
    }


def get_exam_diagnostic_report(student_exam_id: int) -> dict[str, Any]:
    """Obtiene el diagnóstico académico post-examen desde MySQL."""
    runtime = get_agent_runtime()
    report = DiagnosticService(runtime.session).get_diagnostic(student_exam_id)
    runtime.metadata["diagnostic_report"] = report

    return {
        "student_exam_id": report.student_exam_id,
        "global_score_percent": str(report.global_score_percent),
        "total_questions": report.total_questions,
        "correct_answers": report.correct_answers,
        "strengths": report.strengths,
        "weaknesses": report.weaknesses,
        "areas": [_item_to_dict(i) for i in report.areas],
        "subtopics": [_item_to_dict(i) for i in report.subtopics],
    }


def get_study_plan_summary(student_exam_id: int) -> dict[str, Any]:
    """Obtiene recomendaciones de estudio basadas en el diagnóstico."""
    runtime = get_agent_runtime()
    plan = RecommendationService(runtime.session).get_study_plan(student_exam_id)
    runtime.metadata["study_plan"] = plan

    return {
        "student_exam_id": plan.student_exam_id,
        "global_score_percent": str(plan.global_score_percent),
        "estimated_days": plan.estimated_days,
        "focus_subtopics": plan.focus_subtopics,
        "recommendations": [
            {
                "entity_name": r.entity_name,
                "score_percent": str(r.score_percent),
                "resource_type": r.resource_type.value,
                "message": r.message,
            }
            for r in plan.recommendations
        ],
    }


def _item_to_dict(item) -> dict[str, Any]:
    return {
        "entity_id": item.entity_id,
        "name": item.name,
        "score_percent": str(item.score_percent),
        "level": item.level.value,
        "correct_answers": item.correct_answers,
        "total_questions": item.total_questions,
    }
