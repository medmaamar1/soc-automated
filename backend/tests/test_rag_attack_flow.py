"""
test_rag_attack_flow.py
-----------------------
End-to-end test for the RAG auto-trigger attack flow.

Pipeline under test:
  1. POST /alert    → RAG brain receives a structured attack payload
  2. Verify RAG returns an explanation that mentions the attack and a remediation.
  3. (Optional) POST /api/brain  → UI-facing endpoint returns the same content.

Prerequisites:
  - RAG brain server running on localhost:8503
  - Frontend dev server running on localhost:3000  (step 3 only)

Usage:
  cd "Soc Automated/backend"
  python tests/test_rag_attack_flow.py
"""

import os
import sys
import requests

# ---------------------------------------------------------------------------
# Config — honours RAG_BRAIN_URL env var if set
# ---------------------------------------------------------------------------
RAG_URL  = os.getenv("RAG_BRAIN_URL", "http://localhost:8503")
UI_URL   = os.getenv("FRONTEND_URL",  "http://localhost:3000")

PASS = "\033[92m✅ PASS\033[0m"
FAIL = "\033[91m❌ FAIL\033[0m"


def _check(condition: bool, message: str) -> bool:
    print(f"    {'  ' + PASS if condition else '  ' + FAIL}  {message}")
    return condition


# ---------------------------------------------------------------------------
# Test steps
# ---------------------------------------------------------------------------

def test_rag_webhook():
    """POST a credential-dumping alert to the RAG webhook."""
    print("\n[1] Sending attack alert to RAG webhook …")
    payload = {
        "alert_id":      "test-attack-001",
        "summary":       "Suspicious credential dumping detected",
        "technique_ids": ["T1003"],
        "query":         "credential dumping",
        "severity":      "high",
        "ai_detected":   True,
    }
    try:
        resp = requests.post(f"{RAG_URL}/alert", json=payload, timeout=15)
    except requests.exceptions.ConnectionError:
        print(f"    {FAIL}  Cannot connect to RAG brain at {RAG_URL}. Is the server running?")
        sys.exit(1)

    _check(resp.status_code == 200, f"HTTP {resp.status_code} from /alert")
    result = resp.json()
    reply  = result.get("response", "")
    print(f"\n[2] RAG response (preview): {reply[:200]} …")

    _check("credential dumping" in reply.lower(), "RAG explanation mentions 'credential dumping'")
    _check(
        any(w in reply.lower() for w in ["mitigate", "solution", "next steps", "recommend", "remediat"]),
        "RAG proposes a remediation or next step",
    )
    return result


def test_ui_brain_endpoint():
    """POST a chat message to the frontend-facing /api/brain proxy."""
    print("\n[3] Testing UI /api/brain endpoint …")
    body = {
        "message":   "Explain credential dumping attack",
        "sessionId": "test-session",
    }
    try:
        ui_resp = requests.post(f"{UI_URL}/api/brain", json=body, timeout=15)
    except requests.exceptions.ConnectionError:
        print(f"    ⚠️  SKIP  Cannot connect to frontend at {UI_URL}. Start the dev server to run this step.")
        return

    _check(ui_resp.status_code == 200, f"HTTP {ui_resp.status_code} from /api/brain")
    ui_result = ui_resp.json()
    print(f"    UI reply preview: {str(ui_result)[:200]} …")


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------

def main():
    print("=" * 60)
    print("  RAG Attack Flow Test Suite")
    print("=" * 60)

    test_rag_webhook()
    test_ui_brain_endpoint()

    print("\n" + "=" * 60)
    print("  All steps completed.")
    print("=" * 60)


if __name__ == "__main__":
    main()
