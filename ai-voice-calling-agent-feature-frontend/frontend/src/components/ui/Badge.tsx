import type { CallStatus, AgentStatus } from '../../types';

type Status = CallStatus | AgentStatus;

const MAP: Record<Status, { label: string; className: string }> = {
  completed:   { label: 'Completed',   className: 'bg-emerald-100 text-emerald-700' },
  failed:      { label: 'Failed',      className: 'bg-red-100 text-red-700' },
  'in-progress': { label: 'In Progress', className: 'bg-blue-100 text-blue-700' },
  queued:      { label: 'Queued',      className: 'bg-yellow-100 text-yellow-700' },
  online:      { label: 'Online',      className: 'bg-emerald-100 text-emerald-700' },
  offline:     { label: 'Offline',     className: 'bg-gray-100 text-gray-600' },
  busy:        { label: 'Busy',        className: 'bg-orange-100 text-orange-700' },
};

interface BadgeProps {
  status: Status;
}

export default function Badge({ status }: BadgeProps) {
  const { label, className } = MAP[status] ?? { label: status, className: 'bg-gray-100 text-gray-600' };
  return (
    <span className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-medium ${className}`}>
      <span className="w-1.5 h-1.5 rounded-full bg-current opacity-80" />
      {label}
    </span>
  );
}
