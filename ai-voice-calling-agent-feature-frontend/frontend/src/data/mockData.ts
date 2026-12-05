import type { Agent, Call, DailyVolume, AgentDuration } from '../types';

// ─── Agents ──────────────────────────────────────────────────────────────────
export const MOCK_AGENTS: Agent[] = [
  { id: 'agent-1', name: 'Aria', status: 'online',  activeCalls: 3, maxCalls: 5, uptime: 99.2, lastSeen: new Date().toISOString() },
  { id: 'agent-2', name: 'Nova', status: 'busy',    activeCalls: 5, maxCalls: 5, uptime: 97.8, lastSeen: new Date().toISOString() },
  { id: 'agent-3', name: 'Echo', status: 'online',  activeCalls: 1, maxCalls: 5, uptime: 98.5, lastSeen: new Date().toISOString() },
  { id: 'agent-4', name: 'Orion',status: 'offline', activeCalls: 0, maxCalls: 5, uptime: 94.1, lastSeen: new Date(Date.now() - 3600000).toISOString() },
  { id: 'agent-5', name: 'Lyra', status: 'online',  activeCalls: 2, maxCalls: 5, uptime: 99.7, lastSeen: new Date().toISOString() },
];

// ─── Helper ───────────────────────────────────────────────────────────────────
const agentNames = ['Aria', 'Nova', 'Echo', 'Orion', 'Lyra'];
const agentIds   = ['agent-1', 'agent-2', 'agent-3', 'agent-4', 'agent-5'];
const statuses: Call['status'][] = ['completed', 'completed', 'completed', 'failed', 'in-progress'];
const phones = [
  '+1 (555) 234-5678', '+1 (555) 876-5432', '+44 20 7946 0958',
  '+1 (555) 123-4567', '+91 98765 43210',   '+1 (555) 999-0011',
  '+61 2 9876 5432',   '+1 (555) 321-7654', '+49 30 12345678',
  '+1 (555) 456-7890',
];

function randomBetween(min: number, max: number) {
  return Math.floor(Math.random() * (max - min + 1)) + min;
}

function pastDate(daysAgo: number, hourOffset = 0): string {
  const d = new Date();
  d.setDate(d.getDate() - daysAgo);
  d.setHours(d.getHours() - hourOffset);
  return d.toISOString();
}

// ─── Calls (50 entries) ───────────────────────────────────────────────────────
export const MOCK_CALLS: Call[] = Array.from({ length: 50 }, (_, i) => {
  const idx    = i % agentIds.length;
  const status = statuses[randomBetween(0, statuses.length - 1)];
  return {
    id:          `CALL-${String(1000 + i).padStart(4, '0')}`,
    phoneNumber: phones[i % phones.length],
    agentId:     agentIds[idx],
    agentName:   agentNames[idx],
    status,
    duration:    status === 'in-progress' ? 0 : randomBetween(30, 480),
    timestamp:   pastDate(Math.floor(i / 5), i % 8),
    notes:       status === 'completed' ? 'Call resolved successfully.' : status === 'failed' ? 'No answer / network error.' : undefined,
    transcriptPlaceholder: '[Transcript will appear here once backend is connected]',
  };
});

// ─── Live / active calls subset ──────────────────────────────────────────────
export const MOCK_ACTIVE_CALLS: Call[] = [
  { id: 'CALL-LIVE-01', phoneNumber: '+1 (555) 234-5678', agentId: 'agent-1', agentName: 'Aria',  status: 'in-progress', duration: 95,  timestamp: new Date(Date.now() - 95000).toISOString() },
  { id: 'CALL-LIVE-02', phoneNumber: '+1 (555) 876-5432', agentId: 'agent-2', agentName: 'Nova',  status: 'in-progress', duration: 210, timestamp: new Date(Date.now() - 210000).toISOString() },
  { id: 'CALL-LIVE-03', phoneNumber: '+44 20 7946 0958',  agentId: 'agent-3', agentName: 'Echo',  status: 'in-progress', duration: 42,  timestamp: new Date(Date.now() - 42000).toISOString() },
  { id: 'CALL-LIVE-04', phoneNumber: '+91 98765 43210',   agentId: 'agent-5', agentName: 'Lyra',  status: 'in-progress', duration: 330, timestamp: new Date(Date.now() - 330000).toISOString() },
  { id: 'CALL-LIVE-05', phoneNumber: '+1 (555) 999-0011', agentId: 'agent-2', agentName: 'Nova',  status: 'in-progress', duration: 17,  timestamp: new Date(Date.now() - 17000).toISOString() },
];

// ─── Daily Volume (last 14 days) ─────────────────────────────────────────────
const dayNames = ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'];
export const MOCK_DAILY_VOLUME: DailyVolume[] = Array.from({ length: 14 }, (_, i) => {
  const d = new Date();
  d.setDate(d.getDate() - (13 - i));
  const total     = randomBetween(40, 120);
  const failed    = randomBetween(2, Math.floor(total * 0.15));
  const completed = total - failed;
  return {
    date:      `${dayNames[d.getDay()]} ${d.getDate()}`,
    calls:     total,
    completed,
    failed,
  };
});

// ─── Avg Duration by agent ────────────────────────────────────────────────────
export const MOCK_AGENT_DURATION: AgentDuration[] = agentNames.map((name) => ({
  agentName:   name,
  avgDuration: randomBetween(90, 320),
}));
