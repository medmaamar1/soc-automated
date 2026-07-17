# Backend Test Suite Documentation

## Overview
This directory contains automated tests for the backend security pipeline, including Wazuh integration, Machine Learning detection, RAG (Retrieval-Augmented Generation) explanations, MITRE ATT&CK mapping, Log Explorer, Rule Tester, User Management, and Statistical Trends.

## Test Files

### Core Integration Tests
- `test_wazuh_integration.py`: Verifies end-to-end flow from Wazuh alert ingestion to ML-based detection. Includes mock fallback for disconnected environments.
- `test_rag_attack_flow.py`: Simulates a high-severity attack, triggers the RAG pipeline, and checks for proper AI explanation and mitigation advice.
- `test_wazuh_advanced.py`: Tests manager status, info, cluster nodes, MITRE ATT&CK info, and detailed agent inventory.
- `test_wazuh_features.py`: Tests all new Wazuh feature endpoints (syscheck, rootcheck, vulnerability, SCA, syscollector).
- `test_wazuh_agent_crud.py`: Tests CRUD operations for Wazuh agents (create, retrieve, update group).
- `test_fim_endpoints.py`: Tests FIM (File Integrity Monitoring) endpoints: get policies, request baseline.
- `test_incident_endpoints.py`: Tests incident management endpoints.
- `test_incident_feedback.py`: Tests incident feedback mechanism.
- `test_audit_log.py`: Tests audit logging functionality.

### New Feature Tests (v2.0)
- `test_mitre_endpoints.py`: Tests MITRE ATT&CK endpoints (stats, tactics, alerts with filtering)
- `test_logs_endpoints.py`: Tests Log Explorer endpoints (logs retrieval, filtering, statistics)
- `test_rules_endpoints.py`: Tests Rule Tester endpoints (rule list, info, log testing)
- `test_users_endpoints.py`: Tests User Management endpoints (CRUD operations, statistics)
- `test_stats_endpoints.py`: Tests Statistical Trends endpoints (time range filtering, data structure)

## Usage

### Run all tests
```bash
cd backend
python -m pytest tests/ -v
```

### Run specific test categories

**Wazuh Integration:**
```bash
python -m pytest tests/test_wazuh_integration.py tests/test_wazuh_features.py tests/test_wazuh_agent_crud.py -v
```

**RAG & AI:**
```bash
python -m pytest tests/test_rag_attack_flow.py -v
```

**MITRE ATT&CK:**
```bash
python -m pytest tests/test_mitre_endpoints.py -v
```

**Log Explorer:**
```bash
python -m pytest tests/test_logs_endpoints.py -v
```

**Rule Tester:**
```bash
python -m pytest tests/test_rules_endpoints.py -v
```

**User Management:**
```bash
python -m pytest tests/test_users_endpoints.py -v
```

**Statistical Trends:**
```bash
python -m pytest tests/test_stats_endpoints.py -v
```

**New Features (all):**
```bash
python -m pytest tests/test_mitre_endpoints.py tests/test_logs_endpoints.py tests/test_rules_endpoints.py tests/test_users_endpoints.py tests/test_stats_endpoints.py -v
```

### Run individual test files
```bash
python backend/tests/test_mitre_endpoints.py
python backend/tests/test_logs_endpoints.py
python backend/tests/test_rules_endpoints.py
python backend/tests/test_users_endpoints.py
python backend/tests/test_stats_endpoints.py
```

## Key Features
- **Mock Fallback**: Tests work even if Wazuh Manager is offline.
- **Heuristic Override**: Ensures clear attacks are always detected for demo reliability.
- **RAG Integration**: Validates that AI explanations and mitigations are generated for critical alerts.
- **Comprehensive Coverage**: 24+ tests covering all new feature endpoints.

## Best Practices
- Keep test scripts in this folder for clarity and maintainability.
- Update tests when new detection logic or features are added.
- Use descriptive print statements and assertions for easy debugging.
- All new endpoint tests use FastAPI TestClient for easy API testing.

## Test Coverage Summary

| Feature | Test File | Test Count |
|---------|-----------|-------------|
| Wazuh Integration | test_wazuh_integration.py | ~5 |
| Wazuh Features | test_wazuh_features.py | ~8 |
| Wazuh Agent CRUD | test_wazuh_agent_crud.py | ~4 |
| FIM Endpoints | test_fim_endpoints.py | ~2 |
| RAG Attack Flow | test_rag_attack_flow.py | ~3 |
| Wazuh Advanced | test_wazuh_advanced.py | ~4 |
| MITRE ATT&CK | test_mitre_endpoints.py | 4 |
| Log Explorer | test_logs_endpoints.py | 4 |
| Rule Tester | test_rules_endpoints.py | 5 |
| User Management | test_users_endpoints.py | 5 |
| Statistical Trends | test_stats_endpoints.py | 6 |

## Contact
For questions or improvements, contact the backend development team.
