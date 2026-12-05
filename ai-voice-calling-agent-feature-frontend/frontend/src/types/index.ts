// ─── Call ────────────────────────────────────────────────────────────────────

export type CallStatus = 'completed' | 'failed' | 'in-progress' | 'queued';

export interface Call {
  id: string;
  phoneNumber: string;
  agentId: string;
  agentName: string;
  status: CallStatus;
  /** Duration in seconds */
  duration: number;
  timestamp: string; // ISO 8601
  notes?: string;
  transcriptPlaceholder?: string;
}

// ─── Agent ───────────────────────────────────────────────────────────────────

export type AgentStatus = 'online' | 'offline' | 'busy';

export interface Agent {
  id: string;
  name: string;
  status: AgentStatus;
  /** Number of active calls */
  activeCalls: number;
  /** Max concurrent calls the agent supports */
  maxCalls: number;
  /** Uptime as 0–100 */
  uptime: number;
  /** ISO 8601 */
  lastSeen: string;
}

// ─── Analytics ───────────────────────────────────────────────────────────────

export interface DailyVolume {
  date: string; // "MMM DD"
  calls: number;
  completed: number;
  failed: number;
}

export interface AgentDuration {
  agentName: string;
  avgDuration: number; // seconds
}

// ─── Overview Stats ──────────────────────────────────────────────────────────

export interface OverviewStats {
  totalCalls: number;
  completedCalls: number;
  failedCalls: number;
  successRate: number; // 0–100
  inProgressCalls: number;
}
