# RAG Brain Tests

This directory contains pytest-based unit and integration tests for the Retrieval-Augmented Generation (RAG) system. Each test file targets a specific module or functionality:

## Files

- **test_chains.py**
  - Tests the retrieval QA pipeline using dummy retriever and LLM classes.
  - Verifies that the retrieval and answer generation logic in `chains.retrieval_qa` works as expected.

- **test_conversational.py**
  - Tests conversational retrieval, simulating multi-turn chat sessions.
  - Ensures session history is saved and loaded correctly, and that the assistant responds using retrieved documents.

- **test_llm_adapter.py**
  - Tests the Hugging Face LLM adapter for both text generation and embedding.
  - Skips tests if required environment variables (`HF_TOKEN`, `HF_MODEL`) are not set.

- **test_milvus_retriever.py**
  - Mocks Milvus vector database and SentenceTransformer to test document retrieval logic.
  - Verifies that relevant documents are returned with correct metadata.

- **run_hf_tests.py**
  - Utility script to load environment variables and run the LLM adapter tests.
  - Also demonstrates a sample LLM call for quick verification.

## Usage

To run all tests:

```bash
pytest
```

To run a specific test file:

```bash
pytest test_llm_adapter.py
```

Some tests require environment variables set in `.env` (see project root):
- `HF_TOKEN`: Hugging Face API token
- `HF_MODEL`: Model name (e.g., Qwen/Qwen2.5-7B-Instruct)
