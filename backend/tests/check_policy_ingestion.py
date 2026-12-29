
import asyncio

from app.integrations.cms_client import CMSClient
from app.models.policy_content import PolicyContent

from app.services.policy_section_builder import build_policy_sections
from app.services.policy_chunker import PolicyChunker
from app.services.embedding_service import EmbeddingService
from app.services.vector_store import ChromaVectorStore
from app.services.policy_ingestion import PolicyIngestionService


async def main():
    cms_client = CMSClient()

    try:
        print("1. Retrieving NCD 108 from CMS...")

        records = await cms_client.get_ncd_details(
            document_id=108,
            document_version=1,
        )

        if not records:
            raise RuntimeError("CMS returned no NCD records.")

        print(f"Retrieved {len(records)} CMS record(s).")

        # Convert the CMS response into our normalized model.
        policy = PolicyContent.from_cms_record(records[0])

        print(f"\nPolicy: {policy.title}")
        print(f"Display ID: {policy.display_id}")

        # Extract meaningful policy sections.
        sections = build_policy_sections(policy)

        print(f"\n2. Extracted {len(sections)} sections.")

        for section in sections:
            print(f"- {section.heading}: {len(section.content)} characters")

        # Initialize the actual embedding model.
        print("\n3. Loading the embedding model...")

        embedding_service = EmbeddingService()

        # Initialize the persistent vector database.
        vector_store = ChromaVectorStore(
            persist_directory="data/chroma_db"
        )

        # Build the ingestion pipeline.
        ingestion_service = PolicyIngestionService(
            chunker=PolicyChunker(
                chunk_size=1000,
                chunk_overlap=150,
            ),
            embedding_service=embedding_service,
            vector_store=vector_store,
        )

        # Generate embeddings and store the chunks.
        print("\n4. Ingesting policy into ChromaDB...")

        chunks = ingestion_service.ingest_sections(sections)

        print(f"Ingested {len(chunks)} chunks.")

        # Verify persistent collection contents.
        print(f"\n5. ChromaDB now contains {vector_store.count()} chunks.")

        for chunk in chunks:
            print(f"\nChunk ID: {chunk.chunk_id}")
            print(f"Section: {chunk.section_heading}")
            print(f"Content: {chunk.content[:200]}...")

        print("\nPolicy ingestion completed successfully.")

    finally:
        await cms_client.close()


if __name__ == "__main__":
    asyncio.run(main())
