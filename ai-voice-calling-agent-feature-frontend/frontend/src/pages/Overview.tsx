import { PhoneCall, CheckCircle, XCircle, TrendingUp, Clock } from 'lucide-react';
import StatCard, { StatCardSkeleton } from '../components/ui/StatCard';
import Badge from '../components/ui/Badge';
import { useOverviewStats, useCalls, useAgents } from '../hooks/useCallData';

function formatDuration(secs: number) {
  if (secs === 0) return '—';
  const m = Math.floor(secs / 60);
  const s = secs % 60;
  return `${m}m ${String(s).padStart(2, '0')}s`;
}

function formatTime(iso: string) {
  return new Date(iso).toLocaleString(undefined, {
    month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit',
  });
}

export default function Overview() {
  const stats  = useOverviewStats();
  const calls  = useCalls();
  const agents = useAgents();

  const recentCalls = calls.data?.slice(0, 5) ?? [];
  const onlineCount = agents.data?.filter((a) => a.status === 'online').length ?? 0;
  const busyCount   = agents.data?.filter((a) => a.status === 'busy').length ?? 0;
  const offlineCount= agents.data?.filter((a) => a.status === 'offline').length ?? 0;

  const error = stats.error || calls.error || agents.error;

  return (
    <div className="space-y-6">
      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg text-sm">
          Failed to load data: {error}
        </div>
      )}

      {/* Stat cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        {stats.loading ? (
          Array.from({ length: 4 }).map((_, i) => <StatCardSkeleton key={i} />)
        ) : stats.data ? (
          <>
            <StatCard
              title="Total Calls"
              value={stats.data.totalCalls}
              icon={<PhoneCall size={22} className="text-indigo-600" />}
              iconBg="bg-indigo-50"
              trend={{ value: '12%', positive: true }}
            />
            <StatCard
              title="Completed Calls"
              value={stats.data.completedCalls}
              icon={<CheckCircle size={22} className="text-emerald-600" />}
              iconBg="bg-emerald-50"
              trend={{ value: '8%', positive: true }}
            />
            <StatCard
              title="Failed Calls"
              value={stats.data.failedCalls}
              icon={<XCircle size={22} className="text-red-500" />}
              iconBg="bg-red-50"
              trend={{ value: '3%', positive: false }}
            />
            <StatCard
              title="Success Rate"
              value={stats.data.successRate}
              suffix="%"
              icon={<TrendingUp size={22} className="text-blue-600" />}
              iconBg="bg-blue-50"
              trend={{ value: '2%', positive: true }}
            />
          </>
        ) : null}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Recent activity */}
        <div className="lg:col-span-2 bg-white rounded-xl border border-gray-200 shadow-sm">
          <div className="px-5 py-4 border-b border-gray-100">
            <h2 className="font-semibold text-gray-900 text-sm">Recent Calls</h2>
          </div>
          {calls.loading ? (
            <div className="p-5 space-y-3 animate-pulse">
              {Array.from({ length: 5 }).map((_, i) => (
                <div key={i} className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-full bg-gray-200 flex-shrink-0" />
                  <div className="flex-1 space-y-1">
                    <div className="h-3 bg-gray-200 rounded w-32" />
                    <div className="h-2 bg-gray-100 rounded w-20" />
                  </div>
                  <div className="h-5 bg-gray-100 rounded w-16" />
                </div>
              ))}
            </div>
          ) : recentCalls.length === 0 ? (
            <p className="text-sm text-gray-400 p-5">No recent calls.</p>
          ) : (
            <ul className="divide-y divide-gray-50">
              {recentCalls.map((call) => (
                <li key={call.id} className="flex items-center gap-3 px-5 py-3">
                  <div className="w-8 h-8 rounded-full bg-indigo-100 flex items-center justify-center flex-shrink-0">
                    <Clock size={14} className="text-indigo-600" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-gray-800 truncate">{call.phoneNumber}</p>
                    <p className="text-xs text-gray-400">{call.agentName} · {formatTime(call.timestamp)}</p>
                  </div>
                  <div className="flex items-center gap-3 flex-shrink-0">
                    <span className="text-xs text-gray-400 hidden sm:block">{formatDuration(call.duration)}</span>
                    <Badge status={call.status} />
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>

        {/* Agent summary */}
        <div className="bg-white rounded-xl border border-gray-200 shadow-sm">
          <div className="px-5 py-4 border-b border-gray-100">
            <h2 className="font-semibold text-gray-900 text-sm">Agent Summary</h2>
          </div>
          {agents.loading ? (
            <div className="p-5 space-y-3 animate-pulse">
              {Array.from({ length: 3 }).map((_, i) => (
                <div key={i} className="h-10 bg-gray-100 rounded-lg" />
              ))}
            </div>
          ) : (
            <div className="p-5 space-y-3">
              {[
                { label: 'Online', count: onlineCount, color: 'bg-emerald-100 text-emerald-700' },
                { label: 'Busy',   count: busyCount,   color: 'bg-orange-100 text-orange-700' },
                { label: 'Offline',count: offlineCount, color: 'bg-gray-100 text-gray-600' },
              ].map(({ label, count, color }) => (
                <div key={label} className={`flex items-center justify-between px-4 py-2.5 rounded-lg ${color}`}>
                  <span className="text-sm font-medium">{label}</span>
                  <span className="text-lg font-bold">{count}</span>
                </div>
              ))}
              <p className="text-xs text-gray-400 text-center pt-1">
                {(agents.data?.length ?? 0)} total agents
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
