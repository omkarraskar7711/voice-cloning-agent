import { useState, useMemo } from 'react';
import { Search } from 'lucide-react';
import Table, { TableSkeleton } from '../components/ui/Table';
import Badge from '../components/ui/Badge';
import { useCalls } from '../hooks/useCallData';
import type { Call, CallStatus } from '../types';

const STATUS_OPTIONS: { label: string; value: CallStatus | 'all' }[] = [
  { label: 'All Statuses', value: 'all' },
  { label: 'Completed',    value: 'completed' },
  { label: 'Failed',       value: 'failed' },
  { label: 'In Progress',  value: 'in-progress' },
  { label: 'Queued',       value: 'queued' },
];

function formatDuration(secs: number) {
  if (secs === 0) return '—';
  const m = Math.floor(secs / 60);
  const s = secs % 60;
  return `${m}m ${String(s).padStart(2, '0')}s`;
}

function formatTime(iso: string) {
  return new Date(iso).toLocaleString(undefined, {
    month: 'short', day: 'numeric', year: 'numeric',
    hour: '2-digit', minute: '2-digit',
  });
}

const COLUMNS = [
  { key: 'id',          header: 'Call ID',      render: (c: Call) => <span className="font-mono text-xs text-gray-500">{c.id}</span> },
  { key: 'phone',       header: 'Phone Number', render: (c: Call) => <span className="font-medium text-gray-800">{c.phoneNumber}</span> },
  { key: 'agent',       header: 'Agent',        render: (c: Call) => <span className="text-gray-700">{c.agentName}</span> },
  { key: 'status',      header: 'Status',       render: (c: Call) => <Badge status={c.status} /> },
  { key: 'duration',    header: 'Duration',     render: (c: Call) => <span className="text-gray-600">{formatDuration(c.duration)}</span> },
  { key: 'timestamp',   header: 'Timestamp',    render: (c: Call) => <span className="text-gray-500 text-xs">{formatTime(c.timestamp)}</span> },
];

export default function CallLogs() {
  const { data, loading, error } = useCalls();
  const [search, setSearch]   = useState('');
  const [status, setStatus]   = useState<CallStatus | 'all'>('all');

  const filtered = useMemo(() => {
    if (!data) return [];
    return data.filter((c) => {
      const matchSearch = search === '' ||
        c.id.toLowerCase().includes(search.toLowerCase()) ||
        c.phoneNumber.includes(search);
      const matchStatus = status === 'all' || c.status === status;
      return matchSearch && matchStatus;
    });
  }, [data, search, status]);

  return (
    <div className="space-y-5">
      {/* Filters */}
      <div className="flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
          <input
            type="text"
            placeholder="Search by phone number or call ID…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-9 pr-4 py-2.5 text-sm border border-gray-200 rounded-lg bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
          />
        </div>
        <select
          value={status}
          onChange={(e) => setStatus(e.target.value as CallStatus | 'all')}
          className="px-3 py-2.5 text-sm border border-gray-200 rounded-lg bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
        >
          {STATUS_OPTIONS.map((o) => (
            <option key={o.value} value={o.value}>{o.label}</option>
          ))}
        </select>
      </div>

      {/* Table */}
      <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
        {error && (
          <div className="bg-red-50 border-b border-red-200 text-red-700 px-5 py-3 text-sm">
            Error loading call logs: {error}
          </div>
        )}
        <div className="px-5 py-3 border-b border-gray-100 flex items-center justify-between">
          <span className="text-sm font-semibold text-gray-900">Call Logs</span>
          {!loading && (
            <span className="text-xs text-gray-400">{filtered.length} record{filtered.length !== 1 ? 's' : ''}</span>
          )}
        </div>

        {loading ? (
          <TableSkeleton rows={8} cols={6} />
        ) : (
          <Table
            columns={COLUMNS}
            data={filtered}
            keyExtractor={(c) => c.id}
            emptyMessage="No calls match your search or filter."
          />
        )}
      </div>
    </div>
  );
}
