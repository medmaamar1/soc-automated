from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from rag.brain.milvus_retriever import MilvusRetriever
from typing import List

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/milvus/items")
def get_milvus_items(collection: str = "nvd_cve", top_k: int = 20, query: str = ""):
    retriever = MilvusRetriever(collection)
    # If query is empty, just return top_k items (simulate with a blank query)
    docs = retriever.get_relevant_documents(query or "*", top_k=top_k)
    # Format for frontend
    return [
        {
            "id": d["metadata"].get("content_hash") or d["metadata"].get("cve_id") or str(i),
            "content": d["content"],
            "tags": [],
            "createdAt": None
        }
        for i, d in enumerate(docs)
    ]
