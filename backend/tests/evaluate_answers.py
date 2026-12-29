
import json
from pathlib import Path

from app.services.embedding_service import EmbeddingService
from app.services.vector_store import ChromaVectorStore
from app.services.reranker_service import RerankerService
from app.services.policy_retrieval import PolicyRetrievalService
from app.services.prompt_builder import PolicyPromptBuilder
from app.services.answer_generation import AnswerGenerationService
from app.services.rag_pipeline import RAGPipeline


# Paths
INPUT_FILE = Path("data/tests/denial_chatbot_test_questions.json")
OUTPUT_FILE = Path("data/evaluation/answer_generation_results.json")


def initialize_pipeline() -> RAGPipeline:
    """Initialize the existing RAG services."""

    embedding_service = EmbeddingService()

    vector_store = ChromaVectorStore(
        persist_directory="data/chroma_batch_test"
    )

    reranker_service = RerankerService()

    retrieval = PolicyRetrievalService(
        embedding_service=embedding_service,
        vector_store=vector_store,
        reranker_service=reranker_service,
    )

    prompt_builder = PolicyPromptBuilder()
    answer_generation = AnswerGenerationService()

    return RAGPipeline(
        retrieval_service=retrieval,
        prompt_builder=prompt_builder,
        answer_generation_service=answer_generation,
    )


def load_questions() -> list[dict]:
    """Load the evaluation questions."""

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    return data["questions"]


def evaluate_answers():
    """Generate and save answers for all evaluation questions."""

    questions = load_questions()
    pipeline = initialize_pipeline()

    results = []

    for index, item in enumerate(questions, start=1):
        question = item["question"]

        print(f"\nProcessing question {index}/{len(questions)}")
        print(f"Question: {question}")

        try:
            result = pipeline.run(
                question=question,
                n_results=3,
            )

            evaluation_result = {
                "id": item["id"],
                "question": question,
                "expected_answer": item.get("expected_answer"),
                "generated_answer": result["answer"],
                "sources": result["sources"],
                "retrieval_count": result["retrieval_count"],
                "provider": result["provider"],
                "model": result["model"],
                "error": None,
            }

        except Exception as exc:
            print(f"Error: {exc}")

            evaluation_result = {
                "id": item["id"],
                "question": question,
                "expected_answer": item.get("expected_answer"),
                "generated_answer": None,
                "sources": [],
                "retrieval_count": 0,
                "provider": None,
                "model": None,
                "error": str(exc),
            }

        results.append(evaluation_result)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False,
        )

    successful = sum(
        result["error"] is None
        for result in results
    )

    print("\n" + "=" * 50)
    print("ANSWER GENERATION EVALUATION COMPLETED")
    print("=" * 50)
    print(f"Total questions: {len(questions)}")
    print(f"Successful answers: {successful}")
    print(f"Failed answers: {len(questions) - successful}")
    print(f"Results saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    evaluate_answers()
