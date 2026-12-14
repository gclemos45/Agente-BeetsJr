"""Configuração centralizada da instância do LLM a partir das variáveis de ambiente."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

DEFAULT_LLM_MODEL = "gemini-flash-latest"
DEFAULT_LLM_TEMPERATURE = 0.0


def get_llm(
    model: str | None = None,
    temperature: float | None = None,
) -> ChatGoogleGenerativeAI:
    """Inicializa e retorna a instância configurada do ChatGoogleGenerativeAI."""
    load_dotenv(PROJECT_ROOT / ".env")

    llm_model = model or os.getenv("GEMINI_MODEL", DEFAULT_LLM_MODEL)
    llm_temperature = (
        temperature
        if temperature is not None
        else float(os.getenv("GEMINI_TEMPERATURE", str(DEFAULT_LLM_TEMPERATURE)))
    )

    return ChatGoogleGenerativeAI(
        model=llm_model,
        temperature=llm_temperature,
    )


llm = get_llm()
