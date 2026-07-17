import os
import sys
# ensure repository root is on sys.path so `import rag` works
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import pytest


def load_env(path='.env'):
    if not os.path.exists(path):
        return
    for line in open(path, 'r', encoding='utf-8'):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        if '=' not in line:
            continue
        k, v = line.split('=', 1)
        k = k.strip()
        v = v.strip()
        if v:
            os.environ[k] = v


def main():
    load_env()
    # run the specific pytest file
    ret = pytest.main(['-q', 'rag/brain/tests/test_llm_adapter.py'])

    # call LLM for a quick sample
    try:
        from rag.brain.llm_adapter import LLMAdapter
        llm = LLMAdapter()
        resp = llm.generate('Summarize the recent NVD ingest in one sentence.', max_tokens=80)
        print('\n=== LLM sample response ===')
        print(resp)
    except Exception as e:
        print('LLM call error:', e)

    sys.exit(ret)


if __name__ == '__main__':
    main()
