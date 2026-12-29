
import asyncio

import json
from pathlib import Path

from app.integrations.cms_client import CMSClient
from app.services.batch_ingestion_policy import (
    BatchPolicyIngestionService,
)
from app.services.policy_chunker import PolicyChunker
from app.services.embedding_service import EmbeddingService
from app.services.vector_store import ChromaVectorStore
from app.services.policy_ingestion import PolicyIngestionService


# Ingestion configuration
BATCHES = [
    {
        "document_type": "NCD",
        "limit": 10,
        "state_id": None,
    },
    {
        "document_type": "LCD",
        "limit": 10,
        "state_id": 39,
    },
    {
        "document_type": "ARTICLE",
        "limit": 10,
        "state_id": 39,
    },
]




def export_chunks(vector_store, output_path="data/exports/ingested_policy_chunks.json"):
    """Export all stored ChromaDB chunks to a JSON file."""

    collection = vector_store.collection

    total = collection.count()
    batch_size = 500

    exported_chunks = []

    for offset in range(0, total, batch_size):
        result = collection.get(
            limit=batch_size,
            offset=offset,
            include=["documents", "metadatas"],
        )

        ids = result.get("ids", [])
        documents = result.get("documents", [])
        metadatas = result.get("metadatas", [])

        for chunk_id, content, metadata in zip(
            ids, documents, metadatas
        ):
            exported_chunks.append({
                "chunk_id": chunk_id,
                "content": content,
                "metadata": metadata or {},
            })

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    with output.open("w", encoding="utf-8") as file:
        json.dump(
            exported_chunks,
            file,
            indent=2,
            ensure_ascii=False,
        )

    print(f"\nExported {len(exported_chunks)} chunks.")
    print(f"Saved to: {output.resolve()}")


async def main():

    cms_client = CMSClient()

    try:
        chunker = PolicyChunker()
        embedding_service = EmbeddingService()

        # Use the same persistent collection for all three batches.
        vector_store = ChromaVectorStore(
            persist_directory="data/chroma_batch_test"
        )

        policy_ingestion = PolicyIngestionService(
            chunker=chunker,
            embedding_service=embedding_service,
            vector_store=vector_store,
        )

        batch_ingestion = BatchPolicyIngestionService(
            cms_client=cms_client,
            policy_ingestion=policy_ingestion,
        )

        print("Starting CMS batch ingestion...")

        for batch in BATCHES:
            document_type = batch["document_type"]

            print(f"\n{'=' * 50}")
            print(f"Ingesting {document_type}")
            print(f"{'=' * 50}")

            result = await batch_ingestion.ingest(
                document_type=document_type,
                limit=batch["limit"],
                state_id=batch["state_id"],
            )

            print(f"\n{document_type} ingestion result:")
            print(result)

        print("\n" + "=" * 50)
        print("FINAL INGESTION SUMMARY")
        print("=" * 50)

        print("Total stored chunks:", vector_store.count())
        export_chunks(vector_store)

    finally:
        await cms_client.close()


if __name__ == "__main__":
    # asyncio.run(main())

    vector_store = ChromaVectorStore(
                persist_directory="data/chroma_batch_test"
            )
    print("Total stored chunks:", vector_store.count())
    export_chunks(vector_store)

    
