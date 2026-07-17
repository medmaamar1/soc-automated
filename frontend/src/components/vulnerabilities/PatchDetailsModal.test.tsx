import { render, screen, fireEvent } from '@testing-library/react';
import PatchDetailsModal from './PatchDetailsModal';

describe('PatchDetailsModal', () => {
  const cve = { id: 'CVE-2023-34362', severity: 'Critical', score: 9.8, asset: 'web-prod-01', status: 'Fix available' };

  it('renders modal with correct details', () => {
    render(<PatchDetailsModal open={true} onClose={() => {}} cve={cve} />);
    expect(screen.getByText(/Patch Details: CVE-2023-34362/)).toBeInTheDocument();
    expect(screen.getByText(/web-prod-01/)).toBeInTheDocument();
    expect(screen.getByText(/Fix available/)).toBeInTheDocument();
    expect(screen.getByText(/MOVEit Transfer SQL injection/)).toBeInTheDocument();
  });

  it('does not render when open is false', () => {
    render(<PatchDetailsModal open={false} onClose={() => {}} cve={cve} />);
    expect(screen.queryByText(/Patch Details/)).toBeNull();
  });

  it('calls onClose when overlay is clicked', () => {
    const onClose = jest.fn();
    render(<PatchDetailsModal open={true} onClose={onClose} cve={cve} />);
    fireEvent.click(screen.getByRole('dialog').parentElement!);
    expect(onClose).toHaveBeenCalled();
  });
});
