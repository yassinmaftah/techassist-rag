import numpy as np
from langchain_core.documents import Document

from app.core.config import settings
from app.services.rag import embeddings
from app.services.rag.vector_store import store_index
from app.services.rag.retriever import retrieve_parents


class FakeModel:

    def embed(self, texts):
        for text in texts:
            if "network" in text.lower():
                yield np.array([1.0, 0.0])
            else:
                yield np.array([0.0, 1.0])


def test_retrieve_parents(monkeypatch, tmp_path):

    monkeypatch.setattr(embeddings, "get_model", lambda: FakeModel())

    monkeypatch.setattr(
        settings, "chroma_path", str(tmp_path / "chroma")
    )

    monkeypatch.setattr(
        settings, "parent_store_path", str(tmp_path / "parents.json")
    )

    monkeypatch.setattr(settings, "chroma_collection", "test-rag")
    monkeypatch.setattr(settings, "top_k", 2)

    parents = [
        Document(
            page_content="Network troubleshooting guide.",
            metadata={"parent_id": "p1"}
        ),
        Document(
            page_content="Printer troubleshooting guide.",
            metadata={"parent_id": "p2"}
        )
    ]

    children = [
        Document(
            page_content="Network configuration",
            metadata={"child_id": "c1", "parent_id": "p1"}
        ),
        Document(
            page_content="Network errors",
            metadata={"child_id": "c2", "parent_id": "p1"}
        ),
        Document(
            page_content="Printer errors",
            metadata={"child_id": "c3", "parent_id": "p2"}
        )
    ]

    store_index(parents, children)

    results = retrieve_parents("Network problem")

    assert len(results) == 1
    assert results[0].metadata["parent_id"] == "p1"