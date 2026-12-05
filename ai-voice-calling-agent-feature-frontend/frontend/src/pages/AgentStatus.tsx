import { Bot, PhoneCall, Clock, Wifi } from 'lucide-react';
import Badge from '../components/ui/Badge';
import { useAgents } from '../hooks/useCallData';
import type { Agent } from '../types';

function AgentCard({ agent }: { agent: Agent }) {
  const loadPercent = Math.round((agent.activeCalls / agent.maxCalls) * 100);
  const loadColor =
    loadPercent >= 100 ? 'bg-red-500' :
    loadPercent >= 60  ? 'bg-orange-400' : 'bg-emerald-500';

  const lastSeen = new Date(agent.lastSeen).toLocaleTimeString(undefined, {
    hour: '2-digit', minute: '2-digit',
  });

  return (
    <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-5 space-y-4">
      {/* Top row */}
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-center gap-3">
          <div className="w-11 h-11 rounded-full bg-indigo-100 flex items-center justify-center">
            <Bot size={22} className="text-indigo-600" />
          </div>
          <div>
            <p className="font-semibold text-gray-900 text-sm">{agent.name}</p>
            <p className="text-xs text-gray-400">{agent.id}</p>
          </div>
        </div>
        <Badge status={agent.status} />
      </div>

      {/* Stats */}
      <div className="grid grid-cols-3 gap-2 text-center">
        <div className="bg-gray-50 rounded-lg py-2">
          <PhoneCall size={13} className="mx-auto text-gray-400 mb-0.5" />
          <p className="text-sm font-bold text-gray-800">{agent.activeCalls}/{agent.maxCalls}</p>
          <p className="text-xs text-gray-400">Active</p>
        </div>
        <div className="bg-gray-50 rounded-lg py-2">
          <Wifi size={13} className="mx-auto text-gray-400 mb-0.5" />
          <p className="text-sm font-bold text-gray-800">{agent.uptime}%</p>
          <p className="text-xs text-gray-400">Uptime</p>
        </div>
        <div className="bg-gray-50 rounded-lg py-2">
          <Clock size={13} className="mx-auto text-gray-400 mb-0.5" />
          <p className="text-sm font-bold text-gray-800">{lastSeen}</p>
          <p className="text-xs text-gray-400">Last seen</p>
        </div>
      </div>

      {/* Load bar */}
      <div>
        <div className="flex justify-between text-xs text-gray-500 mb-1">
          <span>Call load</span>
          <span>{loadPercent}%</span>
        </div>
        <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
          <div
            className={`h-full rounded-full transition-all duration-500 ${loadColor}`}
            style={{ width: `${Math.min(loadPercent, 100)}%` }}
          />
        </div>
      </div>
    </div>
  );
}

function AgentCardSkeleton() {
  return (
    <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-5 space-y-4 animate-pulse">
      <div className="flex items-center gap-3">
        <div className="w-11 h-11 rounded-full bg-gray-200" />
        <div className="space-y-1.5 flex-1">
          <div className="h-3 bg-gray-200 rounded w-24" />
          <div className="h-2 bg-gray-100 rounded w-16" />
        </div>
        <div className="h-5 bg-gray-100 rounded-full w-16" />
      </div>
      <div className="grid grid-cols-3 gap-2">
        {Array.from({ length: 3 }).map((_, i) => <div key={i} className="h-14 bg-gray-100 rounded-lg" />)}
      </div>
      <div className="h-2 bg-gray-100 rounded-full" />
    </div>
  );
}

export default function AgentStatus() {
  const { data, loading, error } = useAgents();

  const counts = {
    online:  data?.filter((a) => a.status === 'online').length  ?? 0,
    busy:    data?.filter((a) => a.status === 'busy').length    ?? 0,
    offline: data?.filter((a) => a.status === 'offline').length ?? 0,
  };

  return (
    <div className="space-y-5">
      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg text-sm">
          Error loading agents: {error}
        </div>
      )}

      {/* Summary bar */}
      {!loading && data && (
        <div className="flex flex-wrap gap-3">
          {[
            { label: 'Online',  count: counts.online,  color: 'bg-emerald-50 text-emerald-700 border-emerald-200' },
            { label: 'Busy',    count: counts.busy,    color: 'bg-orange-50 text-orange-700 border-orange-200' },
            { label: 'Offline', count: counts.offline, color: 'bg-gray-50 text-gray-600 border-gray-200' },
          ].map(({ label, count, color }) => (
            <div key={label} className={`flex items-center gap-2 px-4 py-2 rounded-lg border text-sm font-medium ${color}`}>
              <span className="text-lg font-bold">{count}</span> {label}
            </div>
          ))}
        </div>
      )}

      {/* Agent cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
        {loading
          ? Array.from({ length: 5 }).map((_, i) => <AgentCardSkeleton key={i} />)
          : data?.length === 0
            ? <p className="text-sm text-gray-400 col-span-full text-center py-12">No agents found.</p>
            : data?.map((agent) => <AgentCard key={agent.id} agent={agent} />)
        }
      </div>
    </div>
  );
}
