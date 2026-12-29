
from app.models.policy_section import PolicySection
from app.services.policy_ingestion import PolicyIngestionService
from app.services.policy_chunker import PolicyChunker


class FakeEmbeddingService:
    def __init__(self):
        self.received_texts = None

    def embed_documents(self, texts):
        self.received_texts = texts
        return [[0.6, 0.8] for _ in texts]


class FakeVectorStore:
    def __init__(self):
        self.stored_chunks = []
        self.stored_embeddings = []

    def upsert_chunks(self, chunks, embeddings):
        self.stored_chunks = chunks
        self.stored_embeddings = embeddings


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


def make_service():
    embedding_service = FakeEmbeddingService()
    vector_store = FakeVectorStore()

    service = PolicyIngestionService(
        chunker=PolicyChunker(
            chunk_size=200,
            chunk_overlap=30,
        ),
        embedding_service=embedding_service,
        vector_store=vector_store,
    )

    return service, embedding_service, vector_store


def test_ingestion_creates_and_stores_chunks():
    service, embedding_service, vector_store = make_service()

    section = make_section(
        "Medicare coverage requires specific clinical conditions."
    )

    chunks = service.ingest_sections([section])

    assert len(chunks) == 1
    assert len(vector_store.stored_chunks) == 1
    assert len(vector_store.stored_embeddings) == 1


def test_ingestion_generates_embeddings_for_chunk_text():
    service, embedding_service, vector_store = make_service()

    section = make_section("Medicare covers this service.")

    service.ingest_sections([section])

    assert embedding_service.received_texts == [
        "Medicare covers this service."
    ]


def test_ingestion_preserves_chunk_metadata():
    service, _, vector_store = make_service()

    section = make_section("Medicare coverage conditions.")

    chunks = service.ingest_sections([section])

    assert chunks[0].document_id == "108"
    assert chunks[0].section_key == "indications_limitations"
    assert vector_store.stored_chunks[0].display_id == "100.3"


def test_empty_sections_do_not_generate_embeddings():
    service, embedding_service, vector_store = make_service()

    result = service.ingest_sections([])

    assert result == []
    assert embedding_service.received_texts is None
    assert vector_store.stored_chunks == []


def test_empty_section_content_is_not_stored():
    service, embedding_service, vector_store = make_service()

    section = make_section("")

    result = service.ingest_sections([section])

    assert result == []
    assert embedding_service.received_texts is None
    assert vector_store.stored_chunks == []
