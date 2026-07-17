import requests
r = requests.get('http://backend:8000/api/health', timeout=5)
print(f'Status: {r.status_code}')
print(f'Body: {r.text[:200]}')