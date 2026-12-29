
from typing import Any

from sentence_transformers import CrossEncoder


class RerankerService:
    """
    Reranks retrieved CMS policy chunks using a cross-encoder model.
    """

    def __init__(
        self,
        model_name: str = "BAAI/bge-reranker-v2-m3",
        device: str = "cuda",
    ):
        self.model = CrossEncoder(
            model_name,
            device=device,
        )

    def rerank(
        self,
        question: str,
        matches: list[dict[str, Any]],
        top_k: int = 3,
    ) -> list[dict[str, Any]]:
        """
        Score question-chunk pairs and return the highest-scoring chunks.
        """

        if not question.strip():
            raise ValueError("Question cannot be empty.")

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero.")

        if not matches:
            return []

        # Create question-chunk pairs.
        pairs = [
            (question, match["content"])
            for match in matches
        ]

        # Calculate relevance scores.
        scores = self.model.predict(
            pairs,
            batch_size=4,
            show_progress_bar=False,
        )

        # Attach scores to the original results.
        reranked_matches = []

        for match, score in zip(matches, scores):
            reranked_match = match.copy()
            reranked_match["rerank_score"] = float(score)
            reranked_matches.append(reranked_match)

        # Sort by reranker score (highest first).
        reranked_matches.sort(
            key=lambda item: item["rerank_score"],
            reverse=True,
        )

        return reranked_matches[:top_k]
