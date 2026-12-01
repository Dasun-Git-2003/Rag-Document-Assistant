import pytest

from backend.app.core.config import settings
from backend.app.services.embedding_service import EmbeddingService


class FakeEmbeddings:
    def __init__(self):
        self.documents_call = None
        self.query_call = None

    def embed_documents(self, texts, **kwargs):
        self.documents_call = (texts, kwargs)
        return [[0.1] * settings.EMBEDDING_DIMENSION for _ in texts]

    def embed_query(self, text, **kwargs):
        self.query_call = (text, kwargs)
        return [0.1] * settings.EMBEDDING_DIMENSION


def test_embed_texts_uses_hosted_document_embeddings(monkeypatch):
    monkeypatch.setattr(settings, "EMBEDDING_DIMENSION", 768)
    service = object.__new__(EmbeddingService)
    service._model = FakeEmbeddings()

    embeddings = service.embed_texts(["A source passage"], batch_size=200)

    assert len(embeddings) == 1
    assert len(embeddings[0]) == 768
    assert service.model.documents_call == (
        ["title: none | text: A source passage"],
        {"batch_size": 100, "output_dimensionality": 768},
    )


def test_embed_query_uses_question_answering_prefix(monkeypatch):
    monkeypatch.setattr(settings, "EMBEDDING_DIMENSION", 768)
    service = object.__new__(EmbeddingService)
    service._model = FakeEmbeddings()

    embedding = service.embed_query("What does the source say?")

    assert len(embedding) == 768
    assert service.model.query_call == (
        "task: question answering | query: What does the source say?",
        {"output_dimensionality": 768},
    )


def test_embed_query_rejects_empty_text():
    service = object.__new__(EmbeddingService)
    service._model = FakeEmbeddings()

    with pytest.raises(ValueError, match="cannot be empty"):
        service.embed_query("  ")
