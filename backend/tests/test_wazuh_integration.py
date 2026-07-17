"""
test_wazuh_integration.py
--------------------------
End-to-end integration test for the Wazuh → ML detection pipeline.

Tests:
  1. WazuhClient authenticates and retrieves alerts (or falls back to mock data).
  2. LogProcessor maps each alert to the 20-feature vector.
  3. ML prediction produces a boolean result for every alert.
  4. Brute-force attack pattern is correctly classified as Malicious.
  5. `build_rag_payload` produces a valid RAG-ready dict for high-severity alerts.

Usage:
  cd "Soc Automated/backend"
  python tests/test_wazuh_integration.py
"""

import sys
import os

# ---------------------------------------------------------------------------
# Path setup — allows importing from backend/ without installing it as a package
# ---------------------------------------------------------------------------
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), "..", "..", ".env"))

from integrations.wazuh_client import WazuhClient
from services.log_processor import LogProcessor


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

PASS = "\033[92m✅ PASS\033[0m"
FAIL = "\033[91m❌ FAIL\033[0m"
WARN = "\033[93m⚠️  WARN\033[0m"


def _check(condition: bool, message: str) -> bool:
    print(f"  {'  ' + PASS if condition else '  ' + FAIL}  {message}")
    return condition


# ---------------------------------------------------------------------------
# Test cases
# ---------------------------------------------------------------------------

def test_alert_retrieval(client: WazuhClient) -> list[dict]:
    print("\n[1] Alert retrieval")
    alerts = client.get_alerts(limit=10, time_range="24h")
    _check(len(alerts) > 0, f"Received {len(alerts)} alert(s)")
    return alerts


def test_feature_extraction(processor: LogProcessor, alerts: list[dict]):
    print("\n[2] Feature extraction")
    for alert in alerts:
        features = processor.extract_features_from_wazuh(alert)
        _check(
            len(features) == 20,
            f"Alert {alert.get('id')} → {len(features)} features",
        )
        _check(
            any(f != 0.0 for f in features),
            f"Alert {alert.get('id')} has non-zero features",
        )


def test_ml_prediction(processor: LogProcessor, alerts: list[dict]):
    print("\n[3] ML prediction")
    for alert in alerts:
        features   = processor.extract_features_from_wazuh(alert)
        prediction = processor.predict_malicious(features)
        level      = alert.get("rule", {}).get("level", 0)
        desc       = alert.get("rule", {}).get("description", "")
        label      = "Malicious" if prediction else "Benign"
        print(f"      Level {level:>2}  [{label:<9}]  {desc}")


def test_brute_force_detection(processor: LogProcessor):
    print("\n[4] Brute-force attack detection")
    mock_bf = {
        "id": "test-bf-001",
        "rule": {"level": 15, "description": "SSH Brute Force", "id": "1003"},
        "agent": {"id": "001", "name": "test-agent", "ip": "10.0.0.1"},
        "full_log": "Brute force attack detected on SSH service from 99.88.77.66",
    }
    features   = processor.extract_features_from_wazuh(mock_bf)
    prediction = processor.predict_malicious(features)
    _check(prediction is True, "Brute-force alert → Malicious")


def test_rag_payload(processor: LogProcessor):
    print("\n[5] RAG payload structure")
    mock_alert = {
        "id": "test-rag-001",
        "rule": {
            "level": 13,
            "description": "Credential dumping detected",
            "mitre": {"id": ["T1003"], "tactic": ["Credential Access"]},
        },
        "agent": {"id": "002", "name": "prod-db", "ip": "192.168.1.5"},
        "full_log": "mimikatz detected on system",
    }
    payload = processor.build_rag_payload(mock_alert, is_malicious=True)
    required_keys = {"alert_id", "summary", "query", "technique_ids", "severity", "agent", "ai_detected"}
    _check(required_keys.issubset(payload.keys()), f"Payload contains all required keys: {required_keys}")
    _check(payload["ai_detected"] is True, "ai_detected flag is True for malicious alert")
    _check("T1003" in payload["technique_ids"], "MITRE T1003 extracted from rule metadata")


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------

def main():
    print("=" * 60)
    print("  Wazuh Integration Test Suite")
    print("=" * 60)

    client    = WazuhClient()
    processor = LogProcessor()

    alerts = test_alert_retrieval(client)
    if not alerts:
        print(f"\n{FAIL}  No alerts returned — aborting remaining tests.")
        sys.exit(1)

    test_feature_extraction(processor, alerts)
    test_ml_prediction(processor, alerts)
    test_brute_force_detection(processor)
    test_rag_payload(processor)

    print("\n" + "=" * 60)
    print("  All tests completed.")
    print("=" * 60)


if __name__ == "__main__":
    main()

