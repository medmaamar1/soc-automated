LangChain-style RAG brain for SOC

Components:
- `llm_adapter.py` — HTTP LLM wrapper (configurable server URL via `RAG_LLM_SERVER`).
- `milvus_retriever.py` — simple retriever using `pymilvus` and `sentence-transformers`.
- `chains.py` — minimal retrieval+generation chain.
- `webhook_consumer.py` — FastAPI webhook receiver for alerts.

Usage:
1. Start Milvus and your LLM HTTP server.
2. Run `python rag/brain/webhook_consumer.py` and POST alerts to `/alert`.
