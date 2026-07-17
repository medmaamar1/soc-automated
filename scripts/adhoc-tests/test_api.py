import os
import requests

token = os.environ.get('HF_TOKEN')
print(f"Token: {token[:10]}...")

tests = [
    ('router /v1/chat/completions (Qwen)', 'https://router.huggingface.co/v1/chat/completions', {'model': 'Qwen/Qwen2.5-7B-Instruct', 'messages': [{'role': 'user', 'content': 'hi'}]}),
    ('router /pipeline (MiniLM)', 'https://router.huggingface.co/pipeline/feature-extraction/sentence-transformers/all-MiniLM-L6-v2', {'inputs': ['test']}),
    ('api-inference (MiniLM)', 'https://api-inference.huggingface.co/pipeline/feature-extraction/sentence-transformers/all-MiniLM-L6-v2', {'inputs': ['test']}),
    ('router (gte-large)', 'https://router.huggingface.co/pipeline/feature-extraction/thenlper/gte-large', {'inputs': ['test']}),
]

for name, url, payload in tests:
    try:
        r = requests.post(url, headers={'Authorization': f'Bearer {token}'}, json=payload, timeout=15)
        print(f'{name}: {r.status_code}')
        if r.status_code != 404:
            print(f'  Content: {r.text[:200]}')
    except Exception as e:
        print(f'{name}: ERROR - {e}')