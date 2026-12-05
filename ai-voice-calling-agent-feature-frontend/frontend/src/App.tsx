import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Layout from './components/layout/Layout';
import Overview from './pages/Overview';
import CallLogs from './pages/CallLogs';
import AgentStatus from './pages/AgentStatus';
import LiveMonitor from './pages/LiveMonitor';
import Analytics from './pages/Analytics';
import Settings from './pages/Settings';

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<Overview />} />
          <Route path="call-logs" element={<CallLogs />} />
          <Route path="agents"    element={<AgentStatus />} />
          <Route path="monitor"   element={<LiveMonitor />} />
          <Route path="analytics" element={<Analytics />} />
          <Route path="settings"  element={<Settings />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
