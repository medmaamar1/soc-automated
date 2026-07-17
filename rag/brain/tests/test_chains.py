import pytest

from rag.brain import chains


class DummyRetriever:
    def __init__(self, collection):
        self.collection = collection

    def get_relevant_documents(self, query, top_k=5):
        return [
            {'content': 'doc one content', 'score': 0.95},
            {'content': 'doc two content', 'score': 0.9},
        ][:top_k]


class DummyLLM:
    def generate(self, prompt, max_tokens=512):
        assert 'RETRIEVED DOCUMENTS' in prompt or 'RETRIEVED DOCUMENTS:' in prompt
        return 'dummy answer'


def test_retrieval_qa_monkeypatch(monkeypatch):
    monkeypatch.setattr(chains, 'MilvusRetriever', lambda collection: DummyRetriever(collection))
    monkeypatch.setattr(chains, 'llm', DummyLLM())

    out = chains.retrieval_qa('test query', collection='test_coll', top_k=2)
    assert out == 'dummy answer'
