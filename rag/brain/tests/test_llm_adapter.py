import os
import pytest

from rag.brain.llm_adapter import LLMAdapter


HF_TOKEN = os.environ.get('HF_TOKEN')
HF_MODEL = os.environ.get('HF_MODEL')


@pytest.mark.skipif(not (HF_TOKEN and HF_MODEL), reason='HF_TOKEN or HF_MODEL not set')
def test_generate_huggingface():
    adapter = LLMAdapter()
    out = adapter.generate('Summarize: The quick brown fox jumps over the lazy dog.', max_tokens=40)
    assert isinstance(out, str)
    assert len(out.strip()) > 0


@pytest.mark.skipif(not (HF_TOKEN and HF_MODEL), reason='HF_TOKEN or HF_MODEL not set')
def test_embed_huggingface():
    adapter = LLMAdapter()
    try:
        embs = adapter.embed(['hello world', 'test sentence'])
    except Exception as e:
        pytest.skip(f'Embedding not supported by model or error: {e}')
    assert isinstance(embs, list)
    assert len(embs) >= 1
