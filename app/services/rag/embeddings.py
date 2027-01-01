from fastembed import TextEmbedding
from langchain_core.embeddings import Embeddings
from app.core.config import settings
from functools import lru_cache


@lru_cache(maxsize=1)
def get_model():
    return TextEmbedding(
        model_name=settings.embedding_model
    )


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    return [
        vector.tolist()
        for vector in get_model().embed(texts)
    ]

class LocalEmbeddings(Embeddings):

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return generate_embeddings(texts)

    def embed_query(self, text: str) -> list[float]:
        return generate_embeddings([text])[0]