
from langgraph.graph import StateGraph, START, END


from app.schemas.agent_state import AgentState

from app.services.policy_retrieval import PolicyRetrievalService
from app.services.answer_generation import AnswerGenerationService



from app.agents.evidence_agent import EvidenceAnalysisAgent
from app.agents.answer_agent import AnswerGenerationAgent
from app.agents.verification_agent import VerificationAgent


MAX_REVISIONS = 1


def build_denial_graph(
    retrieval_service: PolicyRetrievalService,
    generation_service: AnswerGenerationService,
    n_results: int = 5,
    candidate_k: int = 20,
    rerank: bool = True,
):
    """
    Denial Chatbot LangGraph workflow.

    Retrieval
       -> Evidence Analysis
       -> Answer Generation
       -> Verification
       -> Conditional Revision
       -> Final Answer
    """

    evidence_agent = EvidenceAnalysisAgent(generation_service)
    answer_agent = AnswerGenerationAgent(generation_service)
    verification_agent = VerificationAgent(generation_service)

    # ----------------------------------
    # Node 1: Retrieval
    # ----------------------------------

    def retrieve_policies(state: AgentState) -> dict:

        question = state["question"]

        if not question.strip():
            raise ValueError("Question cannot be empty.")

        chunks = retrieval_service.retrieve(
            question=question,
            n_results=n_results,
            candidate_k=candidate_k,
            rerank=rerank,
            where=state.get("where"),
            document_type=state.get("document_type"),
            jurisdiction=state.get("jurisdiction"),
            state_id=state.get("state_id"),
            contractor=state.get("contractor_id"),
        )

        return {
            "retrieved_chunks": chunks,
            "revision_count": 0,
        }

    # ----------------------------------
    # Node 2: Evidence Analysis
    # ----------------------------------

    def analyze_evidence(state: AgentState) -> dict:

        analysis = evidence_agent.run(
            question=state["question"],
            retrieved_chunks=state.get("retrieved_chunks", []),
        )

        return {
            "evidence_analysis": analysis,
        }

    # ----------------------------------
    # Node 3: Initial Answer Generation
    # ----------------------------------

    def generate_answer(state: AgentState) -> dict:

        result = answer_agent.run(
            question=state["question"],
            evidence_analysis=state["evidence_analysis"],
            retrieved_chunks=state.get("retrieved_chunks", []),
        )

        return {
            "generated_answer": result["answer"],
            "generate_provider": result.get("provider"),
            "generate_model": result.get("model"),
            "generate_fallback_reason": result.get("fallback_reason")
        }

    # ----------------------------------
    # Node 4: Answer Verification
    # ----------------------------------

    def verify_answer(state: AgentState) -> dict:

        result = verification_agent.run(
            question=state["question"],
            generated_answer=state["generated_answer"],
            retrieved_chunks=state.get("retrieved_chunks", []),
        )

        return {
            "verification_result": result,
            "final_answer": state["generated_answer"],
        }

    # ----------------------------------
    # Node 5: Revise Answer
    # ----------------------------------

    def revise_answer(state: AgentState) -> dict:

        result = answer_agent.run(
            question=state["question"],
            evidence_analysis=state["evidence_analysis"],
            retrieved_chunks=state.get("retrieved_chunks", []),
            verification_feedback=state["verification_result"],
        )

        return {
            "generated_answer": result["answer"],
            "generate_provider": result.get("provider"),
            "generate_model": result.get("model"),
            "generate_fallback_reason": result.get("fallback_reason"),
            "revision_count": state.get("revision_count", 0) + 1,
        }

    # ----------------------------------
    # Conditional Routing
    # ----------------------------------

    def route_after_verification(state: AgentState) -> str:

        verification = state["verification_result"]

        # No evidence means there is nothing to revise against.
        if not state.get("retrieved_chunks"):
            return "finish"

        # The answer passed verification.
        if verification["is_supported"]:
            return "finish"

        # Maximum revision attempts reached.
        if state.get("revision_count", 0) >= MAX_REVISIONS:
            return "finish"

        # Give the answer agent one opportunity to revise.
        return "revise"

    # ----------------------------------
    # Build the graph
    # ----------------------------------

    workflow = StateGraph(AgentState)

    workflow.add_node("retrieve_policies", retrieve_policies)
    workflow.add_node("analyze_evidence", analyze_evidence)
    workflow.add_node("generate_answer", generate_answer)
    workflow.add_node("verify_answer", verify_answer)
    workflow.add_node("revise_answer", revise_answer)

    workflow.add_edge(START, "retrieve_policies")
    workflow.add_edge("retrieve_policies", "analyze_evidence")
    workflow.add_edge("analyze_evidence", "generate_answer")
    workflow.add_edge("generate_answer", "verify_answer")

    workflow.add_conditional_edges(
        "verify_answer",
        route_after_verification,
        {
            "revise": "revise_answer",
            "finish": END,
        },
    )

    workflow.add_edge("revise_answer", "verify_answer")

    return workflow.compile()


