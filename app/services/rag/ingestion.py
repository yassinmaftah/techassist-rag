from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from app.core.config import settings
import re
from app.services.rag.embeddings import generate_embeddings
import numpy as np
from app.services.rag.vector_store import store_index

def load_pdf(file_path: str) -> list[Document]: 
    loader = PyPDFLoader(file_path, mode="page"); 
    return loader.load()

# print(load_pdf(settings.pdf_path))
def clean_text(text: str) -> str: 
    text = re.sub(r'[ \t]+', ' ', text); 
    text = re.sub(r'\n{3,}', '\n\n', text); 
    return text.replace('\x00', '').strip()

def clean_documents(documents: list[Document]) -> list[Document]:
    return [
        Document(page_content=text, metadata=doc.metadata.copy())
        for doc in documents 
        if (text := clean_text(doc.page_content))
        ]

# pages = clean_documents(load_pdf(settings.pdf_path))
# print(repr(pages[20].page_content[:1000]))

def split_sentences(documents: list[Document]) -> list[Document]: 
    return [
        Document(page_content=s.strip(), metadata=doc.metadata.copy()) 
        for doc in documents 
        for s in re.split(r'(?<=[.!?])\s+', doc.page_content) 
        if s.strip()
        ]

# sentences = split_sentences(pages)

# print(len(sentences))
# print(sentences[100].page_content)
# print(sentences[100].metadata) 

# texts = [doc.page_content for doc in sentences[:3]]
# vectors = generate_embeddings(texts)

# print(len(vectors))
# print(len(vectors[0]))


def cosine_similarity(a: list[float], b: list[float]) -> float: 
    norm = np.linalg.norm(a) * np.linalg.norm(b); 
    return float(np.dot(a, b) / norm) if norm else 0.0

# print(cosine_similarity([1, 0], [1, 0]))
# print(cosine_similarity([1, 0], [0, 1]))
# print(cosine_similarity([1, 0], [-1, 0]))

def text_size(documents: list[Document]) -> int:
    return len("\n".join(doc.page_content for doc in documents))


def build_semantic_groups(
    sentences: list[Document],
    vectors: list[list[float]]
) -> list[list[Document]]:

    groups = []
    current = []

    for i, sentence in enumerate(sentences):

        if current:
            similarity = cosine_similarity(vectors[i - 1], vectors[i])

            topic_changed = (
                similarity < settings.semantic_threshold
                and text_size(current) >= settings.parent_min_size
            )

            size_exceeded = (
                text_size(current + [sentence])
                > settings.parent_max_size
            )

            if topic_changed or size_exceeded:
                groups.append(current)
                current = []

        current.append(sentence)

    if current:
        groups.append(current)

    return groups

def split_children(
    sentences: list[Document]
) -> list[list[Document]]:

    children = []
    current = []

    for sentence in sentences:

        if current and text_size(current + [sentence]) > settings.chunk_size:
            children.append(current)

            overlap = current.copy()

            while overlap and (
                text_size(overlap) > settings.chunk_overlap
                or text_size(overlap + [sentence]) > settings.chunk_size
            ):
                overlap.pop(0)

            current = overlap

        current.append(sentence)

    if current:
        children.append(current)

    return children



def build_hierarchy(groups: list[list[Document]]):
    parents = []
    children = []

    for i, group in enumerate(groups):

        parent_id = f"parent_{i}"

        parent = Document(
            page_content="\n".join(doc.page_content for doc in group),
            metadata={
                "source": group[0].metadata["source"],
                "parent_id": parent_id,
                "page_start": group[0].metadata["page"] + 1,
                "page_end": group[-1].metadata["page"] + 1,
                "page_label_start": group[0].metadata["page_label"],
                "page_label_end": group[-1].metadata["page_label"]
            }
        )

        parents.append(parent)

        for j, child_group in enumerate(split_children(group)):

            child = Document(
                page_content="\n".join(
                    doc.page_content for doc in child_group
                ),
                metadata={
                    "child_id": f"{parent_id}_child_{j}",
                    "parent_id": parent_id,
                    "source": parent.metadata["source"],
                    "page_start": child_group[0].metadata["page"] + 1,
                    "page_end": child_group[-1].metadata["page"] + 1,
                    "page_label_start": child_group[0].metadata["page_label"],
                    "page_label_end": child_group[-1].metadata["page_label"]
                }
            )

            children.append(child)

    return parents, children



if __name__ == "__main__":
    pages = clean_documents(load_pdf(settings.pdf_path))

    sentences = split_sentences(pages)

    vectors = generate_embeddings(
        [doc.page_content for doc in sentences]
    )

    groups = build_semantic_groups(sentences, vectors)

    parents, children = build_hierarchy(groups)
    store_index(parents, children)
    print("Indexing completed successfully.")
    print("Sentences:", len(sentences))
    print("Parents:", len(parents))
    print("Children:", len(children))
    print(children[0].metadata)
