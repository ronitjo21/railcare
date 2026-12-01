import { TrainFront } from 'lucide-react';

export default function Brand({ compact = false }: { compact?: boolean }) {
  return <span className="rail-brand"><span className="rail-brand-icon"><TrainFront aria-hidden="true" /></span>{!compact && <span><strong>railcare</strong><small>PASSENGER INTELLIGENCE</small></span>}</span>;
}
