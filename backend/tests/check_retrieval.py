from app.services.vector_store import ChromaVectorStore


# Question: What must be documented for a non-complex Group 2 seat elevator power wheelchair (K0830/K0831)?
# Expected chunks: ['33789:49:indication:12', '33789:49:indication:11']
# Retrieved chunks: ['33789:49:indication:13', '52504:66:description:35', '33789:49:indication:10']
# Recall@3: 0.0
# Precision@3: 0.0
# First relevant rank: None

# ============================================================
# Question: Does the seat elevation NCD cover non-complex power wheelchairs automatically?
# Expected chunks: ['33792:50:summary_of_evidence:9', '33792:50:summary_of_evidence:8']
# Retrieved chunks: ['33792:50:indication:7', '33789:49:indication:13', '33792:50:indication:8']
# Recall@3: 0.0
# Precision@3: 0.0
# First relevant rank: None

# ============================================================
# Question: What must be documented for urine-based biomarker testing in microhematuria to be covered?
# Expected chunks: ['40378:38:indication:0', '40378:38:indication:1']
# Retrieved chunks: ['40378:38:associated_info:0', '40378:38:indication:4', '40378:38:analysis_of_evidence:18']
# Recall@3: 0.0
# Precision@3: 0.0
# First relevant rank: None

vector_store = ChromaVectorStore(
    persist_directory="data/chroma_batch_test"
)

chunk_ids = list(set([
    "33792:50:indication:7",

"60424:11:description:0",
"60424:11:description:1",

"40378:38:indication:0",
"40378:38:indication:2",
"40378:38:associated_info:0",
"228:1:indications_limitations:0",
"228:1:indications_limitations:1",
"228:1:indications_limitations:3"]
))

results = vector_store.collection.get(
    ids=chunk_ids,
    include=["documents", "metadatas"],
)

for chunk_id, content, metadata in zip(
    results["ids"],
    results["documents"],
    results["metadatas"],
):
    print("\n" + "=" * 80)
    print("CHUNK:", chunk_id)
    print("TITLE:", metadata["document_title"])
    print("TYPE:", metadata["document_type"])
    print("SECTION:", metadata["section_heading"])
    print("\nCONTENT:\n", content)

    results = vector_store.collection.get(
    where={"document_id": "60424"},
    include=["documents", "metadatas"],
)

print("Number of chunks:", len(results["ids"]))

for chunk_id, content, metadata in zip(
    results["ids"],
    results["documents"],
    results["metadatas"],
):
    print("\n", chunk_id)
    print("Section:", metadata["section_heading"])
    print(content)

    