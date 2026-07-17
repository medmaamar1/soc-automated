import requests

auth = ('wazuh-wui', 'MyS3cr37P450r.*-')

tests = [
    ('Backend /alerts', 'http://backend:8000/alerts'),
    ('Backend /agents', 'http://backend:8000/agents'),
    ('Backend /events', 'http://backend:8000/events'),
    ('RAG /brain/chat', 'http://rag_brain:8501/brain/chat'),
    ('RAG /milvus/search', 'http://rag_brain:8501/milvus/search'),
    ('Frontend /api/milvus', 'http://frontend:3000/api/milvus'),
    ('Frontend /api/brain', 'http://frontend:3000/api/brain'),
]

for name, url in tests:
    try:
        if 'RAG' in name or 'milvus' in name:
            r = requests.get(url, timeout=5)
        elif 'Frontend' in name or 'backend' in name:
            r = requests.get(url, timeout=5)
        else:
            r = requests.get(url, auth=auth, timeout=5)
        
        has_data = r.status_code == 200 and r.text and len(r.text) > 10 and 'error' not in r.text[:50].lower()
        print(f'{name}: has_data={has_data}, status={r.status_code}')
        if has_data:
            sample = r.text[:150].replace('\\n', ' ')
            print(f'  Sample: {sample}...')
    except Exception as e:
        print(f'{name}: ERROR - {e}')