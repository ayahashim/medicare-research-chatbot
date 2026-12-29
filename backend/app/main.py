from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Any

from app.services.answer_generation import AnswerGenerationService
from app.services.embedding_service import EmbeddingService
from app.services.policy_retrieval import PolicyRetrievalService
from app.services.vector_store import ChromaVectorStore
from app.services.reranker_service import RerankerService
from app.graph.denial_graph import build_denial_graph
from app.services.prompt_builder import PolicyPromptBuilder
from app.services.rag_pipeline import RAGPipeline

from app.services.history_service import (
    initialize_history_db,
    save_history,
    get_all_history,
    get_history_by_id,
    delete_history
)

from fastapi.middleware.cors import CORSMiddleware
# With FastAPI, lifespan lets us initialize them when the application starts and reuse them across requests.

# This avoids loading the embedding model, ChromaDB connection, reranker, and LLM configuration every time someone asks a question.

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize shared services.
    initialize_history_db()
    embedding_service = EmbeddingService()
    vector_store = ChromaVectorStore(persist_directory="data/chroma_batch_test")
    reranker_service = RerankerService()

    retrieval_service = PolicyRetrievalService(
        embedding_service=embedding_service,
        vector_store=vector_store,
        reranker_service = reranker_service
    )

    generation_service = AnswerGenerationService()

    # Build the LangGraph workflow.
    denial_graph = build_denial_graph(
        retrieval_service=retrieval_service,
        generation_service=generation_service,
        n_results=5,
        candidate_k=20,
        rerank=True,
    )

    app.state.denial_graph = denial_graph
    
    # Initialize Quick RAG pipeline
    prompt_builder = PolicyPromptBuilder()

    rag_pipeline = RAGPipeline(
        retrieval_service=retrieval_service,
        prompt_builder=prompt_builder,
        answer_generation_service=generation_service,
    )

    app.state.rag_pipeline = rag_pipeline

    yield


app = FastAPI(
    title="Denial Chatbot API",
    description=(
        "An AI-powered Medicare claims denial "
        "research assistant."
    ),
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials= True,
    allow_methods=["*"],
    allow_headers=["*"]
)


class QuestionRequest(BaseModel):
    question: str = Field(min_length=1)

    document_type: str | None = None
    jurisdiction: str | None = None
    state_id: int | None = Field(default=None, gt=0)
    contractor_id: str | None = None


class QuestionResponse(BaseModel):
    question: str
    answer: dict[str, Any]
    retrieval_count: int
    evidence_analysis: dict[str, Any] | None = None
    retrieved_chunks: list[dict[str, Any]] = Field(
        default_factory=list
    )
    verification_result: dict[str, Any] | None = None
    revision_count: int = 0
    provider : str | None = None
    model : str | None = None
    fallback_reason : str | None = None

class QuestionResponseRAG(BaseModel):
    question: str
    answer: dict[str, Any]
    retrieval_count: int
    retrieved_chunks: list[dict[str, Any]] = Field(default_factory=list)
    provider : str | None = None
    model : str | None = None
    fallback_reason : str | None = None
 




@app.get("/")
def root():
    return {
        "message": "Welcome to Denial Chatbot",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.post("/ask/rag", response_model=QuestionResponseRAG)
def ask_rag_question(request: QuestionRequest):

    try:
        result = app.state.rag_pipeline.run(
            question=request.question,
            document_type=request.document_type,
            jurisdiction=request.jurisdiction,
            state_id=request.state_id,
            contractor=request.contractor_id,
        )

        retrieved_chunks = result.get("retrieved_chunks", [])
        # Build the API response
        response = QuestionResponseRAG(
            question=request.question,
            answer=result.get("answer"),
            retrieval_count=result["retrieval_count"],
            retrieved_chunks=retrieved_chunks,
            provider = result.get("provider"),
            model = result.get("model"),
            fallback_reason = result.get("fallback_reason")
        )

        # Save the question and complete response
        save_history(
            question=request.question,
            response=response.model_dump(mode="json"),
            research_mode="rag"
        )

        return response
   

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        # Log the actual exception in production.
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while processing the question. {exc}",
        ) from exc


@app.post("/ask/agentic", response_model=QuestionResponse)
def ask_agentic_question(request: QuestionRequest):

    try:
        result = app.state.denial_graph.invoke({
            "question": request.question,
            "document_type": request.document_type,
            "jurisdiction": request.jurisdiction,
            "state_id": request.state_id,
            "contractor_id": request.contractor_id,
        })

        retrieved_chunks = result.get("retrieved_chunks", [])
        # Build the API response
        response = QuestionResponse(
            question=request.question,
            answer=(
                result.get("final_answer")
                or result.get("generated_answer", "")
            ),
            retrieval_count=len(retrieved_chunks),
            evidence_analysis=result.get("evidence_analysis"),
            retrieved_chunks=retrieved_chunks,
            verification_result=result.get("verification_result"),
            revision_count=result.get("revision_count", 0),
        )

        # Save the question and complete response
        save_history(
            question=request.question,
            response=response.model_dump(mode="json"),
            research_mode="agentic",
        )

        return response
   

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        # Log the actual exception in production.
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while processing the question. {exc}",
        ) from exc



@app.get("/history")
def get_history():
    """Return all saved conversations."""

    try:
        return get_all_history()

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve chat history.",
        ) from exc


@app.get("/history/{history_id}")
def get_history_detail(history_id: int):
    """Return one conversation with its complete response."""

    try:
        history = get_history_by_id(history_id)

        if history is None:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found.",
            )

        return history

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve conversation.",
        ) from exc


@app.delete("/history/{history_id}")
def remove_history(history_id: int):
    """Delete one conversation."""

    try:
        deleted = delete_history(history_id)

        if not deleted:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found.",
            )

        return {
            "message": "Conversation deleted successfully.",
            "id": history_id,
        }

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not delete conversation.",
        ) from exc



