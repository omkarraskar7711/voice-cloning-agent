import CallVolumeChart from '../components/charts/CallVolumeChart';
import SuccessRateChart from '../components/charts/SuccessRateChart';
import CallDurationChart from '../components/charts/CallDurationChart';
import { useDailyVolume, useAgentDuration, useOverviewStats } from '../hooks/useCallData';
import { TrendingUp, Clock, Users, Zap } from 'lucide-react';

function ChartCard({ title, children, loading }: { title: string; children: React.ReactNode; loading?: boolean }) {
  return (
    <div className="bg-white rounded-xl border border-gray-200 shadow-sm">
      <div className="px-5 py-4 border-b border-gray-100">
        <h2 className="font-semibold text-gray-900 text-sm">{title}</h2>
      </div>
      <div className="p-4">
        {loading ? (
          <div className="h-[260px] flex items-center justify-center">
            <div className="animate-pulse space-y-2 w-full px-4">
              <div className="h-3 bg-gray-200 rounded w-1/2 mx-auto" />
              <div className="h-48 bg-gray-100 rounded-lg" />
            </div>
          </div>
        ) : children}
      </div>
    </div>
  );
}

function formatSecs(secs: number) {
  const m = Math.floor(secs / 60);
  const s = secs % 60;
  return `${m}m ${s}s`;
}

export default function Analytics() {
  const volume   = useDailyVolume();
  const duration = useAgentDuration();
  const stats    = useOverviewStats();

  const error = volume.error || duration.error || stats.error;

  // Derived summaries
  const totalVolume = volume.data?.reduce((sum, d) => sum + d.calls, 0) ?? 0;
  const avgDailyVolume = volume.data ? Math.round(totalVolume / volume.data.length) : 0;
  const peakDay = volume.data?.reduce((best, d) => d.calls > best.calls ? d : best, { date: '—', calls: 0 });
  const busiestAgent = duration.data?.reduce((best, d) => d.avgDuration > best.avgDuration ? d : best, { agentName: '—', avgDuration: 0 });
  const avgDuration = duration.data
    ? Math.round(duration.data.reduce((sum, d) => sum + d.avgDuration, 0) / duration.data.length)
    : 0;

  return (
    <div className="space-y-5">
      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg text-sm">
          Error loading analytics: {error}
        </div>
      )}

      {/* Summary row */}
      <div className="grid grid-cols-2 xl:grid-cols-4 gap-4">
        {[
          { icon: TrendingUp, label: 'Avg Daily Calls', value: stats.loading ? '…' : String(avgDailyVolume), color: 'text-indigo-600', bg: 'bg-indigo-50' },
          { icon: Clock,      label: 'Avg Call Duration', value: stats.loading ? '…' : formatSecs(avgDuration), color: 'text-blue-600', bg: 'bg-blue-50' },
          { icon: Zap,        label: 'Peak Day', value: volume.loading ? '…' : (peakDay?.date ?? '—'), color: 'text-orange-600', bg: 'bg-orange-50' },
          { icon: Users,      label: 'Busiest Agent', value: duration.loading ? '…' : (busiestAgent?.agentName ?? '—'), color: 'text-emerald-600', bg: 'bg-emerald-50' },
        ].map(({ icon: Icon, label, value, color, bg }) => (
          <div key={label} className="bg-white rounded-xl border border-gray-200 shadow-sm p-4 flex items-center gap-3">
            <div className={`w-10 h-10 rounded-lg flex items-center justify-center flex-shrink-0 ${bg}`}>
              <Icon size={18} className={color} />
            </div>
            <div>
              <p className="text-xs text-gray-500">{label}</p>
              <p className="text-sm font-bold text-gray-900">{value}</p>
            </div>
          </div>
        ))}
      </div>

      {/* Charts */}
      <ChartCard title="Call Volume — Last 14 Days" loading={volume.loading}>
        {volume.data && <CallVolumeChart data={volume.data} />}
      </ChartCard>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <ChartCard title="Success vs Failed Calls" loading={stats.loading}>
          {stats.data && <SuccessRateChart stats={stats.data} />}
        </ChartCard>

        <ChartCard title="Average Call Duration by Agent" loading={duration.loading}>
          {duration.data && <CallDurationChart data={duration.data} />}
        </ChartCard>
      </div>
    </div>
  );
}
