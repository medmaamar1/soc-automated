import os
import json
import pytest

from rag.brain import chains


class DummyRetriever:
    def __init__(self, collection):
        self.collection = collection

    def get_relevant_documents(self, query, top_k=5):
        return [
            {'content': f'doc about {query}', 'score': 0.9}
        ]


class DummyLLM:
    def __init__(self):
        self.calls = []

    def generate(self, prompt, max_tokens=512):
        self.calls.append(prompt)
        # simple echo-style response including a fixed token
        return 'assistant reply referencing docs'


def test_conversational_retrieval(monkeypatch, tmp_path):
    session_id = 'testsession'
    # ensure sessions dir points to tmp for isolation
    monkeypatch.setattr(chains, 'SESSIONS_DIR', str(tmp_path))

    monkeypatch.setattr(chains, 'MilvusRetriever', lambda collection: DummyRetriever(collection))
    dummy = DummyLLM()
    monkeypatch.setattr(chains, 'llm', dummy)

    # first turn
    r1 = chains.conversational_retrieval(session_id, 'what is credential dumping', collection='test')
    assert 'assistant reply' in r1

    # second turn uses saved history
    r2 = chains.conversational_retrieval(session_id, 'how to detect it', collection='test')
    assert 'assistant reply' in r2

    # history file should exist
    history_file = os.path.join(str(tmp_path), f"{session_id}.json")
    assert os.path.exists(history_file)
    with open(history_file, 'r', encoding='utf-8') as fh:
        hist = json.load(fh)
    # expected: at least user, assistant, user, assistant entries
    roles = [h['role'] for h in hist]
    assert 'user' in roles and 'assistant' in roles
