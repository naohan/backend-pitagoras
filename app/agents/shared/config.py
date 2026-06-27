"""Configuración ADK/LLM compartida por todos los agentes."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

from app.agents.exceptions import LLMConfigurationError
from app.core.config import settings


@dataclass(frozen=True)
class AgentConfig:
    app_name: str
    agent_name: str
    description: str
    temperature: float = 0.3


def ensure_adk_env() -> None:
    """Mapea variables del proyecto a las que espera Google ADK."""
    if settings.gemini_api_key and not os.environ.get("GOOGLE_API_KEY"):
        os.environ["GOOGLE_API_KEY"] = settings.gemini_api_key
    if settings.openai_api_key and not os.environ.get("OPENAI_API_KEY"):
        os.environ["OPENAI_API_KEY"] = settings.openai_api_key


def resolve_adk_model(*, temperature: float = 0.3) -> Any:
    """Resuelve el modelo ADK según LLM_PROVIDER."""
    ensure_adk_env()

    if settings.llm_provider == "gemini":
        if not settings.gemini_api_key:
            raise LLMConfigurationError("GEMINI_API_KEY is required when LLM_PROVIDER=gemini")
        return settings.gemini_model

    if settings.llm_provider == "openai":
        if not settings.openai_api_key:
            raise LLMConfigurationError("OPENAI_API_KEY is required when LLM_PROVIDER=openai")
        try:
            from google.adk.models.lite_llm import LiteLlm
        except ImportError as exc:
            raise LLMConfigurationError(
                "OpenAI con ADK requiere google-adk[extensions]: "
                "pip install 'google-adk[extensions]'"
            ) from exc
        return LiteLlm(model=settings.openai_model, temperature=temperature)

    raise LLMConfigurationError(f"Unsupported LLM provider: {settings.llm_provider}")


def resolve_model_label() -> tuple[str, str]:
    if settings.llm_provider == "openai":
        return settings.openai_model, "openai"
    return settings.gemini_model, "gemini"
