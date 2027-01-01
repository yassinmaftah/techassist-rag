import numpy as np

from app.services.rag import embeddings


class FakeModel:

    def embed(self, texts):
        for text in texts:
            yield np.ones(384)


def test_generate_embeddings(monkeypatch):

    monkeypatch.setattr(
        embeddings,
        "get_model",
        lambda: FakeModel()
    )

    vectors = embeddings.generate_embeddings(
        ["Network issue", "Printer issue"]
    )

    assert len(vectors) == 2
    assert len(vectors[0]) == 384

    adapter = embeddings.LocalEmbeddings()

    assert len(adapter.embed_query("Question")) == 384
    assert len(adapter.embed_documents(["Document"])) == 1