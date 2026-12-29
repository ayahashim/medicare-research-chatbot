
import json
from pathlib import Path

from app.services.embedding_service import EmbeddingService
from app.services.vector_store import ChromaVectorStore
from app.services.policy_retrieval import PolicyRetrievalService
from app.services.reranker_service import RerankerService

TOP_K = 3

file_path = "data/tests/denial_chatbot_test_questions.json"

with open(file_path, "r", encoding="utf-8") as file:
    data = json.load(file)

EVALUATION_CASES = data["questions"][:30]
# print(EVALUATION_CASES)

import math


def calculate_dcg(grades):
    """Calculate Discounted Cumulative Gain."""
    return sum(
        (2 ** grade - 1) / math.log2(rank + 1)
        for rank, grade in enumerate(grades, start=1)
    )


def evaluate_case(retrieval, case):
    results = retrieval.retrieve(
        question=case["question"],
        n_results=TOP_K,
        candidate_k=20,
        rerank=True,
    )

    # Map expected chunk IDs to their relevance grades.
    expected_grades = {
        item["chunk_id"]: item["grade"]
        for item in case["relevance_labels"]
    }

    expected_chunk_ids = [item["chunk_id"] for item in case["relevance_labels"]]

    retrieved_ids = [
        result["chunk_id"]
        for result in results
    ]

    # Assign grade 0 to chunks that are not in the annotations.
    retrieved_grades = [
        expected_grades.get(chunk_id, 0)
        for chunk_id in retrieved_ids
    ]

    # Relevant means grade 1 or grade 2.
    total_relevant = sum(
        1 for grade in expected_grades.values()
        if grade >= 1
    )

    relevant_found = sum(
        1 for grade in retrieved_grades
        if grade >= 1
    )

    # Recall@3
    recall = (
        relevant_found / total_relevant
        if total_relevant else 0
    )

    # Precision@3
    precision = (
        relevant_found / TOP_K
        if TOP_K else 0
    )

    # Find the rank of the first relevant chunk.
    first_relevant_rank = next(
        (
            rank
            for rank, grade in enumerate(retrieved_grades, start=1)
            if grade >= 1
        ),
        None,
    )

    # Reciprocal Rank
    reciprocal_rank = (
        1 / first_relevant_rank
        if first_relevant_rank is not None else 0
    )

    # NDCG@3
    ideal_grades = sorted(
        expected_grades.values(),
        reverse=True
    )[:TOP_K]

    dcg = calculate_dcg(retrieved_grades)
    ideal_dcg = calculate_dcg(ideal_grades)

    ndcg = (
        dcg / ideal_dcg
        if ideal_dcg else 0
    )

    # Required direct chunks (grade 2).
    direct_chunks_found = sum(
        1 for grade in retrieved_grades
        if grade == 2
    )

    required_chunks = case["required_chunks"]

    required_chunk_success = int(
        direct_chunks_found >= required_chunks
    )

    return {
        "id": case["id"],
        "question": case["question"],
        "expected_chunk_ids": expected_chunk_ids,
        "expected_answer": case["expected_answer"],
        "retrieved_chunk_ids": retrieved_ids,
        "retrieved_grades": retrieved_grades,
        "recall_at_3": recall,
        "precision_at_3": precision,
        "first_relevant_rank": first_relevant_rank,
        "reciprocal_rank": reciprocal_rank,
        "ndcg_at_3": ndcg,
        "required_chunk_success": required_chunk_success,
        "retrieved_results": results,
    }



def main():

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



    evaluation_results = []

    for case in EVALUATION_CASES:
        result = evaluate_case(retrieval, case)
        evaluation_results.append(result)

        print("\n" + "=" * 60)
        print("Question:", result["question"])
        print("Expected chunks:", result["expected_chunk_ids"])
        print("Retrieved chunks:", result["retrieved_chunk_ids"])
        print("Retrieved grades:", result["retrieved_grades"])
        print("Recall@3:", round(result["recall_at_3"], 3))
        print("Precision@3:", round(result["precision_at_3"], 3))
        print("MRR:", round(result["reciprocal_rank"], 3))
        print("NDCG@3:", round(result["ndcg_at_3"], 3))
        print(
            "Required chunk success:",
            result["required_chunk_success"]
        )

        print("First relevant rank:", result["first_relevant_rank"])

    count = len(evaluation_results)

    if count == 0:
        print("No evaluation cases found.")
        return

    metrics = {
    "total_questions": count,

    "recall_at_3": sum(
        r["recall_at_3"] for r in evaluation_results
    ) / count,

    "precision_at_3": sum(
        r["precision_at_3"] for r in evaluation_results
    ) / count,

    "Mean Reciprocal Rank (mrr)": sum(
        r["reciprocal_rank"] for r in evaluation_results
    ) / count,

    "ndcg_at_3": sum(
        r["ndcg_at_3"] for r in evaluation_results
    ) / count,

    "required_chunk_success": sum(
        r["required_chunk_success"]
        for r in evaluation_results
    ) / count,
    }

    
    output = {
        "metrics": metrics,
        "results": evaluation_results,
    }

    output_path = Path("data/evaluation/retrieval_results.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    output_path.write_text(
        json.dumps(output, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print("\n" + "=" * 60)
    print("FINAL RETRIEVAL METRICS")
    print("=" * 60)

    for metric, value in metrics.items():
        print(
            f"{metric}: {value:.3f}"
            if isinstance(value, float)
            else f"{metric}: {value}"
        )

    print(f"\nResults saved to: {output_path}")

    failed_cases = [
    result
    for result in evaluation_results
    if result["required_chunk_success"] == 0
    ]

    print("\n" + "=" * 60)
    print("QUESTIONS THAT FAILED REQUIRED CHUNK SUCCESS")
    print("=" * 60)

    for result in failed_cases:
        print("\nQuestion:", result["question"])
        print("Retrieved IDs:", result["retrieved_chunk_ids"])
        print("Expected IDs:", result["expected_chunk_ids"])
        print("Retrieved grades:", result["retrieved_grades"])


if __name__ == "__main__":
    main()

    