
from app.services.embedding_service import EmbeddingService
from app.services.vector_store import ChromaVectorStore
from app.services.policy_retrieval import PolicyRetrievalService


def main():
    embedding_service = EmbeddingService()

    vector_store = ChromaVectorStore(
        persist_directory="data/chroma_db"
    )

    retrieval_service = PolicyRetrievalService(
        embedding_service=embedding_service,
        vector_store=vector_store,
    )

    questions = [
        "What conditions must a patient meet for Medicare coverage?",
        "What is 24-hour ambulatory esophageal pH monitoring?",
        "Which benefit category does this service belong to?",
    ]

    print(f"Stored chunks: {vector_store.count()}")

    for question in questions:
        print("\n" + "=" * 70)
        print(f"QUESTION: {question}")
        print("=" * 70)

        results = retrieval_service.retrieve(
            question=question,
            n_results=3,
            where={"document_id": "108"},
        )

        if not results:
            print("No matching policy passages found.")
            continue

        for rank, result in enumerate(results, start=1):
            metadata = result["metadata"]

            print(f"\nResult {rank}")
            print(f"Document: {metadata['display_id']}")
            print(f"Title: {metadata['document_title']}")
            print(f"Section: {metadata['section_heading']}")
            print(f"Distance: {result['distance']:.4f}")
            print(f"Content: {result['content']}")


if __name__ == "__main__":
    main()
