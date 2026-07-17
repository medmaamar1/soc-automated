import requests
import json
from unittest.mock import patch, Mock


def _mock_call():
    payload = {
        'inputs': 'Extract a JSON object with keys a and b from this: example text',
        'parameters': {'max_new_tokens': 20, 'temperature': 0}
    }

    mock_resp = Mock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = [{'generated_text': '{"a":1, "b":2}'}]

    with patch('requests.post', return_value=mock_resp):
        resp = requests.post('http://127.0.0.1:5000/generate', json=payload, timeout=30)
        print('status', resp.status_code)
        try:
            print(json.dumps(resp.json(), indent=2, ensure_ascii=False))
        except Exception:
            print('raw:', resp.text)


if __name__ == '__main__':
    _mock_call()
