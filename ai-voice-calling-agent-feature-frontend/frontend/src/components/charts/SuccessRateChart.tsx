import {
  ResponsiveContainer, PieChart, Pie, Cell, Tooltip, Legend,
} from 'recharts';
import type { OverviewStats } from '../../types';

const COLORS = ['#10b981', '#f43f5e', '#6366f1'];

interface Props { stats: OverviewStats }

export default function SuccessRateChart({ stats }: Props) {
  const data = [
    { name: 'Completed',   value: stats.completedCalls },
    { name: 'Failed',      value: stats.failedCalls },
    { name: 'In Progress', value: stats.inProgressCalls },
  ];

  return (
    <ResponsiveContainer width="100%" height={260}>
      <PieChart>
        <Pie
          data={data}
          cx="50%"
          cy="50%"
          innerRadius={68}
          outerRadius={100}
          paddingAngle={3}
          dataKey="value"
        >
          {data.map((_, i) => (
            <Cell key={i} fill={COLORS[i % COLORS.length]} />
          ))}
        </Pie>
        <Tooltip
          contentStyle={{ borderRadius: '8px', border: '1px solid #e5e7eb', fontSize: '12px' }}
        />
        <Legend iconType="circle" iconSize={8} wrapperStyle={{ fontSize: '12px' }} />
      </PieChart>
    </ResponsiveContainer>
  );
}
