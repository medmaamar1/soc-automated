from .llm_adapter import LLMAdapter
from .milvus_retriever import MilvusRetriever
from typing import List, Optional
import os
import json
import re
from datetime import datetime, timezone


llm = LLMAdapter()
_graph = None


def _get_graph():
    global _graph
    if _graph is None:
        try:
            from .graph_retriever import GraphRetriever
            _graph = GraphRetriever()
            _graph.driver.verify_connectivity()
        except Exception:
            _graph = False
    return _graph if _graph else None


def _extract_cve_id(text: str) -> Optional[str]:
    m = re.search(r'CVE-\d{4}-\d{4,}', text, re.IGNORECASE)
    return m.group(0).upper() if m else None


def _extract_tech_id(text: str) -> Optional[str]:
    m = re.search(r'T\d{4}(?:\.\d{3})?', text)
    return m.group(0) if m else None


def _build_graph_context(query: str) -> str:
    g = _get_graph()
    if not g:
        return ""
    parts = []
    cve_id = _extract_cve_id(query)
    tech_id = _extract_tech_id(query)

    ctx = g.enrich_query(query, cve_id=cve_id, technique_id=tech_id)
    if ctx.get("related_techniques"):
        techs = [t["id"] + " - " + (t.get("name") or "") for t in ctx["related_techniques"]]
        parts.append("Related MITRE techniques: " + "; ".join(techs[:5]))
    if ctx.get("related_cves"):
        cves = [c["id"] for c in ctx["related_cves"]]
        parts.append("Related CVEs: " + ", ".join(cves[:5]))
    if ctx.get("products"):
        parts.append("Affected products: " + ", ".join(ctx["products"][:5]))
    if ctx.get("similar_cves"):
        sim = [s["id"] + " (shared " + str(s["shared_keywords"]) + " keywords)" for s in ctx["similar_cves"]]
        parts.append("Similar CVEs: " + "; ".join(sim[:3]))
    if ctx.get("keyword_matches"):
        matches = {}
        for m in ctx["keyword_matches"]:
            label = (m.get("labels") or ["unknown"])[0]
            matches.setdefault(label, []).append(m["id"])
        for label, ids in matches.items():
            parts.append(f"Graph keyword match - {label}: {', '.join(ids[:5])}")

    return "\n\nGraph context:\n" + "\n".join(parts) if parts else ""


def answer_query(query: str, collection: str = 'mitre_attack', top_k: int = 5) -> str:
    """Retrieve relevant docs from Milvus and ask LLM to generate an explanation."""
    retriever = MilvusRetriever(collection)
    docs = retriever.get_relevant_documents(query, top_k=top_k)
    prompt_parts = [f"Query: {query}", "Retrieved documents:"]
    for i, d in enumerate(docs, 1):
        prompt_parts.append(f"[{i}] score={d['score']}: {d['content']}")

    graph_ctx = _build_graph_context(query)
    if graph_ctx:
        prompt_parts.append(graph_ctx)

    prompt_parts.append("Provide a concise explanation and recommended next steps for an analyst.")
    prompt = "\n\n".join(prompt_parts)
    answer = llm.generate(prompt)
    # Append sources at the end
    sources = "\n".join([f"[{i}] {d['content']}" for i, d in enumerate(docs, 1)])
    if sources:
        answer += f"\n\nSources used:\n{sources}"
    return answer


