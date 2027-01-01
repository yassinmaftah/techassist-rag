from pathlib import Path

from langchain_groq import ChatGroq
from langchain_core.output_parsers import StrOutputParser

from app.core.config import settings
from app.services.rag.retriever import retrieve_parents
from app.services.rag.prompts import RAG_PROMPT


def answer_question(question: str) -> dict:

    parents = retrieve_parents(question)

    if not parents:
        return {
            "answer": "No relevant information found.",
            "sources": []
        }

    context_parts = []
    sources = []

    for i, parent in enumerate(parents, start=1):

        metadata = parent.metadata

        source = {
            "id": f"S{i}",
            "document": Path(metadata["source"]).name,
            "page_start": metadata["page_label_start"],
            "page_end": metadata["page_label_end"]
        }

        sources.append(source)

        context_parts.append(
            f"[S{i}] {source['document']}, "
            f"pages {source['page_start']}-{source['page_end']}"
            f"\n{parent.page_content}"
        )

    context = "\n\n".join(context_parts)

    llm = ChatGroq(
        model=settings.groq_model,
        api_key=settings.groq_api_key,
        temperature=0.1,
        max_tokens=1200
    )

    chain = RAG_PROMPT | llm | StrOutputParser()

    answer = chain.invoke({
        "context": context,
        "question": question
    })

    return {
        "answer": answer,
        "sources": sources
    }


if __name__ == "__main__":
    question = input("Your question: ")
    print(answer_question(question))