import { useEffect } from 'react';
import { AlertNotification } from '../shared/AlertNotificationDropdown';

export default function AlertSSEListener({ onAlert }: { onAlert: (alert: AlertNotification) => void }) {
  useEffect(() => {
    const eventSource = new EventSource(`/api/wazuh/alerts/stream`);
    eventSource.onmessage = (event) => {
      try {
        const alert = JSON.parse(event.data);
        onAlert(alert);
      } catch {
        // ignore parse errors
      }
    };
    eventSource.onerror = () => {
      eventSource.close();
    };
    return () => eventSource.close();
  }, [onAlert]);
  return null;
}