def retrieval_qa(query: str, collection: str = 'mitre_attack', top_k: int = 5) -> str:
    """Higher-level RetrievalQA that formats a system message and concise answer.

    - Retrieves `top_k` documents from `collection` via `MilvusRetriever`.
    - Enriches with graph context from Neo4j.
    - Builds a chat-style prompt with a system instruction and the retrieved excerpts.
    - Calls the LLM and returns the model response.
    """
    retriever = MilvusRetriever(collection)
    docs = retriever.get_relevant_documents(query, top_k=top_k)

    system = (
        "You are a helpful SOC analyst assistant. Given a security query and related "
        "documents, provide a concise, actionable answer for an analyst, and list next steps."
    )

    # Build messages for chat-style LLMAdapter (LLMAdapter will accept user-only prompts
    # but we include the system text at the top for clarity)
    prompt_lines = [f"SYSTEM: {system}", f"USER QUERY: {query}", "RETRIEVED DOCUMENTS:"]
    for i, d in enumerate(docs, 1):
        content = d.get('content') or d.get('text') or ''
        prompt_lines.append(f"[{i}] (score={d.get('score')}) {content}")

    graph_ctx = _build_graph_context(query)
    if graph_ctx:
        prompt_lines.append(graph_ctx)

    prompt_lines.append("Answer concisely and include recommended next steps for an analyst.")
    prompt = "\n\n".join(prompt_lines)
    answer = llm.generate(prompt)
    # Append sources at the end
    sources = "\n".join([f"[{i}] {d.get('content') or d.get('text') or ''}" for i, d in enumerate(docs, 1)])
    if sources:
        answer += f"\n\nSources used:\n{sources}"
    return answer


### Conversational retrieval chain with simple file-backed memory
SESSIONS_DIR = os.path.join(os.path.dirname(__file__), 'sessions')
os.makedirs(SESSIONS_DIR, exist_ok=True)


def _session_path(session_id: str) -> str:
    return os.path.join(SESSIONS_DIR, f"{session_id}.json")


def _load_history(session_id: str) -> List[dict]:
    p = _session_path(session_id)
    if not os.path.exists(p):
        return []
    try:
        with open(p, 'r', encoding='utf-8') as fh:
            return json.load(fh)
    except Exception:
        return []


def _save_history(session_id: str, history: List[dict]):
    p = _session_path(session_id)
    with open(p, 'w', encoding='utf-8') as fh:
        json.dump(history, fh, ensure_ascii=False, indent=2)


def conversational_retrieval(session_id: str, user_message: str, collection: str = 'mitre_attack', top_k: int = 5, max_history: int = 6) -> str:
    """Handle a single conversational turn.

    - Loads session history from `rag/brain/sessions/{session_id}.json`.
    - Appends the user's message, retrieves docs, and calls the LLM.
    - Saves assistant response to history and returns it.
    """
    # load history
    history = _load_history(session_id)

    # append user message
    history.append({
        'role': 'user',
        'content': user_message,
        'ts': datetime.now(timezone.utc).isoformat(),
    })

    # retrieve relevant docs
    retriever = MilvusRetriever(collection)
    docs = retriever.get_relevant_documents(user_message, top_k=top_k)

    # Build compact context from last N turns
    recent = history[-max_history:]
    system = "You are an assistant for SOC analysts. Be concise and actionable."

    prompt_parts = [f"SYSTEM: {system}", f"SESSION_ID: {session_id}", "HISTORY:"]
    for msg in recent:
        prompt_parts.append(f"{msg['role'].upper()}: {msg['content']}")

    prompt_parts.append("RETRIEVED DOCUMENTS:")
    for i, d in enumerate(docs, 1):
        content = d.get('content') or d.get('text') or ''
        prompt_parts.append(f"[{i}] (score={d.get('score')}) {content}")

    graph_ctx = _build_graph_context(user_message)
    if graph_ctx:
        prompt_parts.append(graph_ctx)

    prompt_parts.append("Assistant, provide a concise, actionable reply to the user message, referencing retrieved documents if useful.")
    prompt = "\n\n".join(prompt_parts)

    # call LLM
    resp = llm.generate(prompt)
    # Append sources at the end
    sources = "\n".join([f"[{i}] {d.get('content') or d.get('text') or ''}" for i, d in enumerate(docs, 1)])
    if sources:
        resp += f"\n\nSources used:\n{sources}"

    # append assistant reply and persist
    history.append({'role': 'assistant', 'content': resp, 'ts': datetime.now(timezone.utc).isoformat()})
    # trim history to reasonable length
    history = history[-(max_history * 2):]
    _save_history(session_id, history)

    return resp


if __name__ == '__main__':
    resp = answer_query('credential dumping')
    print(resp)
