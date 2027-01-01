import json
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document

from app.core.config import settings
from app.services.rag.embeddings import LocalEmbeddings


def get_vector_store() -> Chroma:

    connection = (
        {
            "host": settings.chroma_host,
            "port": settings.chroma_port
        }
        if settings.chroma_host
        else {
            "persist_directory": settings.chroma_path
        }
    )

    return Chroma(
        collection_name=settings.chroma_collection,
        embedding_function=LocalEmbeddings(),
        collection_configuration={
            "hnsw": {"space": "cosine"}
        },
        **connection
    )


def save_parents(parents: list[Document]) -> None:

    path = Path(settings.parent_store_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    data = {
        doc.metadata["parent_id"]: {
            "page_content": doc.page_content,
            "metadata": doc.metadata
        }
        for doc in parents
    }

    path.write_text(
        json.dumps(data, ensure_ascii=False),
        encoding="utf-8"
    )


def store_index(
    parents: list[Document],
    children: list[Document]
) -> None:

    store = get_vector_store()
    store.reset_collection()

    store.add_documents(
        children,
        ids=[doc.metadata["child_id"] for doc in children]
    )

    save_parents(parents)