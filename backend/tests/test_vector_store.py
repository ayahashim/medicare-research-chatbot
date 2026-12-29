
import pytest

from app.models.policy_chunk import PolicyChunk
from app.services.vector_store import ChromaVectorStore


def make_chunk(
    chunk_id="108:1:indications_limitations:0",
    content="Medicare coverage requires specific clinical conditions.",
    document_id="108",
    document_type="NCD",
    jurisdiction="NATIONAL",
    state_id=None,
    contractor=None,
):
    return PolicyChunk(
        chunk_id=chunk_id,
        document_id=document_id,
        document_version=1,
        display_id="100.3",
        document_title="Test Medicare Policy",
        document_type=document_type,
        jurisdiction=jurisdiction,
        state_id=state_id,
        contractor=contractor,
        source_url="https://www.cms.gov/medicare-coverage-database",
        section_key="indications_limitations",
        section_heading="Indications and Limitations",
        chunk_index=0,
        content=content,
        effective_date="2025-01-01",
        effective_end_date=None,
    )


@pytest.fixture
def store(tmp_path):
    return ChromaVectorStore(
        persist_directory=str(tmp_path / "chroma_test")
    )


def test_store_and_count_chunks(store):
    chunk = make_chunk()

    store.upsert_chunks(
        [chunk],
        [[0.6, 0.8]],
    )

    assert store.count() == 1


def test_search_returns_stored_content(store):
    chunk = make_chunk()

    store.upsert_chunks(
        [chunk],
        [[0.6, 0.8]],
    )

    results = store.search(
        query_embedding=[0.6, 0.8],
        n_results=1,
    )

    assert len(results) == 1
    assert results[0]["content"] == chunk.content
    assert results[0]["chunk_id"] == chunk.chunk_id


def test_metadata_is_preserved(store):
    chunk = make_chunk()

    store.upsert_chunks(
        [chunk],
        [[0.6, 0.8]],
    )

    results = store.search(
        query_embedding=[0.6, 0.8],
    )

    metadata = results[0]["metadata"]

    assert metadata["document_id"] == "108"
    assert metadata["document_version"] == 1
    assert metadata["section_key"] == "indications_limitations"
    assert metadata["effective_date"] == "2025-01-01"
    assert "effective_end_date" not in metadata


def test_upsert_updates_existing_chunk(store):
    original = make_chunk(content="Original policy text.")

    store.upsert_chunks([original], [[0.6, 0.8]])

    updated = make_chunk(content="Updated policy text.")

    store.upsert_chunks([updated], [[0.6, 0.8]])

    assert store.count() == 1

    results = store.search([0.6, 0.8])

    assert results[0]["content"] == "Updated policy text."


def test_delete_chunks(store):
    chunk = make_chunk()

    store.upsert_chunks([chunk], [[0.6, 0.8]])

    store.delete_chunks([chunk.chunk_id])

    assert store.count() == 0


def test_empty_chunks_do_not_change_store(store):
    store.upsert_chunks([], [])

    assert store.count() == 0


def test_chunk_embedding_count_must_match(store):
    chunk = make_chunk()

    with pytest.raises(ValueError):
        store.upsert_chunks([chunk], [])


def test_empty_query_embedding_is_rejected(store):
    with pytest.raises(ValueError):
        store.search([])

def test_build_metadata_includes_policy_classification():
    chunk = make_chunk()

    metadata = ChromaVectorStore._build_metadata(chunk)

    assert metadata["document_type"] == chunk.document_type
    assert metadata["jurisdiction"] == chunk.jurisdiction
    assert metadata["section_key"] == chunk.section_key


def test_search_filters_by_document_type(store):
    chunks = [
        make_chunk(
            chunk_id="ncd-1",
            document_id="108",
            document_type="NCD",
        ),
        make_chunk(
            chunk_id="lcd-1",
            document_id="L34045",
            document_type="LCD",
            jurisdiction="LOCAL",
            state_id=39,
            contractor="CGS Administrators LLC",
        ),
        make_chunk(
            chunk_id="article-1",
            document_id="A56697",
            document_type="ARTICLE",
            jurisdiction="LOCAL",
            state_id=39,
            contractor="CGS Administrators LLC",
        ),
    ]

    embeddings = [[0.6, 0.8]] * len(chunks)

    store.upsert_chunks(chunks, embeddings)

    results = store.search(
        query_embedding=[0.6, 0.8],
        n_results=10,
        where={"document_type": {"$eq": "LCD"}},
    )

    assert len(results) == 1
    assert results[0]["metadata"]["document_type"] == "LCD"


def test_search_filters_by_jurisdiction(store):
    chunks = [
        make_chunk(
            chunk_id="ncd-1",
            document_id="108",
            document_type="NCD",
            jurisdiction="NATIONAL",
        ),
        make_chunk(
            chunk_id="lcd-1",
            document_id="L34045",
            document_type="LCD",
            jurisdiction="LOCAL",
            state_id=39,
            contractor="CGS Administrators LLC",
        ),
    ]

    store.upsert_chunks(
        chunks,
        [[0.6, 0.8]] * len(chunks),
    )

    results = store.search(
        query_embedding=[0.6, 0.8],
        n_results=10,
        where={"jurisdiction": {"$eq": "LOCAL"}},
    )

    assert len(results) == 1
    assert results[0]["metadata"]["jurisdiction"] == "LOCAL"


def test_search_combines_multiple_metadata_filters(store):
    chunks = [
        make_chunk(
            chunk_id="ohio-lcd",
            document_id="L34045",
            document_type="LCD",
            jurisdiction="LOCAL",
            state_id=39,
            contractor="CGS Administrators LLC",
        ),
        make_chunk(
            chunk_id="national-ncd",
            document_id="108",
            document_type="NCD",
            jurisdiction="NATIONAL",
        ),
        make_chunk(
            chunk_id="other-lcd",
            document_id="L12345",
            document_type="LCD",
            jurisdiction="LOCAL",
            state_id=36,
            contractor="Other Contractor",
        ),
    ]

    store.upsert_chunks(
        chunks,
        [[0.6, 0.8]] * len(chunks),
    )

    results = store.search(
        query_embedding=[0.6, 0.8],
        n_results=10,
        where={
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
        },
    )

    assert len(results) == 1

    metadata = results[0]["metadata"]

    assert metadata["document_id"] == "L34045"
    assert metadata["document_type"] == "LCD"
    assert metadata["jurisdiction"] == "LOCAL"
    assert metadata["state_id"] == 39
    assert metadata["contractor"] == "CGS Administrators LLC"


def test_search_returns_empty_when_no_metadata_matches(store):
    chunk = make_chunk()

    store.upsert_chunks([chunk], [[0.6, 0.8]])

    results = store.search(
        query_embedding=[0.6, 0.8],
        n_results=10,
        where={"document_type": {"$eq": "ARTICLE"}},
    )

    assert results == []


