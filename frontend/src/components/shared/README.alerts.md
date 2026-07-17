# Alert Notification Components

Contains components for real-time alert notifications, filtering, and analyst actions.

**Components:**
- AlertNotificationDropdown.tsx: Dropdown UI for real-time alerts, supports filtering, acknowledgment (mark as read), and clearing alerts.
- AlertSSEListener.tsx: Listens to backend Server-Sent Events (SSE) for real-time alert streaming and updates the alert state in the UI.

Features:
- Real-time alert streaming from backend via SSE endpoint (`/api/alerts/stream`).
- Analyst can filter alerts by severity, acknowledge (mark as read), and clear alerts from the dropdown.

Used in the main dashboard layout and topbar.
