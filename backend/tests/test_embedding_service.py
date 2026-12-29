
import numpy as np
import pytest

from app.services.embedding_service import EmbeddingService


class FakeEmbeddingModel:
    def __init__(self):
        self.last_texts = None
        self.last_options = None

    def encode(self, texts, **kwargs):
        self.last_texts = texts
        self.last_options = kwargs

        return np.array([
            [0.6, 0.8] for _ in texts
        ])


def test_embed_documents():
    fake_model = FakeEmbeddingModel()
    service = EmbeddingService(model=fake_model)

    embeddings = service.embed_documents([
        "Medicare coverage policy",
        "Documentation requirements",
    ])

    assert len(embeddings) == 2
    assert embeddings[0] == [0.6, 0.8]
    assert fake_model.last_texts == [
        "passage: Medicare coverage policy",
        "passage: Documentation requirements",
    ]


def test_embed_query():
    fake_model = FakeEmbeddingModel()
    service = EmbeddingService(model=fake_model)

    embedding = service.embed_query(
        "What documentation is required?"
    )

    assert embedding == [0.6, 0.8]
    assert fake_model.last_texts == [
        "query: What documentation is required?"
    ]


def test_embeddings_are_normalized():
    fake_model = FakeEmbeddingModel()
    service = EmbeddingService(model=fake_model)

    service.embed_documents(["Medicare coverage"])

    assert fake_model.last_options["normalize_embeddings"] is True


def test_empty_document_list():
    fake_model = FakeEmbeddingModel()
    service = EmbeddingService(model=fake_model)

    embeddings = service.embed_documents([])

    assert embeddings == []
    assert fake_model.last_texts is None


def test_empty_query_is_rejected():
    fake_model = FakeEmbeddingModel()
    service = EmbeddingService(model=fake_model)

    with pytest.raises(ValueError):
        service.embed_query("   ")
