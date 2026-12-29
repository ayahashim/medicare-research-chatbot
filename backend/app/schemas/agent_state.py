
from typing import Any, Literal, NotRequired, TypedDict


class AgentState(TypedDict):
    # Required input
    question: str

    # Optional retrieval filters
    document_type: NotRequired[Literal["NCD", "LCD", "ARTICLE"] | None]
    jurisdiction: NotRequired[Literal["NATIONAL", "LOCAL"] | None]
    state_id: NotRequired[int | None]
    contractor_id: NotRequired[str | None]
    where: NotRequired[dict[str, Any] | None]

    # Retrieval output
    retrieved_chunks: NotRequired[list[dict[str, Any]]]

    # Future agent outputs
    evidence_analysis: NotRequired[dict[str, Any] | None]
    generated_answer: NotRequired[str | None]
    verification_result: NotRequired[dict[str, Any] | None]
    final_answer: NotRequired[str | None]

    # Workflow tracking
    revision_count: NotRequired[int]
    errors: NotRequired[list[str]]
