from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda

from app.services.rag import pipeline


def test_answer_question(monkeypatch):

    parent = Document(
        page_content="Check the network configuration.",
        metadata={
            "source": "manual.pdf",
            "page_label_start": "10",
            "page_label_end": "11"
        }
    )

    monkeypatch.setattr(
        pipeline, "retrieve_parents",
        lambda question: [parent]
    )

    monkeypatch.setattr(
        pipeline, "ChatGroq",
        lambda **kwargs: RunnableLambda(
            lambda prompt: "Check network configuration. [S1]"
        )
    )

    result = pipeline.answer_question("Network issue?")

    assert result["answer"]
    assert result["sources"][0]["document"] == "manual.pdf"
    assert result["sources"][0]["page_start"] == "10"


def test_no_retrieved_documents(monkeypatch):

    monkeypatch.setattr(
        pipeline, "retrieve_parents",
        lambda question: []
    )

    result = pipeline.answer_question("Unknown question")

    assert result["sources"] == []