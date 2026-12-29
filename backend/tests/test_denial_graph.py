
from unittest.mock import MagicMock

import pytest

from app.graph.denial_graph import build_denial_graph


def verification_response(is_supported):
    return {
        "answer": f"""
        {{
            "is_supported": {str(is_supported).lower()},
            "unsupported_claims": [],
            "missing_citations": [],
            "omissions": [],
            "issues": [],
            "verification_summary": "Test verification result."
        }}
        """,
        "provider": "gemini",
        "model": "test-model",
    }


@pytest.fixture
def mock_retrieval_service():
    service = MagicMock()

    service.retrieve.return_value = [
        {
            "id": "chunk_1",
            "text": "Medical necessity must be documented.",
            "metadata": {
                "document_type": "LCD",
                "document_id": "123",
                "document_title": "Example LCD",
                "jurisdiction": "LOCAL",
                "section_heading": "Coverage Criteria",
            },
        }
    ]

    return service


@pytest.fixture
def mock_generation_service():
    service = MagicMock()

    evidence_response = {
        "answer": """
        {
            "coverage_criteria": [
                {
                    "finding": "Medical necessity must be documented.",
                    "source_ids": ["S1"]
                }
            ],
            "documentation_requirements": [],
            "limitations": [],
            "exclusions": [],
            "coding_guidance": [],
            "uncertainties": [],
            "contradictions": [],
            "evidence_sufficient": true
        }
        """,
        "provider": "gemini",
        "model": "test-model",
    }

    answer_response = {
        "answer": "Medical necessity must be documented [S1].",
        "provider": "gemini",
        "model": "test-model",
    }

    service.generate.side_effect = [
        evidence_response,
        answer_response,
        verification_response(True),
    ]

    return service


@pytest.fixture
def denial_graph(
    mock_retrieval_service,
    mock_generation_service,
):
    return build_denial_graph(
        retrieval_service=mock_retrieval_service,
        generation_service=mock_generation_service,
    )


def test_graph_executes_four_agents(
    denial_graph,
    mock_retrieval_service,
    mock_generation_service,
):
    result = denial_graph.invoke({
        "question": "What are the Medicare coverage requirements?"
    })

    assert len(result["retrieved_chunks"]) == 1
    assert result["evidence_analysis"]["evidence_sufficient"] is True

    assert result["verification_result"]["is_supported"] is True

    assert result["final_answer"] == (
        "Medical necessity must be documented [S1]."
    )

    assert result["revision_count"] == 0

    mock_retrieval_service.retrieve.assert_called_once()

    assert mock_generation_service.generate.call_count == 3


def test_graph_passes_retrieval_filters(
    denial_graph,
    mock_retrieval_service,
):
    denial_graph.invoke({
        "question": "Find Ohio LCD coverage requirements",
        "document_type": "LCD",
        "jurisdiction": "LOCAL",
        "state_id": 39,
        "contractor_id": "contractor_123",
    })

    call_args = mock_retrieval_service.retrieve.call_args.kwargs

    assert call_args["document_type"] == "LCD"
    assert call_args["jurisdiction"] == "LOCAL"
    assert call_args["state_id"] == 39
    assert call_args["contractor"] == "contractor_123"


def test_graph_rejects_empty_question(denial_graph):
    with pytest.raises(ValueError):
        denial_graph.invoke({
            "question": "   "
        })


def test_graph_handles_no_retrieved_chunks(
    mock_retrieval_service,
    mock_generation_service,
):
    mock_retrieval_service.retrieve.return_value = []

    graph = build_denial_graph(
        retrieval_service=mock_retrieval_service,
        generation_service=mock_generation_service,
    )

    result = graph.invoke({
        "question": "What does Medicare cover?"
    })

    assert result["retrieved_chunks"] == []
    assert result["evidence_analysis"]["evidence_sufficient"] is False
    assert result["verification_result"]["is_supported"] is False
    assert result["final_answer"] is not None
    assert result["revision_count"] == 0

    # Only answer generation runs.
    assert mock_generation_service.generate.call_count == 1


def test_graph_revises_answer_once(
    mock_retrieval_service,
):
    generation_service = MagicMock()

    evidence_response = {
        "answer": """
        {
            "coverage_criteria": [
                {
                    "finding": "Medical necessity must be documented.",
                    "source_ids": ["S1"]
                }
            ],
            "documentation_requirements": [],
            "limitations": [],
            "exclusions": [],
            "coding_guidance": [],
            "uncertainties": [],
            "contradictions": [],
            "evidence_sufficient": true
        }
        """,
        "provider": "gemini",
        "model": "test-model",
    }

    initial_answer = {
        "answer": "Initial answer [S1].",
        "provider": "gemini",
        "model": "test-model",
    }

    revised_answer = {
        "answer": "Revised answer with supported details [S1].",
        "provider": "gemini",
        "model": "test-model",
    }

    generation_service.generate.side_effect = [
        evidence_response,
        initial_answer,
        verification_response(False),
        revised_answer,
        verification_response(True),
    ]

    graph = build_denial_graph(
        retrieval_service=mock_retrieval_service,
        generation_service=generation_service,
    )

    result = graph.invoke({
        "question": "What are the Medicare coverage requirements?"
    })

    assert result["generated_answer"] == (
        "Revised answer with supported details [S1]."
    )

    assert result["final_answer"] == (
        "Revised answer with supported details [S1]."
    )

    assert result["verification_result"]["is_supported"] is True

    assert result["revision_count"] == 1

    # Evidence + initial answer + first verification
    # + revised answer + second verification.
    assert generation_service.generate.call_count == 5


def test_graph_stops_after_one_failed_revision(
    mock_retrieval_service,
):
    generation_service = MagicMock()

    evidence_response = {
        "answer": """
        {
            "coverage_criteria": [],
            "documentation_requirements": [],
            "limitations": [],
            "exclusions": [],
            "coding_guidance": [],
            "uncertainties": [],
            "contradictions": [],
            "evidence_sufficient": true
        }
        """,
        "provider": "gemini",
        "model": "test-model",
    }

    generation_service.generate.side_effect = [
        evidence_response,
        {
            "answer": "Initial answer [S1].",
            "provider": "gemini",
            "model": "test-model",
        },
        verification_response(False),
        {
            "answer": "Revised answer [S1].",
            "provider": "gemini",
            "model": "test-model",
        },
        verification_response(False),
    ]

    graph = build_denial_graph(
        retrieval_service=mock_retrieval_service,
        generation_service=generation_service,
    )

    result = graph.invoke({
        "question": "What are the coverage requirements?"
    })

    assert result["revision_count"] == 1
    assert result["verification_result"]["is_supported"] is False
    assert result["final_answer"] == "Revised answer [S1]."

    # The graph must not attempt another revision.
    assert generation_service.generate.call_count == 5
