import pytest
from unittest.mock import patch, Mock

from rag.brain.milvus_retriever import MilvusRetriever


class FakeHit:
    def __init__(self, distance, entity):
        self.distance = distance
        self.entity = entity


def test_get_relevant_documents(monkeypatch):
    # Mock SentenceTransformer.encode
    class FakeModel:
        def encode(self, texts, convert_to_numpy=True):
            return [[0.1, 0.2]]

    # Mock Collection.search to return a nested list of hits
    fake_hit = FakeHit(0.12, {'cve_id': 'CVE-TEST', 'description': 'Test desc', 'content_hash': 'abc'})
    fake_results = [[fake_hit]]

    monkeypatch.setattr('rag.brain.milvus_retriever.SentenceTransformer', lambda *a, **k: FakeModel())

    class FakeCollection:
        def __init__(self, name):
            pass

        def search(self, *args, **kwargs):
            return fake_results

    monkeypatch.setattr('rag.brain.milvus_retriever.Collection', FakeCollection)
    # monkeypatch connections.connect to no-op
    monkeypatch.setattr('rag.brain.milvus_retriever.connections', Mock(connect=lambda *a, **k: None))

    r = MilvusRetriever('nvd_cve')
    docs = r.get_relevant_documents('test', top_k=1)
    assert isinstance(docs, list)
    assert docs[0]['metadata']['cve_id'] == 'CVE-TEST'
