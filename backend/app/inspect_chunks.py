
from app.services.vector_store import ChromaVectorStore


def main():
    vector_store = ChromaVectorStore()

    print("Total chunks:", vector_store.count())

    results = vector_store.collection.get(
        where={"document_id": "L34045"},
        include=["documents", "metadatas"],
    )

    print(vector_store.collection.get(include=["documents", "metadatas"]))

    for chunk_id, content, metadata in zip(
        results["ids"],
        results["documents"],
        results["metadatas"],
    ):
        print("\n" + "=" * 80)
        print("Chunk ID:", chunk_id)
        print("Section:", metadata.get("section_heading"))
        print("Chunk index:", metadata.get("chunk_index"))
        print("Document:", metadata.get("display_id"))
        print("Content preview:", content[:500])


if __name__ == "__main__":
    main()
