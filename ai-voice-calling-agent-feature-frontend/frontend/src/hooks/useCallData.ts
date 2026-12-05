/**
 * useCallData — data-fetching hook
 *
 * Currently reads from mock data. When the backend is ready:
 *  1. Replace the import and the `loadData` body with real fetch/axios calls.
 *  2. Update the API_BASE_URL in src/pages/Settings.tsx.
 *  3. No page or component files need to change.
 */
import { useState, useEffect } from 'react';
import {
  MOCK_CALLS,
  MOCK_AGENTS,
  MOCK_ACTIVE_CALLS,
  MOCK_DAILY_VOLUME,
  MOCK_AGENT_DURATION,
} from '../data/mockData';
import type {
  Call,
  Agent,
  DailyVolume,
  AgentDuration,
  OverviewStats,
} from '../types';

// ─── Simulated network delay (ms) ────────────────────────────────────────────
const FAKE_DELAY = 600;

function computeStats(calls: Call[]): OverviewStats {
  const total       = calls.length;
  const completed   = calls.filter((c) => c.status === 'completed').length;
  const failed      = calls.filter((c) => c.status === 'failed').length;
  const inProgress  = calls.filter((c) => c.status === 'in-progress').length;
  const successRate = total > 0 ? Math.round((completed / total) * 100) : 0;
  return { totalCalls: total, completedCalls: completed, failedCalls: failed, inProgressCalls: inProgress, successRate };
}

// ─── Generic async state ──────────────────────────────────────────────────────
interface AsyncState<T> {
  data: T | null;
  loading: boolean;
  error: string | null;
}

function useMockAsync<T>(factory: () => T, deps: unknown[] = []): AsyncState<T> {
  const [state, setState] = useState<AsyncState<T>>({ data: null, loading: true, error: null });

  useEffect(() => {
    setState({ data: null, loading: true, error: null });
    const timer = setTimeout(() => {
      try {
        setState({ data: factory(), loading: false, error: null });
      } catch (e) {
        setState({ data: null, loading: false, error: String(e) });
      }
    }, FAKE_DELAY);
    return () => clearTimeout(timer);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);

  return state;
}

// ─── Public hooks ─────────────────────────────────────────────────────────────

export function useOverviewStats() {
  return useMockAsync<OverviewStats>(() => computeStats(MOCK_CALLS));
}

export function useCalls() {
  return useMockAsync<Call[]>(() => [...MOCK_CALLS]);
}

export function useAgents() {
  return useMockAsync<Agent[]>(() => [...MOCK_AGENTS]);
}

export function useActiveCalls() {
  return useMockAsync<Call[]>(() => [...MOCK_ACTIVE_CALLS]);
}

export function useDailyVolume() {
  return useMockAsync<DailyVolume[]>(() => [...MOCK_DAILY_VOLUME]);
}

export function useAgentDuration() {
  return useMockAsync<AgentDuration[]>(() => [...MOCK_AGENT_DURATION]);
}
