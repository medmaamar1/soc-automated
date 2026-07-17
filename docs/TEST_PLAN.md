# Unit Test Plan: SOC Automated Platform

This document describes the unit and integration tests for all major features added to the SOC Automated platform (backend and frontend).

## Backend Features & Tests

### 1. Wazuh Integration & ML Detection
- **Test:** `test_wazuh_integration.py`
  - Verifies alert retrieval, feature extraction, ML prediction, and RAG payload generation.
- **Test:** `test_wazuh_features.py`
  - Tests all new Wazuh feature endpoints (syscheck, rootcheck, vulnerability, SCA, syscollector).
- **Test:** `test_wazuh_agent_crud.py`
  - Tests CRUD operations for Wazuh agents (create, retrieve, update group).
- **Test:** `test_fim_endpoints.py`
  - Tests FIM (File Integrity Monitoring) endpoints: get policies, request baseline.
- **Test:** `test_rag_attack_flow.py`
  - End-to-end test for RAG attack flow: POST /alert, verify explanation, remediation, and UI endpoint.

### 2. Advanced Endpoints
- **Test:** `test_wazuh_advanced.py`
  - Tests manager status, info, cluster nodes, MITRE ATT&CK info, and detailed agent inventory.

### 3. MITRE ATT&CK Integration (New)
- **Test:** `test_mitre_endpoints.py`
  - `test_mitre_stats` — Verifies MITRE statistics endpoint returns total_alerts, techniques_observed, tactics_covered
  - `test_mitre_tactics` — Verifies tactics list endpoint
  - `test_mitre_alerts` — Verifies alerts with MITRE mapping endpoint
  - `test_mitre_alerts_with_tactic` — Verifies alerts filtered by tactic

### 4. Log Explorer (New)
- **Test:** `test_logs_endpoints.py`
  - `test_get_logs` — Verifies logs retrieval with pagination
  - `test_get_logs_with_filters` — Verifies search and filter parameters
  - `test_get_logs_stats` — Verifies log statistics by source, severity, agent
  - `test_get_logs_stats_with_timerange` — Verifies time range filtering

### 5. Rule Tester (New)
- **Test:** `test_rules_endpoints.py`
  - `test_get_rules` — Verifies rule list retrieval
  - `test_get_rules_with_group` — Verifies group filtering
  - `test_get_rule_info` — Verifies rule statistics (enabled, disabled, custom)
  - `test_test_rule` — Verifies log testing against rules
  - `test_test_rule_empty_log` — Verifies empty log handling

### 6. User Management (New)
- **Test:** `test_users_endpoints.py`
  - `test_get_users` — Verifies user list retrieval
  - `test_get_users_stats` — Verifies user statistics by role
  - `test_create_user` — Verifies user creation
  - `test_update_user` — Verifies user update
  - `test_delete_user` — Verifies user deletion

### 7. Statistical Trends (New)
- **Test:** `test_stats_endpoints.py`
  - `test_get_trends_24h` — Verifies default 24h trends
  - `test_get_trends_1h` — Verifies 1 hour trends
  - `test_get_trends_7d` — Verifies 7 day trends
  - `test_get_trends_30d` — Verifies 30 day trends
  - `test_get_trends_90d` — Verifies 90 day trends
  - `test_trends_data_structure` — Verifies data structure (alerts, severities, top_rules, agent_health)

## Frontend Features & Tests

### 1. Real-Time Alert Notifications
- **Component:** `AlertNotificationDropdown.tsx`, `AlertSSEListener.tsx`
  - (Test suggestion) Add React unit tests to verify alert streaming, filtering, acknowledgment, and clearing.

### 2. Vulnerability Management
- **Component:** `VulnerabilitySummary.tsx`, `PatchDetailsModal.tsx`
  - (Test suggestion) Add React unit tests to verify modal opens, correct details are shown for each CVE.

### 3. Incident Management & Analyst Interface
- **Component:** `IncidentCard.tsx`, `IncidentListPage.tsx`
  - (Test suggestion) Add React unit tests to verify incident details, feedback controls, and feedback submission.

### 4. AI Assistant Sidebar
- **Component:** `AssistantSidebar.tsx`
  - (Test suggestion) Add React unit tests for token counting, persona switching, and settings modal

### 5. Reusable Components
- **Components:** `DataTable.tsx`, `FilterBar.tsx`, `Modal.tsx`, `Charts.tsx`
  - (Test suggestion) Add React unit tests for table sorting, pagination, chart rendering

### 6. New Feature Pages
- **Pages:** `MitreDashboard.tsx`, `LogExplorer.tsx`, `RuleTester.tsx`, `UserManagement.tsx`, `TrendCharts.tsx`
  - (Test suggestion) Add React unit tests for each feature page

## How to Run Backend Tests

### Run all tests:
```bash
cd backend
python -m pytest tests/ -v
```

### Run specific test files:
```bash
cd backend
python -m pytest tests/test_mitre_endpoints.py -v
python -m pytest tests/test_logs_endpoints.py -v
python -m pytest tests/test_rules_endpoints.py -v
python -m pytest tests/test_users_endpoints.py -v
python -m pytest tests/test_stats_endpoints.py -v
```

### Run new endpoint tests only:
```bash
cd backend
python -m pytest tests/test_mitre_endpoints.py tests/test_logs_endpoints.py tests/test_rules_endpoints.py tests/test_users_endpoints.py tests/test_stats_endpoints.py -v
```

## How to Run Frontend Tests (if implemented)

```bash
cd frontend
npm run test
```

> Note: Add .test.tsx files for new React components to enable frontend test coverage.

## Test Coverage Summary

| Feature | Test File | Tests |
|---------|-----------|-------|
| MITRE ATT&CK | test_mitre_endpoints.py | 4 |
| Log Explorer | test_logs_endpoints.py | 4 |
| Rule Tester | test_rules_endpoints.py | 5 |
| User Management | test_users_endpoints.py | 5 |
| Statistical Trends | test_stats_endpoints.py | 6 |
| **Total New Tests** | | **24** |
