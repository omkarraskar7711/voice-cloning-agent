import { useState, useEffect, useCallback } from 'react';
import { Phone, User, FileText, RefreshCw, X, AlertTriangle } from 'lucide-react';
import { useActiveCalls } from '../hooks/useCallData';
import type { Call } from '../types';

function useTick(interval = 1000) {
  const [tick, setTick] = useState(0);
  useEffect(() => {
    const id = setInterval(() => setTick((t) => t + 1), interval);
    return () => clearInterval(id);
  }, [interval]);
  return tick;
}

function formatLiveDuration(baseSecs: number, tick: number) {
  const total = baseSecs + tick;
  const h = Math.floor(total / 3600);
  const m = Math.floor((total % 3600) / 60);
  const s = total % 60;
  if (h > 0) return `${h}:${String(m).padStart(2,'0')}:${String(s).padStart(2,'0')}`;
  return `${String(m).padStart(2,'0')}:${String(s).padStart(2,'0')}`;
}

interface DetailPanelProps {
  call: Call;
  tick: number;
  onClose: () => void;
}

function DetailPanel({ call, tick, onClose }: DetailPanelProps) {
  return (
    <div className="bg-white rounded-xl border border-gray-200 shadow-sm h-full flex flex-col">
      <div className="flex items-center justify-between px-5 py-4 border-b border-gray-100">
        <h3 className="font-semibold text-gray-900 text-sm">Call Details</h3>
        <button onClick={onClose} className="text-gray-400 hover:text-gray-600 p-1 rounded" aria-label="Close panel">
          <X size={16} />
        </button>
      </div>
      <div className="p-5 space-y-5 overflow-y-auto flex-1">
        {/* Call info */}
        <div className="space-y-2">
          <div className="flex items-center gap-2 text-sm">
            <Phone size={14} className="text-indigo-500 flex-shrink-0" />
            <span className="text-gray-500 w-24">Number</span>
            <span className="font-medium text-gray-800">{call.phoneNumber}</span>
          </div>
          <div className="flex items-center gap-2 text-sm">
            <User size={14} className="text-indigo-500 flex-shrink-0" />
            <span className="text-gray-500 w-24">Agent</span>
            <span className="font-medium text-gray-800">{call.agentName}</span>
          </div>
          <div className="flex items-center gap-2 text-sm">
            <RefreshCw size={14} className="text-indigo-500 flex-shrink-0 animate-spin" />
            <span className="text-gray-500 w-24">Duration</span>
            <span className="font-mono font-bold text-indigo-600">
              {formatLiveDuration(call.duration, tick)}
            </span>
          </div>
          <div className="flex items-center gap-2 text-sm">
            <span className="w-4 h-4 flex-shrink-0" />
            <span className="text-gray-500 w-24">Call ID</span>
            <span className="font-mono text-xs text-gray-400">{call.id}</span>
          </div>
        </div>

        {/* Notes */}
        {call.notes && (
          <div>
            <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-1.5">Notes</p>
            <p className="text-sm text-gray-700 bg-gray-50 rounded-lg p-3">{call.notes}</p>
          </div>
        )}

        {/* Transcript */}
        <div>
          <div className="flex items-center gap-1.5 mb-1.5">
            <FileText size={13} className="text-gray-400" />
            <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider">Transcript</p>
          </div>
          <div className="text-xs text-gray-400 italic bg-gray-50 rounded-lg p-3 border border-dashed border-gray-200">
            {call.transcriptPlaceholder ?? '[Transcript will appear here once backend is connected]'}
          </div>
        </div>
      </div>
    </div>
  );
}

export default function LiveMonitor() {
  const { data, loading, error } = useActiveCalls();
  const [selected, setSelected] = useState<Call | null>(null);
  const [countdown, setCountdown] = useState(5);
  const tick = useTick(1000);

  // Simulate refresh countdown
  useEffect(() => {
    const id = setInterval(() => {
      setCountdown((c) => (c <= 1 ? 5 : c - 1));
    }, 1000);
    return () => clearInterval(id);
  }, []);

  const handleSelect = useCallback((call: Call) => {
    setSelected((prev) => (prev?.id === call.id ? null : call));
  }, []);

  return (
    <div className="space-y-4">
      {/* Simulation banner */}
      <div className="flex items-start gap-3 bg-amber-50 border border-amber-200 rounded-xl px-4 py-3.5">
        <AlertTriangle size={18} className="text-amber-500 flex-shrink-0 mt-0.5" />
        <div>
          <p className="text-sm font-semibold text-amber-800">Simulated Data — Not connected to a real backend</p>
          <p className="text-xs text-amber-600 mt-0.5">
            Live call data is mocked for demonstration purposes. Timers and refresh are simulated locally.
            Connect a backend API in <code className="bg-amber-100 px-1 rounded">src/hooks/useCallData.ts</code> to enable real monitoring.
          </p>
        </div>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg text-sm">
          Error loading live calls: {error}
        </div>
      )}

      <div className={`grid gap-4 ${selected ? 'grid-cols-1 lg:grid-cols-2' : 'grid-cols-1'}`}>
        {/* Active calls list */}
        <div className="bg-white rounded-xl border border-gray-200 shadow-sm flex flex-col">
          <div className="flex items-center justify-between px-5 py-4 border-b border-gray-100">
            <div className="flex items-center gap-2">
              <span className="font-semibold text-gray-900 text-sm">Active Calls</span>
              {!loading && (
                <span className="bg-indigo-100 text-indigo-700 text-xs font-bold px-2 py-0.5 rounded-full">
                  {data?.length ?? 0}
                </span>
              )}
            </div>
            <div className="flex items-center gap-1.5 text-xs text-gray-400">
              <RefreshCw size={12} className="animate-spin" />
              Refresh in {countdown}s
            </div>
          </div>

          {loading ? (
            <div className="p-5 space-y-3 animate-pulse">
              {Array.from({ length: 4 }).map((_, i) => (
                <div key={i} className="h-16 bg-gray-100 rounded-lg" />
              ))}
            </div>
          ) : data?.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-16 text-gray-400">
              <Phone size={32} className="mb-2 opacity-30" />
              <p className="text-sm">No active calls right now.</p>
            </div>
          ) : (
            <ul className="divide-y divide-gray-50">
              {data?.map((call) => (
                <li
                  key={call.id}
                  onClick={() => handleSelect(call)}
                  className={`flex items-center gap-4 px-5 py-3.5 cursor-pointer transition-colors ${
                    selected?.id === call.id
                      ? 'bg-indigo-50 border-l-2 border-indigo-500'
                      : 'hover:bg-gray-50'
                  }`}
                >
                  <div className="relative flex-shrink-0">
                    <div className="w-9 h-9 rounded-full bg-indigo-100 flex items-center justify-center">
                      <Phone size={15} className="text-indigo-600" />
                    </div>
                    <span className="absolute -top-0.5 -right-0.5 w-3 h-3 rounded-full bg-emerald-400 border-2 border-white animate-pulse" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-gray-800 truncate">{call.phoneNumber}</p>
                    <p className="text-xs text-gray-400">{call.agentName}</p>
                  </div>
                  <div className="flex-shrink-0 text-right">
                    <p className="font-mono text-sm font-bold text-indigo-600">
                      {formatLiveDuration(call.duration, tick)}
                    </p>
                    <p className="text-xs text-emerald-500">Live</p>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>

        {/* Detail panel */}
        {selected && (
          <DetailPanel call={selected} tick={tick} onClose={() => setSelected(null)} />
        )}
      </div>
    </div>
  );
}
