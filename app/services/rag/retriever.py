import json
from pathlib import Path

from langchain_core.documents import Document

from app.core.config import settings
from app.services.rag.vector_store import get_vector_store


def retrieve_parents(question: str) -> list[Document]:

    store = get_vector_store()

    retriever = store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": settings.top_k}
    )

    children = retriever.invoke(question)

    parents_data = json.loads(
        Path(settings.parent_store_path).read_text(encoding="utf-8")
    )

    parent_ids = list(dict.fromkeys(
        child.metadata["parent_id"] for child in children
    ))

    return [
        Document(**parents_data[parent_id])
        for parent_id in parent_ids
    ]