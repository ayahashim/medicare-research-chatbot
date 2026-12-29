
import pytest

from app.services.policy_retrieval import PolicyRetrievalService


class FakeEmbeddingService:
    def __init__(self):
        self.received_question = None

    def embed_query(self, question):
        self.received_question = question
        return [0.6, 0.8]


class FakeVectorStore:
    def __init__(self):
        self.received_embedding = None
        self.received_n_results = None
        self.received_where = None

    def search(self, query_embedding, n_results=5, where=None):
        self.received_embedding = query_embedding
        self.received_n_results = n_results
        self.received_where = where

        return [
            {
                "chunk_id": "108:1:indications_limitations:0",
                "content": "Medicare covers this service under specified conditions.",
                "metadata": {
                    "document_id": "108",
                    "display_id": "100.3",
                    "section_key": "indications_limitations",
                },
                "distance": 0.12,
            }
        ]


@pytest.fixture
def retrieval_service():
    embedding_service = FakeEmbeddingService()
    vector_store = FakeVectorStore()

    service = PolicyRetrievalService(
        embedding_service=embedding_service,
        vector_store=vector_store,
    )

    return service, embedding_service, vector_store


def test_retrieves_relevant_policy_chunks(retrieval_service):
    service, embedding_service, vector_store = retrieval_service

    results = service.retrieve(
        "What are the coverage conditions?"
    )

    assert len(results) == 1
    assert results[0]["metadata"]["document_id"] == "108"
    assert results[0]["metadata"]["section_key"] == (
        "indications_limitations"
    )


def test_question_is_converted_to_embedding(retrieval_service):
    service, embedding_service, vector_store = retrieval_service

    question = "What are the coverage conditions?"

    service.retrieve(question)

    assert embedding_service.received_question == question
    assert vector_store.received_embedding == [0.6, 0.8]


def test_custom_result_count_is_passed(retrieval_service):
    service, _, vector_store = retrieval_service

    service.retrieve(
        "What is covered?",
        n_results=3,
    )

    assert vector_store.received_n_results == 3


def test_metadata_filter_is_passed(retrieval_service):
    service, _, vector_store = retrieval_service

    filters = {"document_id": "108"}

    service.retrieve(
        "What is covered?",
        where=filters,
    )

    assert vector_store.received_where == filters


def test_empty_question_is_rejected(retrieval_service):
    service, _, _ = retrieval_service

    with pytest.raises(ValueError):
        service.retrieve("   ")


def test_invalid_result_count_is_rejected(retrieval_service):
    service, _, _ = retrieval_service

    with pytest.raises(ValueError):
        service.retrieve("What is covered?", n_results=0)


def test_build_where_filter_returns_none_when_no_filters():
    result = PolicyRetrievalService._build_where_filter()

    assert result is None


def test_build_where_filter_returns_custom_where():
    filters = {"document_id": {"$eq": "108"}}

    result = PolicyRetrievalService._build_where_filter(
        where=filters
    )

    assert result == filters


@pytest.mark.parametrize(
    "document_type",
    ["NCD", "LCD", "ARTICLE"],
)
def test_build_where_filter_by_document_type(document_type):
    result = PolicyRetrievalService._build_where_filter(
        document_type=document_type
    )

    assert result == {
        "document_type": {"$eq": document_type}
    }


@pytest.mark.parametrize(
    "jurisdiction",
    ["NATIONAL", "LOCAL"],
)
def test_build_where_filter_by_jurisdiction(jurisdiction):
    result = PolicyRetrievalService._build_where_filter(
        jurisdiction=jurisdiction
    )

    assert result == {
        "jurisdiction": {"$eq": jurisdiction}
    }


def test_build_where_filter_by_state_id():
    result = PolicyRetrievalService._build_where_filter(
        state_id=39
    )

    assert result == {
        "state_id": {"$eq": 39}
    }


def test_build_where_filter_by_contractor():
    result = PolicyRetrievalService._build_where_filter(
        contractor="CGS Administrators LLC"
    )

    assert result == {
        "contractor": {
            "$eq": "CGS Administrators LLC"
        }
    }


