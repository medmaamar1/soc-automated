import os
import sys
from fastapi import FastAPI, Request
from pydantic import BaseModel
import uvicorn

proj_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
if proj_root not in sys.path:
    sys.path.insert(0, proj_root)

from rag.brain.chains import answer_query
from rag.brain.milvus_retriever import MilvusRetriever

APP_PORT = int(os.environ.get('RAG_BRAIN_PORT', 8501))

app = FastAPI()


class QueryRequest(BaseModel):
    query: str
    max_tokens: int = 512


@app.get('/health')
async def health_check():
    return {'status': 'healthy', 'service': 'rag_brain'}


@app.post('/query')
async def query(request: QueryRequest):
    try:
        resp = answer_query(request.query, max_tokens=request.max_tokens)
        return {'response': resp}
    except Exception as e:
        return {'error': str(e), 'response': f'Error: {e}'}


@app.post('/alert')
async def receive_alert(request: Request):
    try:
        payload = await request.json()
        summary = payload.get('summary') or payload.get('alert_id') or 'alert'
        techs = payload.get('technique_ids')
        if isinstance(techs, list):
            query = payload.get('query') or ' '.join(techs) or summary
        else:
            query = payload.get('query') or summary
            
        resp = answer_query(query)
        return {'alert_id': payload.get('alert_id'), 'response': resp}
    except Exception as e:
        return {'error': str(e), 'response': f'Error in RAG: {e}'}


def run():
    uvicorn.run(app, host='0.0.0.0', port=APP_PORT)


@app.get('/milvus/items')
def get_milvus_items(collection: str = "nvd_cve", top_k: int = 20, query: str = ""):
    try:
        retriever = MilvusRetriever(collection)
        docs = retriever.get_relevant_documents(query or "*", top_k=top_k)
        return [
            {
                "id": d["metadata"].get("content_hash") or d["metadata"].get("cve_id") or str(i),
                "content": d["content"],
                "tags": [],
                "createdAt": None
            }
            for i, d in enumerate(docs)
        ]
    except Exception as e:
        return {"error": str(e)}


if __name__ == '__main__':
    run()
