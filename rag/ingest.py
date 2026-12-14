"""Script de ingestão dos documentos Markdown de data/docs no ChromaDB."""

from __future__ import annotations

import argparse
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from rag.vectorstore import (
    DEFAULT_COLLECTION_NAME,
    DEFAULT_PERSIST_DIRECTORY,
    PROJECT_ROOT,
    get_vectorstore,
)

DEFAULT_DOCS_DIRECTORY = PROJECT_ROOT / "data" / "docs"
DEFAULT_CHUNK_SIZE = 800
DEFAULT_CHUNK_OVERLAP = 150


def load_markdown_documents(docs_dir: str | Path = DEFAULT_DOCS_DIRECTORY) -> list[Document]:
    """Lê todos os arquivos .md do diretório informado, preservando o nome em metadata['source']."""
    docs_path = Path(docs_dir)
    if not docs_path.exists():
        raise FileNotFoundError(f"Diretório de documentos não encontrado: {docs_path}")

    markdown_files = sorted(docs_path.glob("*.md"))
    documents: list[Document] = []

    for md_file in markdown_files:
        content = md_file.read_text(encoding="utf-8").strip()
        if not content:
            continue
        documents.append(
            Document(
                page_content=content,
                metadata={"source": md_file.name},
            )
        )

    return documents


def split_documents(
    documents: list[Document],
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[Document]:
    """Divide documentos em chunks preservando metadados de origem (source)."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n## ", "\n### ", "\n\n", "\n", " ", ""],
        keep_separator=True,
        strip_whitespace=True,
    )

    chunks: list[Document] = []
    for doc in documents:
        source_name = doc.metadata["source"]
        doc_chunks = splitter.split_documents([doc])
        for idx, chunk in enumerate(doc_chunks):
            chunk.metadata["source"] = source_name
            chunk.metadata["chunk_index"] = idx
            chunks.append(chunk)

    return chunks


def ingest_documents(
    docs_dir: str | Path = DEFAULT_DOCS_DIRECTORY,
    persist_directory: str | Path = DEFAULT_PERSIST_DIRECTORY,
    collection_name: str = DEFAULT_COLLECTION_NAME,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
    vectorstore: Chroma | None = None,
) -> int:
    """Carrega, divide em chunks e indexa os arquivos .md no ChromaDB local."""
    documents = load_markdown_documents(docs_dir)
    if not documents:
        print(f"Nenhum arquivo .md encontrado em {docs_dir}.")
        return 0

    chunks = split_documents(
        documents,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )

    store = vectorstore or get_vectorstore(
        persist_directory=persist_directory,
        collection_name=collection_name,
    )

    ingested_sources = sorted({doc.metadata["source"] for doc in documents})
    existing = store.get(where={"source": {"$in": ingested_sources}})
    existing_ids = existing.get("ids", [])
    if existing_ids:
        store.delete(ids=existing_ids)

    chunk_ids = [
        f"{chunk.metadata['source']}::chunk_{chunk.metadata['chunk_index']}"
        for chunk in chunks
    ]
    store.add_documents(documents=chunks, ids=chunk_ids)

    print(
        f"Ingestão concluída: {len(documents)} arquivos .md processados, "
        f"{len(chunks)} chunks indexados em '{persist_directory}'."
    )
    return len(chunks)


def main() -> None:
    """Ponto de entrada via CLI (python -m rag.ingest)."""
    parser = argparse.ArgumentParser(
        description="Ingere os documentos Markdown da Beets Jr no ChromaDB local."
    )
    parser.add_argument(
        "--docs-dir",
        type=Path,
        default=DEFAULT_DOCS_DIRECTORY,
        help="Diretório contendo os arquivos .md (padrão: data/docs).",
    )
    parser.add_argument(
        "--persist-dir",
        type=Path,
        default=DEFAULT_PERSIST_DIRECTORY,
        help="Diretório de persistência do ChromaDB (padrão: data/chroma_db).",
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=DEFAULT_CHUNK_SIZE,
        help=f"Tamanho máximo de cada chunk em caracteres (padrão: {DEFAULT_CHUNK_SIZE}).",
    )
    parser.add_argument(
        "--chunk-overlap",
        type=int,
        default=DEFAULT_CHUNK_OVERLAP,
        help=f"Sobreposição entre chunks em caracteres (padrão: {DEFAULT_CHUNK_OVERLAP}).",
    )
    args = parser.parse_args()

    ingest_documents(
        docs_dir=args.docs_dir,
        persist_directory=args.persist_dir,
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap,
    )


if __name__ == "__main__":
    main()
