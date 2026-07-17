
import { render, screen, fireEvent } from '@testing-library/react';
import AlertNotificationDropdown from './AlertNotificationDropdown';

describe('AlertNotificationDropdown', () => {
  function openDropdown() {
    fireEvent.click(screen.getByRole('button', { name: /notifications/i }));
  }

  it('renders alerts and allows filtering', () => {
    const alerts = [
      { id: '1', message: 'Critical alert', severity: 'critical', timestamp: new Date().toISOString() },
      { id: '2', message: 'Low alert', severity: 'low', timestamp: new Date().toISOString() },
    ];
    render(<AlertNotificationDropdown alerts={alerts} onAcknowledge={() => {}} onClear={() => {}} />);
    openDropdown();
    expect(screen.getByText('Critical alert')).toBeInTheDocument();
    expect(screen.getByText('Low alert')).toBeInTheDocument();
    // Simulate filter
    const severitySelect = screen.getByLabelText(/severity/i);
    fireEvent.change(severitySelect, { target: { value: 'critical' } });
    expect(screen.getByText('Critical alert')).toBeInTheDocument();
  });

  it('calls onAcknowledge when marking as read', () => {
    const alerts = [
      { id: '1', message: 'Critical alert', severity: 'critical', timestamp: new Date().toISOString() },
    ];
    const onAcknowledge = jest.fn();
    render(<AlertNotificationDropdown alerts={alerts} onAcknowledge={onAcknowledge} onClear={() => {}} />);
    openDropdown();
    // Find the acknowledge button (✓)
    const ackBtn = screen.getByTitle('Mark as read');
    fireEvent.click(ackBtn);
    expect(onAcknowledge).toHaveBeenCalledWith('1');
  });

  it('calls onClear when clearing alerts', () => {
    const alerts = [
      { id: '1', message: 'Critical alert', severity: 'critical', timestamp: new Date().toISOString() },
    ];
    const onClear = jest.fn();
    render(<AlertNotificationDropdown alerts={alerts} onAcknowledge={() => {}} onClear={onClear} />);
    openDropdown();
    // Find the clear button (✕)
    const clearBtn = screen.getByTitle('Remove alert');
    fireEvent.click(clearBtn);
    expect(onClear).toHaveBeenCalledWith('1');
  });
});
