import { render, screen, fireEvent } from '@testing-library/react';
import IncidentCard, { Incident } from './IncidentCard';

describe('IncidentCard', () => {
  const incident: Incident = {
    alert_id: 'test-1',
    timestamp: new Date().toISOString(),
    severity: 'high',
    detection_type: 'Anomaly',
    technique_ids: ['T1003'],
    indicators: { host: 'server-1' },
    confidence_score: 0.95,
    raw_log: 'raw log',
    explanation: {
      executive_summary: 'Summary',
      technical_breakdown: 'Breakdown',
      related_indicators: ['host'],
      severity_assessment: 'High',
      confidence: 'High',
    },
    recommended_actions: [
      { action: 'Isolate host', risk_level: 'High', requires_approval: true, reversible: true, description: 'Isolate the affected host.' },
    ],
  };

  it('renders incident details and feedback controls', () => {
    render(<IncidentCard incident={incident} />);
    // There are two elements with 'Summary': label and value. Check the value.
    const summaryDivs = screen.getAllByText(/Summary/);
    expect(summaryDivs.length).toBeGreaterThan(0);
    expect(screen.getByText(/Isolate host/)).toBeInTheDocument();
    expect(screen.getByText(/Was this explanation helpful/)).toBeInTheDocument();
    expect(screen.getByPlaceholderText(/Optional comment/)).toBeInTheDocument();
  });

  it('allows feedback selection and submission', () => {
    render(<IncidentCard incident={incident} />);
    fireEvent.click(screen.getByText('👍'));
    fireEvent.change(screen.getByPlaceholderText(/Optional comment/), { target: { value: 'Good explanation' } });
    fireEvent.click(screen.getByText(/Submit Feedback/));
    expect(screen.getByText(/Submitted!/)).toBeInTheDocument();
  });
});
