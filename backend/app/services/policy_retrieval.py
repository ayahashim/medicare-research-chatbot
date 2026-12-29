
from typing import Any, Literal

from app.services.embedding_service import EmbeddingService
from app.services.vector_store import ChromaVectorStore
from app.services.reranker_service import RerankerService


class PolicyRetrievalService:
    """
    Retrieves CMS policy chunks using semantic similarity
    and optionally reranks them using a cross-encoder.
    """

    def __init__(
        self,
        embedding_service: EmbeddingService,
        vector_store: ChromaVectorStore,
        reranker_service: RerankerService | None = None,
    ):
        self.embedding_service = embedding_service
        self.vector_store = vector_store
        self.reranker_service = reranker_service

    @staticmethod
    def _build_where_filter(
        where: dict[str, Any] | None = None,
        document_type: Literal["NCD", "LCD", "ARTICLE"] | None = None,
        jurisdiction: Literal["NATIONAL", "LOCAL"] | None = None,
        state_id: int | None = None,
        contractor: str | None = None,
    ) -> dict[str, Any] | None:

        conditions = []

        if where is not None:
            conditions.append(where)

        if document_type is not None:
            conditions.append({"document_type": {"$eq": document_type}})

        if jurisdiction is not None:
            conditions.append({"jurisdiction": {"$eq": jurisdiction}})

        if state_id is not None:
            conditions.append({"state_id": {"$eq": state_id}})

        if contractor is not None:
            conditions.append({"contractor": {"$eq": contractor}})

        if not conditions:
            return None

        if len(conditions) == 1:
            return conditions[0]

        return {"$and": conditions}

    def retrieve(
        self,
        question: str,
        n_results: int = 3,
        candidate_k: int = 20,
        rerank: bool = True,
        where: dict[str, Any] | None = None,
        document_type: Literal["NCD", "LCD", "ARTICLE"] | None = None,
        jurisdiction: Literal["NATIONAL", "LOCAL"] | None = None,
        state_id: int | None = None,
        contractor: str | None = None,
    ) -> list[dict[str, Any]]:

        if not question.strip():
            raise ValueError("Question cannot be empty.")

        if n_results <= 0:
            raise ValueError("n_results must be greater than zero.")

        if candidate_k <= 0:
            raise ValueError("candidate_k must be greater than zero.")

        if state_id is not None and state_id <= 0:
            raise ValueError("state_id must be greater than zero.")

        # 1. Embed question.
        query_embedding = self.embedding_service.embed_query(question)

        # 2. Build metadata filters.
        metadata_filter = self._build_where_filter(
            where=where,
            document_type=document_type,
            jurisdiction=jurisdiction,
            state_id=state_id,
            contractor=contractor,
        )

        # 3. Retrieve candidate chunks.
        retrieval_k = candidate_k if rerank and self.reranker_service else n_results

        matches = self.vector_store.search(
            query_embedding=query_embedding,
            n_results=retrieval_k,
            where=metadata_filter,
        )

        # 4. Rerank candidates when enabled.
        if rerank and self.reranker_service:
            matches = self.reranker_service.rerank(
                question=question,
                matches=matches,
                top_k=n_results,
            )

        return matches
