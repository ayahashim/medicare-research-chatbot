
from app.services.answer_generation import AnswerGenerationService
from app.services.embedding_service import EmbeddingService
from app.services.policy_retrieval import PolicyRetrievalService
from app.services.vector_store import ChromaVectorStore
from app.graph.denial_graph import build_denial_graph
from app.services.reranker_service import RerankerService

# 1. Initialize the embedding service.
embedding_service = EmbeddingService()

# 2. Connect to the existing ChromaDB collection.
vector_store = ChromaVectorStore(persist_directory="data/chroma_batch_test")
reranker_service = RerankerService()
# 3. Initialize retrieval.
retrieval_service = PolicyRetrievalService(
    embedding_service=embedding_service,
    vector_store=vector_store,
    reranker_service = reranker_service
)



# 4. Initialize LLM generation.
answer_generation_service = AnswerGenerationService()



# 5. Build the agentic LangGraph workflow.
denial_graph = build_denial_graph(
    retrieval_service=retrieval_service,
    generation_service=answer_generation_service,
    n_results=5,
    candidate_k=20,
    rerank=True,
)



# 6. Run the agentic workflow.
result = denial_graph.invoke(
    {
        "question": (
            "Under what conditions does Medicare cover 24-hour ambulatory esophageal pH monitoring?"
        ),
        # "document_type": "LCD",
        # "jurisdiction": "LOCAL",
        # "state_id": 39,
    }
)




# 7. Display the final answer.
print("\nFINAL ANSWER:")
print(result["final_answer"])

# 8. Display verification results.
print("\nVERIFICATION:")
verification = result["verification_result"]

print("Supported:", verification["is_supported"])
print("Summary:", verification["verification_summary"])

print("\nUnsupported claims:")
for claim in verification["unsupported_claims"]:
    print("-", claim)

print("\nMissing citations:")
for citation in verification["missing_citations"]:
    print("-", citation)

print("\nIssues:")
for issue in verification["issues"]:
    print("-", issue)

# 9. Display retrieved evidence.
print("\nRETRIEVED CMS SOURCES:")
for i, chunk in enumerate(result.get("retrieved_chunks", []), start=1):
    print(f"\nSource {i}:")
    print(chunk)

print("\nREVISION COUNT:", result.get("revision_count", 0))


print("\n Verification Results: \n")
print(result["verification_result"])


print("\n Evidence Analysis: \n")
print(result["evidence_analysis"])