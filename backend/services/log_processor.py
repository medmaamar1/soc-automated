"""
log_processor.py
-----------------
Translates raw Wazuh alert JSON into the 20-feature numerical vector expected
by the Random Forest anomaly-detection model trained on the MachineLearningCVE
dataset.

Because Wazuh host-based alerts typically do not carry raw network-flow metrics
(Netflow / IPFIX), this module uses a **keyword-to-feature heuristic** that maps
known attack signatures in the log text to synthetic flow-like values that push
the RF model into the malicious region of its decision boundary.

Three-tier detection logic
~~~~~~~~~~~~~~~~~~~~~~~~~~
1. Heuristic override    – clear signatures (brute-force, SQL injection, RCE …)
                           are flagged immediately without consulting the model.
2. RF model prediction   – synthesised features are fed to the trained classifier.
3. Severity fallback     – if the model is unavailable and no keyword matches,
                           alerts with Wazuh level >= 12 are still flagged.

Environment Variables:
  ML_MODEL_PATH   Absolute or relative path to rf_model.pkl.
                  Defaults to the path inside the Docker container
                  (anomaly_detection_model/data/training/rf_model.pkl).
"""

import os
import numpy as np
import joblib


class LogProcessor:
    """Extracts ML features from Wazuh alerts and performs malicious-activity prediction."""

    # --------------------------------------------------------------------------
    # Feature names match the training dataset column order exactly.
    # Do not reorder — the RF model is position-sensitive.
    # --------------------------------------------------------------------------
    FEATURE_NAMES = [
        "Destination Port",          "Flow Duration",
        "Total Fwd Packets",          "Total Backward Packets",
        "Total Length of Fwd Packets","Total Length of Bwd Packets",
        "Fwd Packet Length Max",      "Fwd Packet Length Min",
        "Fwd Packet Length Mean",     "Fwd Packet Length Std",
        "Bwd Packet Length Max",      "Bwd Packet Length Min",
        "Bwd Packet Length Mean",     "Bwd Packet Length Std",
        "Flow Bytes/s",               "Flow Packets/s",
        "Flow IAT Mean",              "Flow IAT Std",
        "Flow IAT Max",               "Flow IAT Min",
    ]

    # Heuristic profiles: map known attack keywords → (feature_index, value)
    # Index reference: 0=DstPort, 1=FlowDur, 2=FwdPkts, 3=BwdPkts,
    #                  4=FwdLen,  14=Bytes/s, 15=Pkts/s
    _ATTACK_PROFILES: dict[str, dict[int, float]] = {
        "brute force":       {0: 22,   1: 999_999, 2: 500, 3: 500, 4: 5_000, 14: 1e6, 15: 1_000},
        "brute-force":       {0: 22,   1: 999_999, 2: 500, 3: 500, 4: 5_000, 14: 1e6, 15: 1_000},
        "failed password":   {0: 22,   1: 500_000, 2: 200, 3: 200, 4: 2_000},
        "sql injection":     {0: 80,   1: 50_000,  2: 20,  3: 10,  4: 8_000},
        "sqli":              {0: 80,   1: 50_000,  2: 20,  3: 10,  4: 8_000},
        "xss":               {0: 80,   1: 30_000,  2: 15,  3: 8,   4: 4_000},
        "remote code exec":  {0: 443,  1: 200_000, 2: 30,  3: 20,  4: 10_000},
        "command injection": {0: 443,  1: 200_000, 2: 30,  3: 20,  4: 10_000},
        "port scan":         {0: 0,    1: 10_000,  2: 1,   3: 0,   15: 10_000},
        "ddos":              {0: 80,   1: 1_000,   2: 5000,3: 5000,14: 1e8,  15: 50_000},
        "malware":           {0: 4444, 1: 300_000, 2: 50,  3: 30,  4: 3_000},
        "ransomware":        {0: 445,  1: 600_000, 2: 300, 3: 300, 4: 50_000},
        "privilege escalat": {0: 0,    1: 120_000, 2: 10,  3: 5,   4: 500},
        "lateral movement":  {0: 445,  1: 400_000, 2: 100, 3: 80,  4: 20_000},
        "exfiltrat":         {0: 443,  1: 900_000, 2: 200, 3: 100, 4: 100_000},
    }

    def __init__(self, feature_names: list[str] | None = None):
        self.feature_names = feature_names or self.FEATURE_NAMES
        self.model_path    = os.environ.get(
            "ML_MODEL_PATH",
            os.path.join(
                os.path.dirname(__file__),           # backend/services/
                "..", "..",                           # project root
                "anomaly_detection_model", "data",
                "training", "rf_model.pkl",
            ),
        )
        self.model = self._load_model()

    # ------------------------------------------------------------------
    # Model loading
    # ------------------------------------------------------------------

    def _load_model(self):
        """
        Load the Random Forest pickle from disk.
        Returns None (graceful degradation) if the file is missing or corrupt.
        """
        path = os.path.normpath(self.model_path)
        if os.path.exists(path):
            try:
                mdl = joblib.load(path)
                print(f"[LogProcessor] Model loaded from {path}")
                return mdl
            except Exception as exc:
                print(f"[LogProcessor] Model load error: {exc}")
        else:
            print(f"[LogProcessor] Model not found at {path} — heuristic-only mode.")
        return None

    # ------------------------------------------------------------------
    # Feature extraction
    # ------------------------------------------------------------------

    def extract_features_from_wazuh(self, alert_json: dict) -> list[float]:
        """
        Map a Wazuh alert dict to the 20-dimensional feature vector.

        Strategy:
          1. Check `full_log` text against known attack keyword profiles.
          2. If a profile matches, inject its synthetic flow values.
          3. Scale `Flow Duration` (idx 1) using the Wazuh rule severity level
             so that higher-level rules produce proportionally larger anomaly
             signals even without a keyword match.
          4. Return a plain Python list of floats in FEATURE_NAMES order.
        """
        full_log    = alert_json.get("full_log", "").lower()
        description = alert_json.get("rule", {}).get("description", "").lower()
        combined    = full_log + " " + description
        rule_level  = int(alert_json.get("rule", {}).get("level", 1))

        features = np.zeros(len(self.feature_names))

        # Apply the first matching attack profile
        matched = False
        for keyword, profile in self._ATTACK_PROFILES.items():
            if keyword in combined:
                for idx, val in profile.items():
                    features[idx] = val
                matched = True
                break

        # Always scale feature[1] (Flow Duration) by severity so the
        # rule level contributes to the anomaly score.
        if not matched:
            # No keyword hit: use severity-only signal
            features[1] = rule_level * 1_000
        else:
            # Augment keyword-based value with severity bonus
            features[1] = max(features[1], rule_level * 5_000)

        return features.tolist()

    # ------------------------------------------------------------------
    # Prediction
    # ------------------------------------------------------------------

    def predict_malicious(self, features: list[float]) -> bool:
        """
        Three-tier classification:

        Tier 1 – Heuristic override:
          If the feature vector carries values injected by a known attack
          profile (Flow Duration >= 500,000 or FwdLen >= 5,000), classify
          immediately as malicious without consulting the model.

        Tier 2 – RF model inference:
          If a model is available, reshape the feature vector and call
          model.predict().  Label==1 is treated as malicious.

        Tier 3 – Severity fallback:
          When the model is unavailable and no heuristic matches, any
          Wazuh alert that produced Flow Duration >= 12,000 (rule level
          >= 12 after the severity scaling) is also flagged.

        Returns:
            True  – malicious
            False – benign / unknown
        """
        # Tier 1: heuristic override
        if features[1] >= 500_000 or features[4] >= 5_000:
            return True

        # Tier 2: model
        if self.model is not None:
            try:
                expected = getattr(self.model, "n_features_in_", len(features))
                arr = np.array(features, dtype=float)
                if len(arr) < expected:
                    arr = np.pad(arr, (0, expected - len(arr)), mode='constant')
                arr = arr.reshape(1, -1)
                pred = self.model.predict(arr)[0]
                return bool(pred == 1)
            except Exception as exc:
                print(f"[LogProcessor] Prediction error: {exc}")

        # Tier 3: severity fallback (level >= 12 → feature[1] >= 12,000)
        return features[1] >= 12_000

    # ------------------------------------------------------------------
    # RAG payload helpers
    # ------------------------------------------------------------------

    def build_rag_payload(self, alert_json: dict, is_malicious: bool) -> dict:
        """
        Build the JSON payload forwarded to the RAG webhook.

        The payload follows the schema expected by the RAG brain's
        /alert endpoint, enriched with MITRE technique IDs when
        available in the Wazuh rule metadata.
        """
        return {
            "alert_id":      alert_json.get("id", "N/A"),
            "summary":       alert_json.get("rule", {}).get("description", "Unknown Alert"),
            "query":         alert_json.get("rule", {}).get("description", "security alert"),
            "technique_ids": self._mitre_techniques(alert_json),
            "severity":      alert_json.get("rule", {}).get("level", 0),
            "agent":         alert_json.get("agent", {}).get("name", "unknown"),
            "ai_detected":   is_malicious,
        }

    def _mitre_techniques(self, alert_json: dict) -> list[str]:
        """Extract MITRE ATT&CK technique IDs from Wazuh rule metadata."""
        mitre = alert_json.get("rule", {}).get("mitre", {})
        if isinstance(mitre, dict):
            return mitre.get("id", [])
        return []
