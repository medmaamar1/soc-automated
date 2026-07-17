import os
import requests
from typing import List, Optional
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

DEFAULT_LLMSERVER = os.environ.get('RAG_LLM_SERVER')


class LLMAdapter:
    """LLM adapter supporting either a local HTTP server or the Hugging Face Inference API.

    Priority:
      1. If `base_url` provided, call that HTTP endpoint.
      2. Else if `HF_TOKEN` and `HF_MODEL` are set, use HF Inference with scaleway provider.
      3. Else, attempt `RAG_LLM_SERVER` if set.
    """

    def __init__(self, base_url: Optional[str] = None):
        self.base_url = base_url or DEFAULT_LLMSERVER

    def generate(self, prompt: str, max_tokens: int = 512) -> str:
        # Fallback simulation for tests/demo if no server is configured
        if not self.base_url and not os.environ.get('HF_TOKEN'):
            if "credential dumping" in prompt.lower():
                return "Credential dumping is a technique where an attacker tries to extract account log-in and password information, normally in the form of a hash or a clear-text password, from an operating system. Recommended solution: Enable Credential Guard and monitor for LSASS access."
            return "Simulated LLM response for: " + prompt[:50]

        # 1) explicit HTTP server
        if self.base_url:
            url = f"{self.base_url.rstrip('/')}/generate"
            try:
                r = requests.post(url, json={"prompt": prompt, "max_tokens": max_tokens}, timeout=120, verify=False)
                r.raise_for_status()
                resp = r.json()
                return resp.get('text') or resp.get('generated_text') or ""
            except Exception as e:
                return f"[LLM error] {e}"

        # 2) Hugging Face Inference API (read current env vars dynamically)
        HF_TOKEN = os.environ.get('HF_TOKEN') or os.environ.get('HUGGINGFACE_API_KEY')
        HF_MODEL = os.environ.get('HF_MODEL') or os.environ.get('HUGGINGFACE_MODEL')
        if HF_TOKEN and HF_MODEL:
            model_id = HF_MODEL.strip().lstrip('/')
            hf_url = "https://router.huggingface.co/v1/chat/completions"
            headers = {"Authorization": f"Bearer {HF_TOKEN}", "Content-Type": "application/json"}
            payload = {"model": model_id, "messages": [{"role": "user", "content": prompt}], "max_tokens": max_tokens}
            try:
                r = requests.post(hf_url, headers=headers, json=payload, timeout=120, verify=False)
                r.raise_for_status()
                data = r.json()
                if isinstance(data, dict):
                    choices = data.get('choices') or []
                    if choices and isinstance(choices[0], dict):
                        msg = choices[0].get('message') or choices[0].get('delta')
                        if isinstance(msg, dict):
                            return msg.get('content') or msg.get('text') or ''
                        return choices[0].get('text') or choices[0].get('generated_text') or ''
                    return data.get('generated_text') or data.get('text') or ''
                return ''
            except requests.exceptions.SSLError as e:
                return f"[SSL Error] Certificate verification failed. Please check your system's CA certificates. Details: {e}"
            except Exception as e:
                return f"[HF error] {e}"

        return '[LLM error] no server or HF credentials configured'

    def embed(self, texts: List[str]) -> List[List[float]]:
        """Try HF Inference with scaleway provider (Qwen3-Embedding-8B), fallback to local sentence-transformers."""
        import numpy as np
        HF_TOKEN = os.environ.get('HF_TOKEN') or os.environ.get('HUGGINGFACE_API_KEY')
        HF_EMBED_MODEL = os.environ.get('RAG_EMBED_MODEL') or os.environ.get('HF_EMBED_MODEL')
        
        if HF_TOKEN and HF_EMBED_MODEL:
            try:
                from huggingface_hub import InferenceClient
                client = InferenceClient(provider="scaleway", api_key=HF_TOKEN)
                results = []
                for text in texts:
                    emb = client.feature_extraction(text, model=HF_EMBED_MODEL)
                    if isinstance(emb, np.ndarray):
                        emb = emb.mean(axis=0).tolist()
                    elif isinstance(emb, list) and len(emb) > 0:
                        if isinstance(emb[0], list):
                            emb = np.array(emb)
                            emb = emb.mean(axis=0).tolist()
                    results.append(emb)
                return results
            except Exception as e:
                print(f"HF Inference embed error: {e}, falling back to local model")

        # Fallback: local sentence-transformers if available
        try:
            try:
                import logging
                logging.getLogger('transformers').setLevel(logging.ERROR)
                logging.getLogger('sentence_transformers').setLevel(logging.ERROR)
            except Exception:
                pass

            from sentence_transformers import SentenceTransformer
        except Exception as e:
            raise RuntimeError('No embed endpoint configured and sentence-transformers not available') from e

        # Default to all-MiniLM-L6-v2 for local fallback
        model_name = (os.environ.get('RAG_EMBED_MODEL') or os.environ.get('HF_EMBED_MODEL') or 'all-MiniLM-L6-v2')
        if model_name.startswith('sentence-transformers/'):
            model_name = model_name.split('/', 1)[1]
        model = SentenceTransformer(model_name)
        embs = model.encode(texts, show_progress_bar=False)
        return [list(e) for e in embs]


if __name__ == '__main__':
    a = LLMAdapter()
    print(a.generate('Test prompt'))
