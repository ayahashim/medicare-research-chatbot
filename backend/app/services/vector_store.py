
from pathlib import Path
from typing import Any

import chromadb

from app.models.policy_chunk import PolicyChunk


class ChromaVectorStore:
    """
    Stores and retrieves policy chunks using ChromaDB.

    Embeddings are generated externally by EmbeddingService.
    """

    COLLECTION_NAME = "cms_policy_chunks"

    def __init__(
        self,
        persist_directory: str = "data/chroma_db",
    ):
        directory = Path(persist_directory)
        directory.mkdir(parents=True, exist_ok=True)

        # Initialize ChromaDB

        self.client = chromadb.PersistentClient(
            path=str(directory)
        )

        # 

        self.collection = self.client.get_or_create_collection(
            name=self.COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )

    @staticmethod
    def _build_metadata(chunk: PolicyChunk) -> dict[str, Any]:
        """
        Convert chunk metadata into ChromaDB-compatible values.
        None values are omitted because Chroma metadata
        does not accept null values.
        """

        metadata = {
            "document_id": chunk.document_id,
            "document_version": chunk.document_version,
            "display_id": chunk.display_id,
            "document_title": chunk.document_title,
            "document_type": chunk.document_type,
            "jurisdiction": chunk.jurisdiction,
            "section_key": chunk.section_key,
            "section_heading": chunk.section_heading,
            "chunk_index": chunk.chunk_index,
        }

        optional_fields = {
            "state_id": chunk.state_id,
            "contractor": chunk.contractor,
            "source_url": chunk.source_url,
            "effective_date": chunk.effective_date,
            "effective_end_date": chunk.effective_end_date,
        }

        for key, value in optional_fields.items():
            if value is not None:
                metadata[key] = value

        return metadata

    def upsert_chunks(
        self,
        chunks: list[PolicyChunk],
        embeddings: list[list[float]],
    ) -> None:
        """
        Insert new chunks or update existing chunks.

        Each chunk must have a corresponding embedding.
        """

        if len(chunks) != len(embeddings):
            raise ValueError(
                "The number of chunks must match the number of embeddings."
            )

        if not chunks:
            return

        self.collection.upsert(
            ids=[chunk.chunk_id for chunk in chunks],
            embeddings=embeddings,
            documents=[chunk.content for chunk in chunks],
            metadatas=[
                self._build_metadata(chunk) for chunk in chunks
            ],
        )

    def search(
        self,
        query_embedding: list[float],
        n_results: int = 5,
        where: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """
        Retrieve the most semantically similar policy chunks.
        """

        if not query_embedding:
            raise ValueError("Query embedding cannot be empty.")

        if n_results <= 0:
            raise ValueError("n_results must be greater than zero.")

        if self.collection.count() == 0:
            return []

        query_args = {
            "query_embeddings": [query_embedding],
            "n_results": min(n_results, self.collection.count()),
            "include": [
                "documents",
                "metadatas",
                "distances",
            ],
        }

        if where is not None:
            query_args["where"] = where

        results = self.collection.query(**query_args)

        matches = []

        ids = results["ids"][0]
        documents = results["documents"][0]
        metadatas = results["metadatas"][0]
        distances = results["distances"][0]

        for chunk_id, document, metadata, distance in zip(
            ids, documents, metadatas, distances
        ):
            matches.append(
                {
                    "chunk_id": chunk_id,
                    "content": document,
                    "metadata": metadata,
                    "distance": distance,
                }
            )

        return matches

    def count(self) -> int:
        """Return the number of stored chunks."""

        return self.collection.count()

    def delete_chunks(self, chunk_ids: list[str]) -> None:
        """Delete chunks by their unique IDs."""

        if chunk_ids:
            self.collection.delete(ids=chunk_ids)
