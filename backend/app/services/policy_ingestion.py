
from app.models.policy_section import PolicySection
from app.models.policy_chunk import PolicyChunk

from app.services.policy_chunker import PolicyChunker
from app.services.embedding_service import EmbeddingService
from app.services.vector_store import ChromaVectorStore


class PolicyIngestionService:
    """
    Coordinates policy chunking, embedding generation,
    and vector storage.
    """

    def __init__(
        self,
        chunker: PolicyChunker,
        embedding_service: EmbeddingService,
        vector_store: ChromaVectorStore,
    ):
        self.chunker = chunker
        self.embedding_service = embedding_service
        self.vector_store = vector_store

    def ingest_sections(
        self,
        sections: list[PolicySection],
    ) -> list[PolicyChunk]:
        """
        Convert policy sections into chunks, generate embeddings,
        and store everything in the vector database.
        """

        if not sections:
            return []

        # Step 1: Split sections into chunks.
        chunks = self.chunker.chunk_sections(sections)

        if not chunks:
            return []

        # Step 2: Extract the text to embed.
        texts = [chunk.content for chunk in chunks]

        # Step 3: Generate embeddings.
        embeddings = self.embedding_service.embed_documents(texts)

        # Step 4: Store chunks and their embeddings.
        self.vector_store.upsert_chunks(chunks, embeddings)

        return chunks
