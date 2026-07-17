Mistral-7B download and local usage notes
=========================================

What this repo provides
- `download_mistral.py`: helper to download the model files from Hugging Face to `rag/llm_server/models/mistral-7b`.

Recommended workflow
1. Ensure you have sufficient disk space (20-50 GB free recommended for CPU usage).
2. Set `HUGGINGFACE_HUB_TOKEN` environment variable (if model requires auth).
3. Run the downloader (it will only proceed with `--yes`):

```bash
python rag/llm_server/download_mistral.py --out-dir rag/llm_server/models/mistral-7b --yes
```

Starting a local server
- Option A: Use Hugging Face Text-Generation-Inference (TGI) with Docker (recommended for production-like serving). See TGI docs for CPU usage.
- Option B: Use a local Transformers pipeline (very slow on CPU and memory-heavy). Example quick test after download:

```python
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
tokenizer = AutoTokenizer.from_pretrained('path/to/rag/llm_server/models/mistral-7b')
model = AutoModelForCausalLM.from_pretrained('path/to/rag/llm_server/models/mistral-7b')
gen = pipeline('text-generation', model=model, tokenizer=tokenizer)
print(gen('Extract JSON only from: example text', max_new_tokens=64))
```

Caveats
- Running Mistral-7B on CPU will be slow and may require large amounts of RAM/swap; prefer a machine with >=32 GB RAM.
- For responsive inference or multi-request serving, consider TGI or a GPU-backed environment.

If you want, I can download the model now (will take time and bandwidth). Ask me to proceed.