def test_build_where_filter_combines_multiple_conditions():
    result = PolicyRetrievalService._build_where_filter(
        document_type="LCD",
        jurisdiction="LOCAL",
        state_id=39,
        contractor="CGS Administrators LLC",
    )

    assert result == {
        "$and": [
            {"document_type": {"$eq": "LCD"}},
            {"jurisdiction": {"$eq": "LOCAL"}},
            {"state_id": {"$eq": 39}},
            {
                "contractor": {
                    "$eq": "CGS Administrators LLC"
                }
            },
        ]
    }


def test_build_where_filter_combines_custom_where_with_metadata():
    filters = {"document_id": {"$eq": "108"}}

    result = PolicyRetrievalService._build_where_filter(
        where=filters,
        document_type="NCD",
        jurisdiction="NATIONAL",
    )

    assert result == {
        "$and": [
            filters,
            {"document_type": {"$eq": "NCD"}},
            {"jurisdiction": {"$eq": "NATIONAL"}},
        ]
    }


def test_build_where_filter_ignores_none_values():
    result = PolicyRetrievalService._build_where_filter(
        document_type="NCD",
        jurisdiction=None,
        state_id=None,
        contractor=None,
    )

    assert result == {
        "document_type": {"$eq": "NCD"}
    }


def test_build_where_filter_preserves_empty_where():
    result = PolicyRetrievalService._build_where_filter(
        where={}
    )

    assert result == {}



def test_retrieve_passes_document_type_filter(retrieval_service):
    service, _, vector_store = retrieval_service

    service.retrieve(
        "What are the coverage requirements?",
        document_type="LCD",
    )

    assert vector_store.received_where == {
        "document_type": {"$eq": "LCD"}
    }


def test_retrieve_passes_jurisdiction_filter(retrieval_service):
    service, _, vector_store = retrieval_service

    service.retrieve(
        "What are the coverage requirements?",
        jurisdiction="LOCAL",
    )

    assert vector_store.received_where == {
        "jurisdiction": {"$eq": "LOCAL"}
    }


def test_retrieve_passes_state_id_filter(retrieval_service):
    service, _, vector_store = retrieval_service

    service.retrieve(
        "What are the coverage requirements?",
        state_id=39,
    )

    assert vector_store.received_where == {
        "state_id": {"$eq": 39}
    }


def test_retrieve_passes_contractor_filter(retrieval_service):
    service, _, vector_store = retrieval_service

    service.retrieve(
        "What are the coverage requirements?",
        contractor="CGS Administrators LLC",
    )

    assert vector_store.received_where == {
        "contractor": {
            "$eq": "CGS Administrators LLC"
        }
    }


def test_retrieve_combines_all_metadata_filters(retrieval_service):
    service, _, vector_store = retrieval_service

    service.retrieve(
        "What are the coverage requirements?",
        document_type="LCD",
        jurisdiction="LOCAL",
        state_id=39,
        contractor="CGS Administrators LLC",
    )

    assert vector_store.received_where == {
        "$and": [
            {"document_type": {"$eq": "LCD"}},
            {"jurisdiction": {"$eq": "LOCAL"}},
            {"state_id": {"$eq": 39}},
            {
                "contractor": {
                    "$eq": "CGS Administrators LLC"
                }
            },
        ]
    }


def test_retrieve_combines_custom_and_metadata_filters(
    retrieval_service,
):
    service, _, vector_store = retrieval_service

    custom_filter = {
        "document_id": {"$eq": "108"}
    }

    service.retrieve(
        "What are the coverage requirements?",
        where=custom_filter,
        document_type="NCD",
    )

    assert vector_store.received_where == {
        "$and": [
            custom_filter,
            {"document_type": {"$eq": "NCD"}},
        ]
    }


def test_retrieve_rejects_invalid_state_id(retrieval_service):
    service, embedding_service, vector_store = retrieval_service

    with pytest.raises(ValueError):
        service.retrieve(
            "What are the coverage requirements?",
            state_id=0,
        )

    # Validation happens before embedding and database retrieval.
    assert embedding_service.received_question is None
    assert vector_store.received_embedding is None
