
"""
Medicare Research Chatbot - Command Line Interface

Supports two research modes:
1. Quick RAG
2. Deep Research (LangGraph)

Reuses the existing backend services and workflows.
"""

import json

from app.services.embedding_service import EmbeddingService
from app.services.vector_store import ChromaVectorStore
from app.services.reranker_service import RerankerService
from app.services.policy_retrieval import PolicyRetrievalService
from app.services.answer_generation import AnswerGenerationService
from app.services.prompt_builder import PolicyPromptBuilder
from app.services.rag_pipeline import RAGPipeline
from app.graph.denial_graph import build_denial_graph


def initialize_chatbot():
    """
    Initialize the shared AI services and research workflows.

    Returns:
        A dictionary containing the RAG pipeline and agentic graph.
    """

    print("\nInitializing Medicare Research Chatbot...")

    # Initialize the embedding model.
    embedding_service = EmbeddingService()

    # Connect to the existing ChromaDB collection.
    vector_store = ChromaVectorStore(
        persist_directory="data/chroma_batch_test"
    )

    # Initialize the document reranker.
    reranker_service = RerankerService()

    # Initialize CMS policy retrieval.
    retrieval_service = PolicyRetrievalService(
        embedding_service=embedding_service,
        vector_store=vector_store,
        reranker_service=reranker_service
    )

    # Initialize LLM generation.
    generation_service = AnswerGenerationService()

    # Initialize the prompt builder for Quick RAG.
    prompt_builder = PolicyPromptBuilder()

    # Build the Quick RAG pipeline.
    rag_pipeline = RAGPipeline(
        retrieval_service=retrieval_service,
        prompt_builder=prompt_builder,
        answer_generation_service=generation_service
    )

    # Build the agentic LangGraph workflow.
    denial_graph = build_denial_graph(
        retrieval_service=retrieval_service,
        generation_service=generation_service,
        n_results=5,
        candidate_k=20,
        rerank=True
    )

    print("Chatbot initialized successfully!")

    return {
        "rag_pipeline": rag_pipeline,
        "denial_graph": denial_graph
    }


def get_user_input():
    """
    Collect a question and research mode from the user.

    Returns:
        Tuple containing the question and selected mode.
    """

    print("\nSelect Research Mode:")
    print("1. Quick RAG")
    print("2. Deep Research")
    print("Type 'exit' to quit.")

    mode = input("\nEnter your choice (1 or 2): ").strip()

    if mode.lower() == "exit":
        return None, None

    if mode not in ("1", "2"):
        print("Invalid choice. Please select 1 or 2.")
        return "", None

    question = input("\nEnter your Medicare question: ").strip()

    if not question:
        print("Please enter a valid question.")
        return "", None

    return question, mode


def generate_response(chatbot, question, mode):
    """
    Generate an answer using the selected research workflow.

    Args:
        chatbot: Initialized chatbot components.
        question: User's Medicare coverage question.
        mode: Selected research mode.

    Returns:
        Workflow result containing the generated answer and evidence.
    """

    if mode == "1":
        print("\nRunning Quick RAG...")

        return chatbot["rag_pipeline"].run(
            question=question,
            n_results=5,
            candidate_k=20,
            rerank=True
        )

    print("\nRunning Deep Research...")

    return chatbot["denial_graph"].invoke({
        "question": question
    })


def display_response(result, mode):
    """
    Display the generated answer and supporting CMS evidence.
    """

    print("\n" + "=" * 60)
    print("MEDICARE RESEARCH CHATBOT - RESPONSE")
    print("=" * 60)

    # Extract the answer according to the selected workflow.
    if mode == "1":
        answer = result.get("answer", {})
    else:
        answer = result.get(
            "final_answer",
            result.get("generated_answer", {})
        )

    print("\nFINAL ANSWER:")

    if isinstance(answer, dict):
        print(json.dumps(answer, indent=4, ensure_ascii=False))
    else:
        print(answer)

    # Display generation metadata for Quick RAG.
    if mode == "1":
        print("\nGENERATION DETAILS:")
        print("Provider:", result.get("provider"))
        print("Model:", result.get("model"))
        print("Retrieved documents:", result.get("retrieval_count"))

    # Display verification information for Deep Research.
    else:
        verification = result.get("verification_result")

        if verification:
            print("\nVERIFICATION RESULTS:")

            if isinstance(verification, dict):
                print(
                    "Supported:",
                    verification.get("is_supported")
                )
                print(
                    "Summary:",
                    verification.get("verification_summary")
                )

                for field in (
                    "unsupported_claims",
                    "missing_citations",
                    "issues"
                ):
                    print(f"\n{field.replace('_', ' ').title()}:")

                    for item in verification.get(field, []):
                        print("-", item)

            else:
                print(verification)

        print(
            "\nRevision count:",
            result.get("revision_count", 0)
        )

        evidence_analysis = result.get("evidence_analysis")

        if evidence_analysis:
            print("\nEVIDENCE ANALYSIS:")

            if isinstance(evidence_analysis, (dict, list)):
                print(
                    json.dumps(
                        evidence_analysis,
                        indent=4,
                        ensure_ascii=False
                    )
                )
            else:
                print(evidence_analysis)

    # Display supporting CMS sources.
    print("\nSUPPORTING CMS SOURCES:")

    sources = result.get("sources", [])

    if sources:
        for source in sources:
            print(source)
    else:
        retrieved_chunks = result.get("retrieved_chunks", [])

        if retrieved_chunks:
            for index, chunk in enumerate(retrieved_chunks, start=1):
                print(f"\nSource {index}:")
                print(chunk)
        else:
            print("No source information available.")

    print("\n" + "=" * 60)


def main():
    """
    Main interactive chatbot loop.
    """

    try:
        chatbot = initialize_chatbot()

        while True:
            question, mode = get_user_input()

            if question is None:
                print("\nThank you for using Medicare Research Chatbot!")
                break

            if not question:
                continue

            try:
                result = generate_response(
                    chatbot=chatbot,
                    question=question,
                    mode=mode
                )

                display_response(result, mode)

            except Exception as error:
                print("\nAn error occurred while generating the response.")
                print("Error:", error)

    except Exception as error:
        print("\nFailed to initialize the chatbot.")
        print("Error:", error)


if __name__ == "__main__":
    main()
