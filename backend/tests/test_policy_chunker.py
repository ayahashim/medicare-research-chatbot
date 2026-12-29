
from app.models.policy_section import PolicySection
from app.services.policy_chunker import PolicyChunker


def make_section(content):
    return PolicySection(
        document_id="108",
        document_version=1,
        display_id="100.3",
        document_title="24-Hour Ambulatory Esophageal pH Monitoring",
        
        document_type="NCD",
        jurisdiction="NATIONAL",
        state_id=None,
        contractor=None,
        source_url="https://www.cms.gov/medicare-coverage-database/view/ncd.aspx?ncdid=108",

        section_key="indications_limitations",
        heading="Indications and Limitations",
        content=content,
        effective_date="1985-06-11",
        effective_end_date=None,
    )


def test_short_section_produces_one_chunk():
    section = make_section("Medicare covers this diagnostic procedure.")

    chunker = PolicyChunker()
    chunks = chunker.chunk_section(section)

    assert len(chunks) == 1
    assert chunks[0].content == section.content


def test_long_section_is_split():
    content = " ".join(
        [f"Sentence number {i} contains policy information." for i in range(100)]
    )

    section = make_section(content)

    chunker = PolicyChunker(
        chunk_size=200,
        chunk_overlap=30,
    )

    chunks = chunker.chunk_section(section)

    assert len(chunks) > 1
    assert all(len(chunk.content) <= 200 for chunk in chunks)


def test_chunk_ids_are_unique():
    content = " ".join(
        [f"Policy sentence number {i}." for i in range(50)]
    )

    section = make_section(content)

    chunks = PolicyChunker(
        chunk_size=100,
        chunk_overlap=20,
    ).chunk_section(section)

    chunk_ids = [chunk.chunk_id for chunk in chunks]

    assert len(chunk_ids) == len(set(chunk_ids))


def test_chunk_metadata_is_preserved():
    section = make_section(
        "Medicare coverage requires specific clinical conditions."
    )

    chunks = PolicyChunker().chunk_section(section)

    chunk = chunks[0]

    assert chunk.document_id == "108"
    assert chunk.document_version == 1
    assert chunk.display_id == "100.3"
    assert chunk.section_key == "indications_limitations"
    assert chunk.section_heading == "Indications and Limitations"
    assert chunk.effective_date == "1985-06-11"


def test_chunk_index_starts_at_zero():
    content = " ".join(
        [f"Policy sentence number {i}." for i in range(50)]
    )

    section = make_section(content)

    chunks = PolicyChunker(
        chunk_size=100,
        chunk_overlap=20,
    ).chunk_section(section)

    assert chunks[0].chunk_index == 0
    assert [chunk.chunk_index for chunk in chunks] == list(
        range(len(chunks))
    )


def test_empty_section_produces_no_chunks():
    section = make_section("")

    chunks = PolicyChunker().chunk_section(section)

    assert chunks == []


def test_invalid_chunk_settings():
    import pytest

    with pytest.raises(ValueError):
        PolicyChunker(chunk_size=100, chunk_overlap=100)

    with pytest.raises(ValueError):
        PolicyChunker(chunk_size=0)
