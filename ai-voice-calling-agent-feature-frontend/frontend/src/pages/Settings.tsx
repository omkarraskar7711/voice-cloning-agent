import { useState } from 'react';
import { Save, Eye, EyeOff, CheckCircle } from 'lucide-react';

type Tab = 'general' | 'notifications' | 'api';

interface Toast {
  message: string;
  id: number;
}

function useToast() {
  const [toasts, setToasts] = useState<Toast[]>([]);

  const show = (message: string) => {
    const id = Date.now();
    setToasts((t) => [...t, { message, id }]);
    setTimeout(() => setToasts((t) => t.filter((x) => x.id !== id)), 3000);
  };

  return { toasts, show };
}

function Toggle({ checked, onChange, label }: { checked: boolean; onChange: (v: boolean) => void; label: string }) {
  return (
    <label className="flex items-center justify-between cursor-pointer">
      <span className="text-sm text-gray-700">{label}</span>
      <button
        role="switch"
        aria-checked={checked}
        onClick={() => onChange(!checked)}
        className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-1 ${
          checked ? 'bg-indigo-600' : 'bg-gray-200'
        }`}
      >
        <span
          className={`inline-block h-4 w-4 transform rounded-full bg-white shadow transition-transform ${
            checked ? 'translate-x-6' : 'translate-x-1'
          }`}
        />
      </button>
    </label>
  );
}

export default function Settings() {
  const [tab, setTab] = useState<Tab>('general');
  const { toasts, show } = useToast();

  // General state
  const [dashName, setDashName] = useState('AI Voice Dashboard');
  const [timezone, setTimezone] = useState('UTC');
  const [language, setLanguage] = useState('en');

  // Notification state
  const [emailAlerts, setEmailAlerts]   = useState(true);
  const [smsAlerts, setSmsAlerts]       = useState(false);
  const [webhookAlerts, setWebhookAlerts] = useState(false);
  const [onFailure, setOnFailure]       = useState(true);
  const [onAgentDown, setOnAgentDown]   = useState(true);

  // API state
  const [apiUrl, setApiUrl]       = useState('http://localhost:8000');
  const [apiKey, setApiKey]       = useState('sk-xxxxxxxxxxxxxxxxxxxxxxxx');
  const [webhookUrl, setWebhookUrl] = useState('https://');
  const [showKey, setShowKey]     = useState(false);

  const TABS: { key: Tab; label: string }[] = [
    { key: 'general',       label: 'General' },
    { key: 'notifications', label: 'Notifications' },
    { key: 'api',           label: 'API Configuration' },
  ];

  return (
    <div className="max-w-2xl space-y-6">
      {/* Toast stack */}
      <div className="fixed bottom-5 right-5 space-y-2 z-50">
        {toasts.map((t) => (
          <div
            key={t.id}
            className="flex items-center gap-2 bg-gray-900 text-white text-sm px-4 py-2.5 rounded-lg shadow-lg animate-fade-in"
          >
            <CheckCircle size={15} className="text-emerald-400" />
            {t.message}
          </div>
        ))}
      </div>

      {/* Tab bar */}
      <div className="flex gap-1 bg-gray-100 p-1 rounded-lg w-fit">
        {TABS.map(({ key, label }) => (
          <button
            key={key}
            onClick={() => setTab(key)}
            className={`px-4 py-1.5 rounded-md text-sm font-medium transition-colors ${
              tab === key
                ? 'bg-white text-gray-900 shadow-sm'
                : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {/* General */}
      {tab === 'general' && (
        <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-6 space-y-5">
          <h2 className="font-semibold text-gray-900">General Settings</h2>

          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Dashboard Name</label>
              <input
                type="text"
                value={dashName}
                onChange={(e) => setDashName(e.target.value)}
                className="w-full px-3 py-2.5 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Timezone</label>
              <select
                value={timezone}
                onChange={(e) => setTimezone(e.target.value)}
                className="w-full px-3 py-2.5 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-white"
              >
                {['UTC', 'America/New_York', 'America/Los_Angeles', 'Europe/London', 'Asia/Kolkata', 'Asia/Tokyo'].map((tz) => (
                  <option key={tz} value={tz}>{tz}</option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Language</label>
              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
                className="w-full px-3 py-2.5 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-white"
              >
                <option value="en">English</option>
                <option value="es">Spanish</option>
                <option value="fr">French</option>
                <option value="de">German</option>
                <option value="hi">Hindi</option>
              </select>
            </div>
          </div>

          <button
            onClick={() => show('General settings saved.')}
            className="flex items-center gap-2 px-4 py-2 bg-indigo-600 text-white text-sm font-medium rounded-lg hover:bg-indigo-700 transition-colors"
          >
            <Save size={15} /> Save Changes
          </button>
        </div>
      )}

      {/* Notifications */}
      {tab === 'notifications' && (
        <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-6 space-y-5">
          <h2 className="font-semibold text-gray-900">Notification Preferences</h2>

          <div className="space-y-4">
            <p className="text-xs text-gray-500 font-semibold uppercase tracking-wider">Channels</p>
            <Toggle checked={emailAlerts}   onChange={setEmailAlerts}   label="Email Alerts" />
            <Toggle checked={smsAlerts}     onChange={setSmsAlerts}     label="SMS Alerts" />
            <Toggle checked={webhookAlerts} onChange={setWebhookAlerts} label="Webhook Alerts" />

            <div className="border-t border-gray-100 pt-4">
              <p className="text-xs text-gray-500 font-semibold uppercase tracking-wider mb-3">Trigger On</p>
              <Toggle checked={onFailure}  onChange={setOnFailure}  label="Call Failure" />
              <div className="mt-3">
                <Toggle checked={onAgentDown} onChange={setOnAgentDown} label="Agent Goes Offline" />
              </div>
            </div>
          </div>

          <button
            onClick={() => show('Notification preferences saved.')}
            className="flex items-center gap-2 px-4 py-2 bg-indigo-600 text-white text-sm font-medium rounded-lg hover:bg-indigo-700 transition-colors"
          >
            <Save size={15} /> Save Changes
          </button>
        </div>
      )}

      {/* API Config */}
      {tab === 'api' && (
        <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-6 space-y-5">
          <div className="flex items-start justify-between">
            <h2 className="font-semibold text-gray-900">API Configuration</h2>
          </div>

          <div className="flex items-start gap-3 bg-amber-50 border border-amber-200 rounded-lg px-4 py-3">
            <span className="text-amber-500 text-base mt-0.5">⚠</span>
            <p className="text-xs text-amber-700">
              <strong>Backend integration pending.</strong> These fields are stubbed out.
              Update <code className="bg-amber-100 px-1 rounded">src/hooks/useCallData.ts</code> to wire them up.
            </p>
          </div>

          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">API Base URL</label>
              <input
                type="url"
                value={apiUrl}
                onChange={(e) => setApiUrl(e.target.value)}
                placeholder="https://api.yourbackend.com"
                className="w-full px-3 py-2.5 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 font-mono"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">API Key</label>
              <div className="relative">
                <input
                  type={showKey ? 'text' : 'password'}
                  value={apiKey}
                  onChange={(e) => setApiKey(e.target.value)}
                  className="w-full px-3 py-2.5 pr-10 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 font-mono"
                />
                <button
                  onClick={() => setShowKey((v) => !v)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600"
                  aria-label={showKey ? 'Hide API key' : 'Show API key'}
                >
                  {showKey ? <EyeOff size={15} /> : <Eye size={15} />}
                </button>
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Webhook URL</label>
              <input
                type="url"
                value={webhookUrl}
                onChange={(e) => setWebhookUrl(e.target.value)}
                placeholder="https://your-webhook-endpoint.com/hook"
                className="w-full px-3 py-2.5 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 font-mono"
              />
            </div>
          </div>

          <button
            onClick={() => show('API configuration saved.')}
            className="flex items-center gap-2 px-4 py-2 bg-indigo-600 text-white text-sm font-medium rounded-lg hover:bg-indigo-700 transition-colors"
          >
            <Save size={15} /> Save Configuration
          </button>
        </div>
      )}
    </div>
  );
}
