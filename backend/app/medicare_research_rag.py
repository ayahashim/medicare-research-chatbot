
from app.services.answer_generation import AnswerGenerationService
from app.services.embedding_service import EmbeddingService
from app.services.policy_retrieval import PolicyRetrievalService
from app.services.prompt_builder import PolicyPromptBuilder
from app.services.rag_pipeline import RAGPipeline
from app.services.vector_store import ChromaVectorStore


# 1. Initialize the embedding service.
embedding_service = EmbeddingService()

# 2. Connect to the existing ChromaDB collection.
vector_store = ChromaVectorStore()

# 3. Initialize retrieval.
retrieval_service = PolicyRetrievalService(
    embedding_service=embedding_service,
    vector_store=vector_store,
)

# 4. Initialize prompt builder.
prompt_builder = PolicyPromptBuilder()

# 5. Initialize LLM generation.
answer_generation_service = AnswerGenerationService()

# 6. Assemble the RAG pipeline.
rag_pipeline = RAGPipeline(
    retrieval_service=retrieval_service,
    prompt_builder=prompt_builder,
    answer_generation_service=answer_generation_service,
)



# 7. Ask a question.
result = rag_pipeline.run(
    question="What are the Medicare coverage requirements for non-invasive vascular studies?",
    n_results=5,
    document_type="LCD",
    jurisdiction="LOCAL",
    state_id=39,
)



print("\nANSWER:")
print(result["answer"])

print("\nSOURCES:")
for source in result["sources"]:
    print(source)

print("\nPROVIDER:", result["provider"])
print("MODEL:", result["model"])


