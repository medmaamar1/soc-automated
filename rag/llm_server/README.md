# LLM Server (Deprecated)

This directory contains code and notes for running a local LLM server. The recommended approach is now to use the Hugging Face API, but these files remain for reference and local testing.

## Files

- **server.py**
  - FastAPI app serving a `/generate` endpoint using a local Transformers pipeline (default: google/flan-t5-small).
  - Accepts input text and generation parameters, returns generated text.

- **test_call.py**
  - Test script for the local server.
  - Mocks a POST request to `/generate` and prints the response, useful for verifying server output.

- **MISTRAL_README.md**
  - Documentation for downloading and running Mistral-7B locally.
  - Includes instructions for using `download_mistral.py`, hardware requirements, and example usage.

- **requirements.txt**
  - Python dependencies for running the local server and model downloads (FastAPI, Uvicorn, Transformers, Torch, etc.).

- **download_mistral.py**
  - Script to download Mistral-7B model weights from Hugging Face to a local directory.
  - Checks disk space, supports authentication, and requires a confirmation flag (`--yes`) to proceed.

## Usage

To run the local server:

```bash
uvicorn server:app --reload
```

To test the server:

```bash
python test_call.py
```

To download Mistral-7B weights:

```bash
python download_mistral.py --out-dir models/mistral-7b --yes
```

## Notes
- Local LLM serving is deprecated in favor of Hugging Face API integration.
- Running large models locally requires significant hardware resources (RAM, disk space).
