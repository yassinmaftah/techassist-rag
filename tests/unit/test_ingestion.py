import pytest
from reportlab.pdfgen import canvas
from langchain_core.documents import Document

from app.services.rag.ingestion import (
    load_pdf,
    clean_text,
    clean_documents,
    split_sentences,
    cosine_similarity,
    build_semantic_groups,
    build_hierarchy
)
from app.core.config import settings


def test_load_pdf(tmp_path):

    path = tmp_path / "test.pdf"

    pdf = canvas.Canvas(str(path))
    pdf.drawString(50, 700, "Network troubleshooting.")
    pdf.save()

    pages = load_pdf(str(path))

    assert len(pages) == 1
    assert "Network troubleshooting." in pages[0].page_content
    assert pages[0].metadata["page"] == 0


def test_clean_text():
    assert clean_text("  Hello   world\x00  ") == "Hello world"


def test_clean_documents():

    documents = [
        Document(
            page_content="  Network   issue ",
            metadata={"page": 2}
        ),
        Document(page_content=" ")
    ]

    result = clean_documents(documents)

    assert len(result) == 1
    assert result[0].page_content == "Network issue"
    assert result[0].metadata["page"] == 2


def test_split_sentences():

    documents = [
        Document(
            page_content="First sentence. Second sentence.",
            metadata={"page": 1}
        )
    ]

    result = split_sentences(documents)

    assert len(result) == 2
    assert result[1].metadata["page"] == 1


def test_cosine_similarity():

    assert cosine_similarity([1, 0], [1, 0]) == pytest.approx(1)
    assert cosine_similarity([1, 0], [0, 1]) == pytest.approx(0)
    assert cosine_similarity([0, 0], [1, 0]) == 0


def test_semantic_hierarchy(monkeypatch):

    monkeypatch.setattr(settings, "parent_min_size", 5)
    monkeypatch.setattr(settings, "semantic_threshold", 0.4)

    sentences = [
        Document(
            page_content=value,
            metadata={
                "source": "manual.pdf",
                "page": i,
                "page_label": str(i + 1)
            }
        )
        for i, value in enumerate([
            "Network connection.",
            "Network configuration.",
            "Printer installation."
        ])
    ]

    vectors = [[1, 0], [1, 0], [0, 1]]

    groups = build_semantic_groups(sentences, vectors)
    parents, children = build_hierarchy(groups)

    assert len(parents) == 2
    assert len(children) == 2
    assert children[0].metadata["parent_id"] == "parent_0"
    assert parents[0].metadata["page_end"] == 2