"""Tools do agente para consulta de modelos na pasta data/templates."""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path

from langchain_core.tools import tool

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIRECTORY = PROJECT_ROOT / "data" / "templates"

_STOPWORDS = {
    "a",
    "arquivo",
    "arquivos",
    "as",
    "beets",
    "buscar",
    "com",
    "da",
    "das",
    "de",
    "do",
    "dos",
    "e",
    "em",
    "envie",
    "jr",
    "md",
    "me",
    "modelo",
    "modelos",
    "mostre",
    "na",
    "no",
    "o",
    "os",
    "para",
    "por",
    "preciso",
    "procurar",
    "quero",
    "template",
    "templates",
    "um",
    "uma",
}


def _normalize(text: str) -> str:
    """Remove acentos, converte para minúsculas e normaliza separadores."""
    decomposed = unicodedata.normalize("NFKD", text.lower())
    without_accents = "".join(
        ch for ch in decomposed if not unicodedata.combining(ch)
    )
    return re.sub(r"[^a-z0-9]+", " ", without_accents).strip()


def _extract_keywords(query: str) -> list[str]:
    """Extrai palavras-chave relevantes do termo de busca."""
    tokens = _normalize(query).split()
    return [tok for tok in tokens if tok not in _STOPWORDS]


def _first_heading(content: str) -> str:
    """Retorna o primeiro título Markdown do arquivo, se existir."""
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            return stripped.lstrip("#").strip()
    return ""


@tool
def buscar_template(termo_busca: str) -> str:
    """Busca um template institucional na pasta data/templates pelo nome ou termo de busca e retorna seu caminho e conteúdo."""
    if not termo_busca or not termo_busca.strip():
        return "Nenhum template encontrado: informe um nome ou termo de busca válido."

    if not TEMPLATES_DIRECTORY.exists():
        return "Nenhum template encontrado: diretório data/templates inexistente."

    template_files = sorted(
        path for path in TEMPLATES_DIRECTORY.iterdir() if path.is_file()
    )
    if not template_files:
        return "Nenhum template encontrado: a pasta data/templates está vazia."

    normalized_query = _normalize(termo_busca)
    keywords = _extract_keywords(termo_busca)

    best_file: Path | None = None
    best_score = 0
    best_content = ""

    for file_path in template_files:
        content = file_path.read_text(encoding="utf-8").strip()
        if _normalize(file_path.name) == normalized_query or (
            _normalize(file_path.stem) == normalized_query
        ):
            best_file = file_path
            best_content = content
            best_score = 1000
            break

        if not keywords:
            continue

        heading = _first_heading(content)
        searchable_tokens = set(_normalize(f"{file_path.stem} {heading}").split())

        score = 0
        for kw in keywords:
            if kw in searchable_tokens:
                score += 3
            elif len(kw) >= 3 and any(
                (kw in tok or tok in kw)
                for tok in searchable_tokens
                if len(tok) >= 3 and tok not in _STOPWORDS
            ):
                score += 1

        if score > best_score:
            best_score = score
            best_file = file_path
            best_content = content

    if best_file is None or best_score == 0:
        return (
            f"Nenhum template correspondente a '{termo_busca}' foi encontrado "
            "em data/templates."
        )

    relative_path = f"data/templates/{best_file.name}"
    return (
        f"Template encontrado: {best_file.name}\n"
        f"Caminho: {relative_path}\n\n"
        f"{best_content}"
    )


TOOLS = [buscar_template]
