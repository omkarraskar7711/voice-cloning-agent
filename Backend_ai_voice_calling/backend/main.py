"""
AI Voice Calling Agent – FastAPI Application Entry Point

Run with:
    uvicorn main:app --reload --host 0.0.0.0 --port 8000

Swagger UI:  http://localhost:8000/docs
ReDoc:       http://localhost:8000/redoc
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse, HTMLResponse

from config import settings
from database import init_db
from routes.customers import router as customers_router
from routes.campaigns import router as campaigns_router
from routes.calls import router as calls_router
from routes.callbacks import router as callbacks_router

logging.basicConfig(
    level=logging.DEBUG if settings.debug else logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialise the database on startup."""
    logger.info("Starting up – initialising database...")
    init_db()
    logger.info("Database ready. Server is live.")
    yield
    logger.info("Shutting down.")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="""
## AI-Based Autonomous Voice Calling Agent

Backend API for managing customers, campaigns, automated calls, and callback scheduling.

### Modules
| Module | Integration Point |
|---|---|
| AI Engine | `POST /calls/{id}/ai-result` |
| Voice Engine | `POST /calls/voice-callback` |
| Frontend | All public endpoints |

### Notes
- Set `MOCK_CALLS=true` in `.env` to simulate calls without real telephony.
- Customer **consent** (`consent_status=given`) is required before any call is placed.
- Full OpenAPI schema available at `/openapi.json`.
""",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(customers_router)
app.include_router(campaigns_router)
app.include_router(calls_router)
app.include_router(callbacks_router)


# ── Interactive Dashboard ─────────────────────────────────────────────────────
@app.get("/", include_in_schema=False, response_class=HTMLResponse)
async def dashboard(request: Request):
    """Live interactive dashboard served at the root URL."""
    base = str(request.base_url).rstrip("/")
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>AI Voice Calling Agent – Dashboard</title>
<style>
  :root {{
    --bg: #0f1117;
    --surface: #1a1d27;
    --surface2: #22263a;
    --border: #2e3250;
    --accent: #6366f1;
    --accent2: #22d3ee;
    --green: #22c55e;
    --yellow: #f59e0b;
    --red: #ef4444;
    --text: #e2e8f0;
    --muted: #64748b;
    --radius: 12px;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: 'Segoe UI', system-ui, sans-serif;
    background: var(--bg);
    color: var(--text);
    min-height: 100vh;
  }}

  /* ── Header ── */
  header {{
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    padding: 16px 32px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    position: sticky;
    top: 0;
    z-index: 100;
  }}
  header .logo {{ display: flex; align-items: center; gap: 12px; }}
  header .logo svg {{ width: 32px; height: 32px; }}
  header h1 {{ font-size: 1.1rem; font-weight: 700; letter-spacing: -0.3px; }}
  header .sub {{ font-size: 0.75rem; color: var(--muted); margin-top: 2px; }}
  .pill {{
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 999px;
    padding: 4px 14px;
    font-size: 0.75rem;
    color: var(--muted);
    display: flex;
    align-items: center;
    gap: 6px;
  }}
  .dot {{
    width: 8px; height: 8px; border-radius: 50%;
    background: var(--green);
    animation: pulse 2s infinite;
  }}
  @keyframes pulse {{
    0%, 100% {{ opacity: 1; }}
    50% {{ opacity: 0.3; }}
  }}

  /* ── Layout ── */
  main {{ max-width: 1280px; margin: 0 auto; padding: 32px 24px; }}

  /* ── Stats row ── */
  .stats-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 16px;
    margin-bottom: 28px;
  }}
  .stat-card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 20px 24px;
    position: relative;
    overflow: hidden;
    transition: border-color 0.2s;
  }}
  .stat-card:hover {{ border-color: var(--accent); }}
  .stat-card .label {{ font-size: 0.72rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.8px; }}
  .stat-card .value {{ font-size: 2rem; font-weight: 800; margin: 6px 0 2px; line-height: 1; }}
  .stat-card .change {{ font-size: 0.75rem; color: var(--muted); }}
  .stat-card .icon {{
    position: absolute; right: 20px; top: 20px;
    font-size: 1.5rem; opacity: 0.15;
  }}
  .stat-card.blue .value  {{ color: var(--accent2); }}
  .stat-card.green .value {{ color: var(--green); }}
  .stat-card.yellow .value {{ color: var(--yellow); }}
  .stat-card.red .value  {{ color: var(--red); }}
  .stat-card.purple .value {{ color: #a78bfa; }}

  /* ── Two-col layout ── */
  .two-col {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 20px; }}
  @media (max-width: 860px) {{ .two-col {{ grid-template-columns: 1fr; }} }}
  .three-col {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px; margin-bottom: 20px; }}
  @media (max-width: 1024px) {{ .three-col {{ grid-template-columns: 1fr 1fr; }} }}
  @media (max-width: 640px) {{ .three-col {{ grid-template-columns: 1fr; }} }}

  /* ── Card ── */
  .card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    overflow: hidden;
  }}
  .card-header {{
    padding: 16px 20px;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }}
  .card-header h2 {{ font-size: 0.9rem; font-weight: 600; }}
  .card-body {{ padding: 20px; }}

  /* ── Buttons ── */
  .btn {{
    display: inline-flex; align-items: center; gap: 6px;
    padding: 7px 16px; border-radius: 8px; font-size: 0.8rem;
    font-weight: 600; cursor: pointer; border: none; transition: all 0.15s;
    text-decoration: none;
  }}
  .btn-primary {{ background: var(--accent); color: #fff; }}
  .btn-primary:hover {{ background: #4f52d8; }}
  .btn-outline {{
    background: transparent;
    border: 1px solid var(--border);
    color: var(--text);
  }}
  .btn-outline:hover {{ border-color: var(--accent); color: var(--accent); }}
  .btn-sm {{ padding: 5px 12px; font-size: 0.75rem; }}
  .btn-green {{ background: var(--green); color: #fff; }}
  .btn-green:hover {{ background: #16a34a; }}
  .btn-red {{ background: var(--red); color: #fff; }}
  .btn-red:hover {{ background: #dc2626; }}
  .btn-cyan {{ background: var(--accent2); color: #0f172a; }}
  .btn-cyan:hover {{ background: #06b6d4; }}

  /* ── Tables ── */
  .table-wrap {{ overflow-x: auto; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.82rem; }}
  th {{
    text-align: left; padding: 10px 14px;
    color: var(--muted); font-weight: 600; font-size: 0.72rem;
    text-transform: uppercase; letter-spacing: 0.6px;
    border-bottom: 1px solid var(--border);
  }}
  td {{ padding: 10px 14px; border-bottom: 1px solid var(--border); }}
  tr:last-child td {{ border-bottom: none; }}
  tr:hover td {{ background: var(--surface2); }}

  /* ── Badges ── */
  .badge {{
    display: inline-block; padding: 2px 10px; border-radius: 999px;
    font-size: 0.7rem; font-weight: 600; text-transform: capitalize;
  }}
  .badge-green  {{ background: #14532d; color: #86efac; }}
  .badge-blue   {{ background: #1e3a5f; color: #93c5fd; }}
  .badge-yellow {{ background: #422006; color: #fcd34d; }}
  .badge-red    {{ background: #450a0a; color: #fca5a5; }}
  .badge-gray   {{ background: #1e293b; color: #94a3b8; }}
  .badge-purple {{ background: #2e1065; color: #c4b5fd; }}

  /* ── Bar chart ── */
  .bar-chart {{ display: flex; flex-direction: column; gap: 10px; }}
  .bar-row {{ display: flex; align-items: center; gap: 10px; }}
  .bar-label {{ width: 110px; font-size: 0.78rem; color: var(--muted); text-align: right; white-space: nowrap; }}
  .bar-track {{ flex: 1; background: var(--surface2); border-radius: 4px; height: 10px; overflow: hidden; }}
  .bar-fill {{ height: 100%; border-radius: 4px; transition: width 0.8s cubic-bezier(.4,0,.2,1); }}
  .bar-val {{ width: 36px; font-size: 0.78rem; font-weight: 700; text-align: right; }}

  /* ── Donut ── */
  .donut-wrap {{ display: flex; align-items: center; gap: 24px; flex-wrap: wrap; }}
  .donut-legend {{ display: flex; flex-direction: column; gap: 8px; }}
  .legend-row {{ display: flex; align-items: center; gap: 8px; font-size: 0.8rem; }}
  .legend-dot {{ width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }}

  /* ── Form ── */
  .form-group {{ margin-bottom: 14px; }}
  .form-group label {{ display: block; font-size: 0.78rem; color: var(--muted); margin-bottom: 5px; }}
  .form-group input, .form-group select, .form-group textarea {{
    width: 100%; padding: 9px 12px; border-radius: 8px;
    background: var(--surface2); border: 1px solid var(--border);
    color: var(--text); font-size: 0.85rem; outline: none;
    transition: border-color 0.15s;
  }}
  .form-group input:focus, .form-group select:focus, .form-group textarea:focus {{
    border-color: var(--accent);
  }}
  .form-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }}
  @media (max-width: 540px) {{ .form-row {{ grid-template-columns: 1fr; }} }}

  /* ── Toast ── */
  #toast {{
    position: fixed; bottom: 24px; right: 24px; z-index: 9999;
    display: flex; flex-direction: column; gap: 8px;
  }}
  .toast-item {{
    background: var(--surface2); border: 1px solid var(--border);
    border-radius: 10px; padding: 12px 18px;
    font-size: 0.82rem; color: var(--text);
    animation: slideIn 0.25s ease;
    max-width: 320px;
    display: flex; align-items: center; gap: 10px;
  }}
  .toast-item.success {{ border-left: 3px solid var(--green); }}
  .toast-item.error   {{ border-left: 3px solid var(--red); }}
  .toast-item.info    {{ border-left: 3px solid var(--accent); }}
  @keyframes slideIn {{
    from {{ transform: translateX(40px); opacity: 0; }}
    to   {{ transform: translateX(0);    opacity: 1; }}
  }}

  /* ── Tabs ── */
  .tabs {{ display: flex; gap: 4px; border-bottom: 1px solid var(--border); margin-bottom: 20px; }}
  .tab {{
    padding: 9px 18px; font-size: 0.83rem; font-weight: 500;
    cursor: pointer; border-bottom: 2px solid transparent;
    color: var(--muted); transition: all 0.15s;
    background: none; border-top: none; border-left: none; border-right: none;
  }}
  .tab.active {{ color: var(--text); border-bottom-color: var(--accent); }}
  .tab:hover {{ color: var(--text); }}
  .tab-panel {{ display: none; }}
  .tab-panel.active {{ display: block; }}

  /* ── Misc ── */
  .flex {{ display: flex; }}
  .gap-2 {{ gap: 8px; }}
  .items-center {{ align-items: center; }}
  .justify-between {{ justify-content: space-between; }}
  .mt-3 {{ margin-top: 12px; }}
  .mb-3 {{ margin-bottom: 12px; }}
  .text-muted {{ color: var(--muted); font-size: 0.8rem; }}
  .empty {{ text-align: center; padding: 32px; color: var(--muted); font-size: 0.85rem; }}
  .spinner {{
    width: 20px; height: 20px; border: 2px solid var(--border);
    border-top-color: var(--accent); border-radius: 50%;
    animation: spin 0.6s linear infinite; display: inline-block;
  }}
  @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
  .loading {{ display: flex; align-items: center; gap: 10px; color: var(--muted); font-size: 0.83rem; padding: 24px; }}

  /* ── Quick action cards ── */
  .action-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 14px; }}
  .action-card {{
    background: var(--surface2); border: 1px solid var(--border);
    border-radius: 10px; padding: 18px 20px; cursor: pointer;
    transition: all 0.2s; text-decoration: none; color: var(--text);
    display: flex; flex-direction: column; gap: 8px;
  }}
  .action-card:hover {{ border-color: var(--accent); transform: translateY(-2px); }}
  .action-card .ac-icon {{ font-size: 1.6rem; }}
  .action-card .ac-title {{ font-size: 0.88rem; font-weight: 600; }}
  .action-card .ac-desc {{ font-size: 0.75rem; color: var(--muted); }}
</style>
</head>
<body>

<header>
  <div class="logo">
    <svg viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
      <rect width="32" height="32" rx="8" fill="#6366f1"/>
      <path d="M8 20c0-4.4 3.6-8 8-8s8 3.6 8 8" stroke="#fff" stroke-width="2" stroke-linecap="round"/>
      <circle cx="16" cy="13" r="3" fill="#fff"/>
      <path d="M12 24h8M14 22v2M18 22v2" stroke="#fff" stroke-width="1.5" stroke-linecap="round"/>
    </svg>
    <div>
      <h1>AI Voice Calling Agent</h1>
      <div class="sub">Backend Dashboard · v{settings.app_version}</div>
    </div>
  </div>
  <div style="display:flex;gap:10px;align-items:center;">
    <div class="pill"><span class="dot"></span><span id="server-status">Live</span></div>
    <a href="/docs" class="btn btn-outline btn-sm">📄 API Docs</a>
    <a href="/redoc" class="btn btn-outline btn-sm">📘 ReDoc</a>
  </div>
</header>

<main>
  <!-- ── Stats Row ── -->
  <div class="stats-grid" id="stats-grid">
    <div class="stat-card blue">
      <div class="label">Total Customers</div>
      <div class="value" id="stat-customers">–</div>
      <div class="change" id="stat-customers-sub">loading...</div>
      <div class="icon">👥</div>
    </div>
    <div class="stat-card purple">
      <div class="label">Campaigns</div>
      <div class="value" id="stat-campaigns">–</div>
      <div class="change" id="stat-campaigns-sub">loading...</div>
      <div class="icon">📢</div>
    </div>
    <div class="stat-card green">
      <div class="label">Calls Completed</div>
      <div class="value" id="stat-completed">–</div>
      <div class="change" id="stat-completed-sub">loading...</div>
      <div class="icon">✅</div>
    </div>
    <div class="stat-card yellow">
      <div class="label">Calls Queued</div>
      <div class="value" id="stat-queued">–</div>
      <div class="change" id="stat-queued-sub"></div>
      <div class="icon">⏳</div>
    </div>
    <div class="stat-card red">
      <div class="label">Failed Calls</div>
      <div class="value" id="stat-failed">–</div>
      <div class="change" id="stat-failed-sub"></div>
      <div class="icon">❌</div>
    </div>
    <div class="stat-card blue">
      <div class="label">Avg Duration</div>
      <div class="value" id="stat-duration">–</div>
      <div class="change">seconds per call</div>
      <div class="icon">⏱</div>
    </div>
  </div>

  <!-- ── Main Tabs ── -->
  <div class="tabs">
    <button class="tab active" onclick="switchTab('overview')">📊 Overview</button>
    <button class="tab" onclick="switchTab('customers')">👥 Customers</button>
    <button class="tab" onclick="switchTab('campaigns')">📢 Campaigns</button>
    <button class="tab" onclick="switchTab('calls')">📞 Call Logs</button>
    <button class="tab" onclick="switchTab('callbacks')">🔁 Callbacks</button>
    <button class="tab" onclick="switchTab('tools')">🛠 Tools</button>
  </div>

  <!-- ══════════ TAB: OVERVIEW ══════════ -->
  <div class="tab-panel active" id="tab-overview">
    <div class="two-col">
      <!-- Sentiment chart -->
      <div class="card">
        <div class="card-header"><h2>📈 Sentiment Breakdown</h2>
          <button class="btn btn-outline btn-sm" onclick="loadAnalytics()">↻ Refresh</button>
        </div>
        <div class="card-body">
          <div class="donut-wrap">
            <canvas id="sentimentChart" width="130" height="130"></canvas>
            <div class="donut-legend" id="sentiment-legend"></div>
          </div>
        </div>
      </div>

      <!-- Outcome chart -->
      <div class="card">
        <div class="card-header"><h2>🎯 Call Outcomes</h2></div>
        <div class="card-body">
          <div class="bar-chart" id="outcome-chart"></div>
        </div>
      </div>
    </div>

    <div class="two-col">
      <!-- Status chart -->
      <div class="card">
        <div class="card-header"><h2>📋 Calls by Status</h2></div>
        <div class="card-body">
          <div class="bar-chart" id="status-chart"></div>
        </div>
      </div>

      <!-- Quick actions -->
      <div class="card">
        <div class="card-header"><h2>⚡ Quick Actions</h2></div>
        <div class="card-body">
          <div class="action-grid">
            <div class="action-card" onclick="switchTab('customers')">
              <div class="ac-icon">👥</div>
              <div class="ac-title">Manage Customers</div>
              <div class="ac-desc">View, search & upload CSV</div>
            </div>
            <div class="action-card" onclick="switchTab('campaigns')">
              <div class="ac-icon">📢</div>
              <div class="ac-title">Run Campaign</div>
              <div class="ac-desc">Start, stop & monitor</div>
            </div>
            <div class="action-card" onclick="switchTab('calls')">
              <div class="ac-icon">📞</div>
              <div class="ac-title">Call Logs</div>
              <div class="ac-desc">Transcripts & outcomes</div>
            </div>
            <div class="action-card" onclick="switchTab('callbacks')">
              <div class="ac-icon">🔁</div>
              <div class="ac-title">Callbacks</div>
              <div class="ac-desc">Scheduled follow-ups</div>
            </div>
            <div class="action-card" onclick="switchTab('tools')">
              <div class="ac-icon">🛠</div>
              <div class="ac-title">API Tools</div>
              <div class="ac-desc">Test endpoints live</div>
            </div>
            <a class="action-card" href="/docs" target="_blank">
              <div class="ac-icon">📄</div>
              <div class="ac-title">Swagger UI</div>
              <div class="ac-desc">Full API explorer</div>
            </a>
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- ══════════ TAB: CUSTOMERS ══════════ -->
  <div class="tab-panel" id="tab-customers">
    <div class="two-col">
      <!-- Customer list -->
      <div class="card" style="grid-column: span 2;">
        <div class="card-header">
          <h2>👥 Customers</h2>
          <div class="flex gap-2">
            <input id="cust-search" type="text" placeholder="Search name / phone…"
              style="padding:6px 12px;border-radius:8px;background:var(--surface2);border:1px solid var(--border);color:var(--text);font-size:0.8rem;width:200px;"
              oninput="searchCustomers(this.value)"/>
            <button class="btn btn-primary btn-sm" onclick="loadCustomers()">↻ Refresh</button>
          </div>
        </div>
        <div class="card-body">
          <div class="table-wrap">
            <table>
              <thead><tr>
                <th>ID</th><th>Name</th><th>Phone</th><th>Language</th>
                <th>Consent</th><th>Active</th><th>Actions</th>
              </tr></thead>
              <tbody id="customers-tbody">
                <tr><td colspan="7"><div class="loading"><span class="spinner"></span>Loading customers…</div></td></tr>
              </tbody>
            </table>
          </div>
          <div id="cust-pagination" class="flex gap-2 mt-3" style="justify-content:flex-end;"></div>
        </div>
      </div>
    </div>

    <!-- Add customer form -->
    <div class="card mt-3">
      <div class="card-header"><h2>➕ Add Customer</h2></div>
      <div class="card-body">
        <div class="form-row">
          <div class="form-group"><label>Full Name *</label><input id="new-name" placeholder="e.g. Rahul Sharma"/></div>
          <div class="form-group"><label>Phone Number * (E.164)</label><input id="new-phone" placeholder="+919876543210"/></div>
        </div>
        <div class="form-row">
          <div class="form-group"><label>Email</label><input id="new-email" type="email" placeholder="rahul@example.com"/></div>
          <div class="form-group"><label>Language</label>
            <select id="new-lang">
              <option value="en">English</option>
              <option value="hi">Hindi</option>
              <option value="mr">Marathi</option>
              <option value="ta">Tamil</option>
              <option value="te">Telugu</option>
            </select>
          </div>
        </div>
        <div class="form-group" style="max-width:200px;"><label>Consent Status</label>
          <select id="new-consent">
            <option value="pending">Pending</option>
            <option value="given">Given</option>
            <option value="revoked">Revoked</option>
          </select>
        </div>
        <button class="btn btn-primary" onclick="createCustomer()">➕ Create Customer</button>
      </div>
    </div>
  </div>

  <!-- ══════════ TAB: CAMPAIGNS ══════════ -->
  <div class="tab-panel" id="tab-campaigns">
    <div class="card mb-3">
      <div class="card-header">
        <h2>📢 Campaigns</h2>
        <button class="btn btn-primary btn-sm" onclick="loadCampaigns()">↻ Refresh</button>
      </div>
      <div class="card-body">
        <div class="table-wrap">
          <table>
            <thead><tr>
              <th>ID</th><th>Name</th><th>Product</th><th>Language</th>
              <th>Status</th><th>Created</th><th>Actions</th>
            </tr></thead>
            <tbody id="campaigns-tbody">
              <tr><td colspan="7"><div class="loading"><span class="spinner"></span>Loading campaigns…</div></td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- Create campaign form -->
    <div class="card">
      <div class="card-header"><h2>➕ Create Campaign</h2></div>
      <div class="card-body">
        <div class="form-row">
          <div class="form-group"><label>Campaign Name *</label><input id="camp-name" placeholder="Summer Health Drive"/></div>
          <div class="form-group"><label>Product / Service Name *</label><input id="camp-product" placeholder="HealthPlus Insurance"/></div>
        </div>
        <div class="form-group"><label>Product Description *</label>
          <textarea id="camp-desc" rows="2" placeholder="Comprehensive health coverage…"></textarea>
        </div>
        <div class="form-row">
          <div class="form-group"><label>Price</label><input id="camp-price" placeholder="₹999/month"/></div>
          <div class="form-group"><label>Language</label>
            <select id="camp-lang">
              <option value="en">English</option>
              <option value="hi">Hindi</option>
              <option value="mr">Marathi</option>
              <option value="ta">Tamil</option>
              <option value="te">Telugu</option>
            </select>
          </div>
        </div>
        <div class="form-group"><label>Benefits *</label>
          <textarea id="camp-benefits" rows="2" placeholder="Cashless hospitalisation, 24x7 support…"></textarea>
        </div>
        <div class="form-group"><label>Target Audience *</label>
          <input id="camp-audience" placeholder="Families aged 25–55"/>
        </div>
        <div class="form-group"><label>Pitch Script *</label>
          <textarea id="camp-script" rows="3" placeholder="Hello, I'm calling about…"></textarea>
        </div>
        <button class="btn btn-primary" onclick="createCampaign()">➕ Create Campaign</button>
      </div>
    </div>
  </div>

  <!-- ══════════ TAB: CALL LOGS ══════════ -->
  <div class="tab-panel" id="tab-calls">
    <div class="card">
      <div class="card-header">
        <h2>📞 Call Logs</h2>
        <div class="flex gap-2">
          <select id="call-status-filter" onchange="loadCalls()"
            style="padding:6px 10px;border-radius:8px;background:var(--surface2);border:1px solid var(--border);color:var(--text);font-size:0.8rem;">
            <option value="">All Statuses</option>
            <option value="queued">Queued</option>
            <option value="in_progress">In Progress</option>
            <option value="completed">Completed</option>
            <option value="failed">Failed</option>
            <option value="no_answer">No Answer</option>
            <option value="cancelled">Cancelled</option>
          </select>
          <button class="btn btn-primary btn-sm" onclick="loadCalls()">↻ Refresh</button>
        </div>
      </div>
      <div class="card-body">
        <div class="table-wrap">
          <table>
            <thead><tr>
              <th>ID</th><th>Customer</th><th>Campaign</th><th>Status</th>
              <th>Outcome</th><th>Sentiment</th><th>Duration</th><th>Transcript</th><th>Created</th>
            </tr></thead>
            <tbody id="calls-tbody">
              <tr><td colspan="9"><div class="loading"><span class="spinner"></span>Loading calls…</div></td></tr>
            </tbody>
          </table>
        </div>
        <div id="calls-pagination" class="flex gap-2 mt-3" style="justify-content:flex-end;"></div>
      </div>
    </div>
  </div>

  <!-- ══════════ TAB: CALLBACKS ══════════ -->
  <div class="tab-panel" id="tab-callbacks">
    <div class="card mb-3">
      <div class="card-header">
        <h2>🔁 Scheduled Callbacks</h2>
        <button class="btn btn-primary btn-sm" onclick="loadCallbacks()">↻ Refresh</button>
      </div>
      <div class="card-body">
        <div class="table-wrap">
          <table>
            <thead><tr>
              <th>ID</th><th>Customer</th><th>Campaign</th>
              <th>Scheduled At</th><th>Status</th><th>Reason</th><th>Actions</th>
            </tr></thead>
            <tbody id="callbacks-tbody">
              <tr><td colspan="7"><div class="loading"><span class="spinner"></span>Loading callbacks…</div></td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-header"><h2>➕ Schedule Callback</h2></div>
      <div class="card-body">
        <div class="form-row">
          <div class="form-group"><label>Customer ID *</label><input id="cb-cust" type="number" placeholder="1"/></div>
          <div class="form-group"><label>Campaign ID *</label><input id="cb-camp" type="number" placeholder="1"/></div>
        </div>
        <div class="form-row">
          <div class="form-group"><label>Scheduled At *</label><input id="cb-time" type="datetime-local"/></div>
          <div class="form-group"><label>Reason</label><input id="cb-reason" placeholder="Customer requested callback"/></div>
        </div>
        <button class="btn btn-primary" onclick="createCallback()">🔁 Schedule Callback</button>
      </div>
    </div>
  </div>

  <!-- ══════════ TAB: TOOLS ══════════ -->
  <div class="tab-panel" id="tab-tools">
    <div class="three-col">
      <!-- Health check -->
      <div class="card">
        <div class="card-header"><h2>❤️ Health Check</h2></div>
        <div class="card-body">
          <button class="btn btn-green" onclick="runHealth()">▶ Run GET /health</button>
          <pre id="health-out" style="margin-top:14px;background:var(--surface2);border-radius:8px;padding:14px;font-size:0.78rem;overflow:auto;max-height:200px;display:none;"></pre>
        </div>
      </div>

      <!-- Analytics -->
      <div class="card">
        <div class="card-header"><h2>📊 Analytics Query</h2></div>
        <div class="card-body">
          <div class="form-group"><label>Campaign ID (blank = all)</label>
            <input id="analytics-camp" type="number" placeholder="Leave blank for global"/>
          </div>
          <button class="btn btn-cyan" onclick="runAnalytics()">▶ Run GET /analytics</button>
          <pre id="analytics-out" style="margin-top:14px;background:var(--surface2);border-radius:8px;padding:14px;font-size:0.78rem;overflow:auto;max-height:200px;display:none;"></pre>
        </div>
      </div>

      <!-- CSV Upload -->
      <div class="card">
        <div class="card-header"><h2>📤 CSV Upload</h2></div>
        <div class="card-body">
          <div class="form-group"><label>Select CSV File</label>
            <input type="file" id="csv-file" accept=".csv"
              style="padding:6px;background:var(--surface2);border:1px solid var(--border);border-radius:8px;color:var(--text);font-size:0.82rem;width:100%;"/>
          </div>
          <button class="btn btn-primary" onclick="uploadCSV()">📤 Upload Customers</button>
          <pre id="csv-out" style="margin-top:14px;background:var(--surface2);border-radius:8px;padding:14px;font-size:0.78rem;overflow:auto;max-height:200px;display:none;"></pre>
        </div>
      </div>

      <!-- Campaign start/stop -->
      <div class="card">
        <div class="card-header"><h2>▶️ Start / Stop Campaign</h2></div>
        <div class="card-body">
          <div class="form-group"><label>Campaign ID</label>
            <input id="ctrl-camp-id" type="number" placeholder="1"/>
          </div>
          <div class="flex gap-2">
            <button class="btn btn-green" onclick="campaignAction('start')">▶ Start</button>
            <button class="btn btn-red"   onclick="campaignAction('stop')">■ Stop</button>
            <button class="btn btn-cyan"  onclick="campaignAction('enqueue')">⏳ Enqueue</button>
            <button class="btn btn-primary" onclick="campaignAction('run')">🚀 Run</button>
          </div>
          <pre id="ctrl-out" style="margin-top:14px;background:var(--surface2);border-radius:8px;padding:14px;font-size:0.78rem;overflow:auto;max-height:200px;display:none;"></pre>
        </div>
      </div>

      <!-- Initiate call -->
      <div class="card">
        <div class="card-header"><h2>📞 Initiate Call</h2></div>
        <div class="card-body">
          <div class="form-group"><label>Call Log ID</label>
            <input id="initiate-call-id" type="number" placeholder="1"/>
          </div>
          <button class="btn btn-primary" onclick="initiateCall()">📞 Initiate Call</button>
          <pre id="initiate-out" style="margin-top:14px;background:var(--surface2);border-radius:8px;padding:14px;font-size:0.78rem;overflow:auto;max-height:200px;display:none;"></pre>
        </div>
      </div>

      <!-- AI Result push -->
      <div class="card">
        <div class="card-header"><h2>🤖 Push AI Result</h2></div>
        <div class="card-body">
          <div class="form-group"><label>Call Log ID</label>
            <input id="ai-call-id" type="number" placeholder="1"/>
          </div>
          <div class="form-group"><label>Intent</label>
            <input id="ai-intent" placeholder="interested"/>
          </div>
          <div class="form-group"><label>Sentiment</label>
            <select id="ai-sentiment">
              <option value="positive">Positive</option>
              <option value="neutral">Neutral</option>
              <option value="negative">Negative</option>
            </select>
          </div>
          <div class="form-group"><label>Final Outcome</label>
            <select id="ai-outcome">
              <option value="interested">Interested</option>
              <option value="not_interested">Not Interested</option>
              <option value="callback_requested">Callback Requested</option>
              <option value="voicemail">Voicemail</option>
            </select>
          </div>
          <button class="btn btn-primary" onclick="pushAIResult()">🤖 Push Result</button>
          <pre id="ai-out" style="margin-top:14px;background:var(--surface2);border-radius:8px;padding:14px;font-size:0.78rem;overflow:auto;max-height:200px;display:none;"></pre>
        </div>
      </div>
    </div>
  </div>

</main>

<div id="toast"></div>

<!-- ══════════ Modal for transcript ══════════ -->
<div id="transcript-modal" style="display:none;position:fixed;inset:0;background:rgba(0,0,0,0.7);z-index:1000;align-items:center;justify-content:center;">
  <div style="background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:28px;max-width:600px;width:90%;position:relative;">
    <button onclick="closeModal()" style="position:absolute;top:14px;right:16px;background:none;border:none;color:var(--muted);font-size:1.2rem;cursor:pointer;">✕</button>
    <h3 style="margin-bottom:16px;font-size:0.95rem;">📝 Call Transcript</h3>
    <pre id="modal-content" style="background:var(--surface2);border-radius:8px;padding:16px;font-size:0.82rem;white-space:pre-wrap;max-height:400px;overflow:auto;"></pre>
  </div>
</div>

<script>
const BASE = '{base}';
let _custPage = 0, _callPage = 0;
const PAGE = 20;

/* ── Toast ── */
function toast(msg, type='info') {{
  const el = document.createElement('div');
  el.className = `toast-item ${{type}}`;
  el.textContent = msg;
  document.getElementById('toast').appendChild(el);
  setTimeout(() => el.remove(), 3500);
}}

/* ── Tabs ── */
function switchTab(name) {{
  document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
  document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
  document.querySelector(`#tab-${{name}}`).classList.add('active');
  event.target.classList.add('active');
  if (name === 'customers') loadCustomers();
  if (name === 'campaigns') loadCampaigns();
  if (name === 'calls') loadCalls();
  if (name === 'callbacks') loadCallbacks();
}}

/* ── API helper ── */
async function api(method, path, body) {{
  const opts = {{ method, headers: {{'Content-Type':'application/json'}} }};
  if (body) opts.body = JSON.stringify(body);
  const r = await fetch(BASE + path, opts);
  return r.json();
}}

/* ── Badges ── */
function statusBadge(s) {{
  const map = {{
    active:'green',draft:'gray',paused:'yellow',completed:'blue',cancelled:'red',
    queued:'yellow',in_progress:'blue',failed:'red',no_answer:'yellow',busy:'yellow',
    scheduled:'blue',missed:'red',
  }};
  return `<span class="badge badge-${{map[s]||'gray'}}">${{s}}</span>`;
}}
function sentimentBadge(s) {{
  const map = {{positive:'green',neutral:'gray',negative:'red',unknown:'gray'}};
  return `<span class="badge badge-${{map[s]||'gray'}}">${{s}}</span>`;
}}
function outcomeBadge(s) {{
  const map = {{interested:'green',not_interested:'red',callback_requested:'blue',voicemail:'yellow',pending:'gray',invalid_number:'red'}};
  return `<span class="badge badge-${{map[s]||'gray'}}">${{s.replace(/_/g,' ')}}</span>`;
}}

/* ── Stats ── */
async function loadStats() {{
  try {{
    const [custs, camps, analytics] = await Promise.all([
      api('GET','/customers?limit=1'),
      api('GET','/campaigns?limit=1'),
      api('GET','/analytics'),
    ]);
    document.getElementById('stat-customers').textContent = custs.total ?? '–';
    const active = (await api('GET','/customers?is_active=true&limit=1')).total;
    document.getElementById('stat-customers-sub').textContent = `${{active}} active`;

    document.getElementById('stat-campaigns').textContent = camps.total ?? '–';
    const activeCamps = (await api('GET','/campaigns?status=active&limit=1')).total;
    document.getElementById('stat-campaigns-sub').textContent = `${{activeCamps}} active`;

    const st = analytics.by_status || {{}};
    document.getElementById('stat-completed').textContent = st.completed ?? 0;
    document.getElementById('stat-completed-sub').textContent = `of ${{analytics.total_calls}} total`;
    document.getElementById('stat-queued').textContent = st.queued ?? 0;
    document.getElementById('stat-failed').textContent = st.failed ?? 0;
    document.getElementById('stat-duration').textContent =
      analytics.avg_duration_seconds != null ? analytics.avg_duration_seconds : '–';
    renderCharts(analytics);
  }} catch(e) {{ toast('Failed to load stats','error'); }}
}}

/* ── Charts ── */
const COLORS = ['#6366f1','#22d3ee','#22c55e','#f59e0b','#ef4444','#a78bfa','#f472b6'];
function renderBarChart(containerId, data) {{
  const el = document.getElementById(containerId);
  if (!el) return;
  const entries = Object.entries(data);
  if (!entries.length) {{ el.innerHTML = '<div class="empty">No data yet</div>'; return; }}
  const max = Math.max(...entries.map(([,v])=>v));
  el.innerHTML = entries.map(([k,v],i) => `
    <div class="bar-row">
      <div class="bar-label">${{k.replace(/_/g,' ')}}</div>
      <div class="bar-track"><div class="bar-fill" style="width:${{max?Math.round(v/max*100):0}}%;background:${{COLORS[i%COLORS.length]}}"></div></div>
      <div class="bar-val" style="color:${{COLORS[i%COLORS.length]}}">${{v}}</div>
    </div>`).join('');
}}

function renderDonut(canvasId, legendId, data) {{
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const entries = Object.entries(data).filter(([,v])=>v>0);
  if (!entries.length) {{ ctx.clearRect(0,0,130,130); return; }}
  const total = entries.reduce((s,[,v])=>s+v,0);
  let start = -Math.PI/2;
  ctx.clearRect(0,0,130,130);
  entries.forEach(([k,v],i) => {{
    const slice = (v/total)*2*Math.PI;
    ctx.beginPath(); ctx.moveTo(65,65);
    ctx.arc(65,65,55,start,start+slice);
    ctx.closePath(); ctx.fillStyle = COLORS[i%COLORS.length]; ctx.fill();
    start += slice;
  }});
  // donut hole
  ctx.beginPath(); ctx.arc(65,65,30,0,2*Math.PI);
  ctx.fillStyle = getComputedStyle(document.documentElement).getPropertyValue('--surface').trim()||'#1a1d27';
  ctx.fill();
  // centre text
  ctx.fillStyle='#e2e8f0'; ctx.font='bold 16px sans-serif'; ctx.textAlign='center'; ctx.textBaseline='middle';
  ctx.fillText(total,65,65);

  document.getElementById(legendId).innerHTML = entries.map(([k,v],i)=>`
    <div class="legend-row">
      <div class="legend-dot" style="background:${{COLORS[i%COLORS.length]}}"></div>
      <span style="color:var(--muted)">${{k}}</span>
      <span style="margin-left:auto;font-weight:700">${{v}}</span>
    </div>`).join('');
}}

function renderCharts(a) {{
  renderBarChart('outcome-chart', a.by_outcome||{{}});
  renderBarChart('status-chart', a.by_status||{{}});
  renderDonut('sentimentChart','sentiment-legend', a.by_sentiment||{{}});
}}

/* ── Customers ── */
async function loadCustomers(skip=0) {{
  _custPage = skip;
  const search = document.getElementById('cust-search')?.value || '';
  const q = search ? `&search=${{encodeURIComponent(search)}}` : '';
  const data = await api('GET',`/customers?skip=${{skip}}&limit=${{PAGE}}${{q}}`);
  const tb = document.getElementById('customers-tbody');
  if (!data.items?.length) {{ tb.innerHTML = '<tr><td colspan="7"><div class="empty">No customers found</div></td></tr>'; return; }}
  tb.innerHTML = data.items.map(c=>`<tr>
    <td>${{c.id}}</td>
    <td><strong>${{c.name}}</strong></td>
    <td><code style="font-size:0.78rem">${{c.phone_number}}</code></td>
    <td>${{c.language_preference}}</td>
    <td>${{statusBadge(c.consent_status)}}</td>
    <td>${{c.is_active ? '✅' : '❌'}}</td>
    <td>
      <button class="btn btn-outline btn-sm" onclick="toggleConsent(${{c.id}},'${{c.consent_status}}')" title="Toggle consent">
        ${{c.consent_status==='given'?'🔒 Revoke':'✅ Give'}} Consent
      </button>
      <button class="btn btn-red btn-sm" onclick="deleteCustomer(${{c.id}})">🗑</button>
    </td>
  </tr>`).join('');
  renderPagination('cust-pagination', data.total, skip, loadCustomers);
}}

function searchCustomers(val) {{
  clearTimeout(window._searchTimer);
  window._searchTimer = setTimeout(() => loadCustomers(0), 350);
}}

async function createCustomer() {{
  const payload = {{
    name: document.getElementById('new-name').value,
    phone_number: document.getElementById('new-phone').value,
    email: document.getElementById('new-email').value || undefined,
    language_preference: document.getElementById('new-lang').value,
    consent_status: document.getElementById('new-consent').value,
  }};
  if (!payload.name || !payload.phone_number) {{ toast('Name and phone are required','error'); return; }}
  const r = await api('POST','/customers', payload);
  if (r.id) {{ toast(`Customer ${{r.name}} created ✅`,'success'); loadCustomers(); loadStats(); }}
  else toast(r.detail||'Error creating customer','error');
}}

async function deleteCustomer(id) {{
  if (!confirm(`Delete customer ${{id}}?`)) return;
  const r = await api('DELETE',`/customers/${{id}}`);
  if (r.success) {{ toast(`Customer ${{id}} deleted`,'success'); loadCustomers(); loadStats(); }}
  else toast(r.detail||'Error','error');
}}

async function toggleConsent(id, current) {{
  const next = current === 'given' ? 'revoked' : 'given';
  const r = await api('PUT',`/customers/${{id}}`, {{consent_status: next}});
  if (r.id) {{ toast(`Consent updated → ${{next}}`,'success'); loadCustomers(); }}
  else toast(r.detail||'Error','error');
}}

/* ── Campaigns ── */
async function loadCampaigns() {{
  const data = await api('GET','/campaigns?limit=100');
  const tb = document.getElementById('campaigns-tbody');
  if (!data.items?.length) {{ tb.innerHTML = '<tr><td colspan="7"><div class="empty">No campaigns yet</div></td></tr>'; return; }}
  tb.innerHTML = data.items.map(c=>`<tr>
    <td>${{c.id}}</td>
    <td><strong>${{c.name}}</strong></td>
    <td>${{c.product_name}}</td>
    <td>${{c.language}}</td>
    <td>${{statusBadge(c.status)}}</td>
    <td>${{new Date(c.created_at).toLocaleDateString()}}</td>
    <td>
      ${{c.status==='draft' ? `<button class="btn btn-green btn-sm" onclick="quickCampaign(${{c.id}},'start')">▶ Start</button>` : ''}}
      ${{c.status==='active' ? `<button class="btn btn-red btn-sm" onclick="quickCampaign(${{c.id}},'stop')">■ Stop</button>
        <button class="btn btn-cyan btn-sm" onclick="quickCampaign(${{c.id}},'run')">🚀 Run</button>` : ''}}
      <button class="btn btn-outline btn-sm" onclick="quickCampaign(${{c.id}},'enqueue')">⏳ Enqueue</button>
      <button class="btn btn-red btn-sm" onclick="deleteCampaign(${{c.id}})">🗑</button>
    </td>
  </tr>`).join('');
}}

async function quickCampaign(id, action) {{
  const r = await api('POST',`/campaigns/${{id}}/${{action}}`);
  if (r.id || r.queued !== undefined || r.status) {{
    toast(`Campaign ${{id}}: ${{action}} ✅`,'success');
    loadCampaigns(); loadStats();
  }} else toast(r.detail||`Error on ${{action}}`,'error');
}}

async function deleteCampaign(id) {{
  if (!confirm(`Delete campaign ${{id}}?`)) return;
  const r = await api('DELETE',`/campaigns/${{id}}`);
  if (r.success) {{ toast(`Campaign ${{id}} deleted`,'success'); loadCampaigns(); loadStats(); }}
  else toast(r.detail||'Error','error');
}}

async function createCampaign() {{
  const payload = {{
    name: document.getElementById('camp-name').value,
    product_name: document.getElementById('camp-product').value,
    product_description: document.getElementById('camp-desc').value,
    price: document.getElementById('camp-price').value || 'TBD',
    benefits: document.getElementById('camp-benefits').value,
    target_audience: document.getElementById('camp-audience').value,
    pitch_script: document.getElementById('camp-script').value,
    language: document.getElementById('camp-lang').value,
  }};
  for (const [k,v] of Object.entries(payload)) {{
    if (!v) {{ toast(`Field "${{k}}" is required`,'error'); return; }}
  }}
  const r = await api('POST','/campaigns', payload);
  if (r.id) {{ toast(`Campaign "${{r.name}}" created ✅`,'success'); loadCampaigns(); loadStats(); }}
  else toast(r.detail||'Error creating campaign','error');
}}

/* ── Calls ── */
async function loadCalls(skip=0) {{
  _callPage = skip;
  const sf = document.getElementById('call-status-filter')?.value;
  const q = sf ? `&call_status=${{sf}}` : '';
  const data = await api('GET',`/calls?skip=${{skip}}&limit=${{PAGE}}${{q}}`);
  const tb = document.getElementById('calls-tbody');
  if (!data.items?.length) {{ tb.innerHTML = '<tr><td colspan="9"><div class="empty">No calls yet</div></td></tr>'; return; }}
  tb.innerHTML = data.items.map(c=>`<tr>
    <td>${{c.id}}</td>
    <td>${{c.customer_id}}</td>
    <td>${{c.campaign_id}}</td>
    <td>${{statusBadge(c.call_status)}}</td>
    <td>${{outcomeBadge(c.final_outcome)}}</td>
    <td>${{sentimentBadge(c.sentiment)}}</td>
    <td>${{c.call_duration_seconds!=null ? c.call_duration_seconds+'s' : '–'}}</td>
    <td>${{c.transcript ?
      `<button class="btn btn-outline btn-sm" onclick="showTranscript(\`${{(c.transcript||'').replace(/`/g,"'")}}\`)">📝 View</button>` :
      '<span class="text-muted">–</span>'}}</td>
    <td style="white-space:nowrap">${{new Date(c.created_at).toLocaleString()}}</td>
  </tr>`).join('');
  renderPagination('calls-pagination', data.total, skip, loadCalls);
}}

/* ── Callbacks ── */
async function loadCallbacks() {{
  const data = await api('GET','/callbacks?limit=100');
  const tb = document.getElementById('callbacks-tbody');
  if (!data.items?.length) {{ tb.innerHTML = '<tr><td colspan="7"><div class="empty">No callbacks scheduled</div></td></tr>'; return; }}
  tb.innerHTML = data.items.map(c=>`<tr>
    <td>${{c.id}}</td>
    <td>${{c.customer_id}}</td>
    <td>${{c.campaign_id}}</td>
    <td style="white-space:nowrap">${{new Date(c.scheduled_at).toLocaleString()}}</td>
    <td>${{statusBadge(c.status)}}</td>
    <td>${{c.reason||'–'}}</td>
    <td>
      ${{c.status==='scheduled'?`<button class="btn btn-green btn-sm" onclick="markCallback(${{c.id}},'completed')">✅ Done</button>
        <button class="btn btn-red btn-sm" onclick="markCallback(${{c.id}},'cancelled')">✕</button>`:''}}
    </td>
  </tr>`).join('');
}}

async function createCallback() {{
  const scheduledAt = document.getElementById('cb-time').value;
  if (!scheduledAt) {{ toast('Scheduled time is required','error'); return; }}
  const payload = {{
    customer_id: parseInt(document.getElementById('cb-cust').value),
    campaign_id: parseInt(document.getElementById('cb-camp').value),
    scheduled_at: new Date(scheduledAt).toISOString(),
    reason: document.getElementById('cb-reason').value || undefined,
  }};
  if (!payload.customer_id || !payload.campaign_id) {{ toast('Customer and Campaign IDs required','error'); return; }}
  const r = await api('POST','/callbacks', payload);
  if (r.id) {{ toast(`Callback #${{r.id}} scheduled ✅`,'success'); loadCallbacks(); }}
  else toast(r.detail||'Error','error');
}}

async function markCallback(id, status) {{
  const r = await api('PUT',`/callbacks/${{id}}`, {{status}});
  if (r.id) {{ toast(`Callback ${{id}} → ${{status}}`,'success'); loadCallbacks(); }}
  else toast(r.detail||'Error','error');
}}

/* ── Pagination ── */
function renderPagination(containerId, total, skip, loader) {{
  const el = document.getElementById(containerId);
  if (!el) return;
  const pages = Math.ceil(total/PAGE);
  const cur = Math.floor(skip/PAGE);
  if (pages <= 1) {{ el.innerHTML=''; return; }}
  el.innerHTML = Array.from({{length:pages}},(_,i)=>
    `<button class="btn btn-sm ${{i===cur?'btn-primary':'btn-outline'}}" onclick="${{loader.name}}(${{i*PAGE}})">${{i+1}}</button>`
  ).join('');
}}

/* ── Tools ── */
async function runHealth() {{
  const r = await api('GET','/health');
  const el = document.getElementById('health-out');
  el.style.display='block'; el.textContent = JSON.stringify(r,null,2);
  toast('Health check OK ✅','success');
}}

async function runAnalytics() {{
  const id = document.getElementById('analytics-camp').value;
  const q = id ? `?campaign_id=${{id}}` : '';
  const r = await api('GET',`/analytics${{q}}`);
  const el = document.getElementById('analytics-out');
  el.style.display='block'; el.textContent = JSON.stringify(r,null,2);
}}

async function uploadCSV() {{
  const file = document.getElementById('csv-file').files[0];
  if (!file) {{ toast('Select a CSV file first','error'); return; }}
  const fd = new FormData(); fd.append('file', file);
  const r = await fetch(BASE+'/customers/upload', {{method:'POST', body:fd}}).then(r=>r.json());
  const el = document.getElementById('csv-out');
  el.style.display='block'; el.textContent = JSON.stringify(r,null,2);
  if (r.created) {{ toast(`${{r.created}} customers imported ✅`,'success'); loadStats(); }}
  else toast(r.detail||'Upload failed','error');
}}

async function campaignAction(action) {{
  const id = document.getElementById('ctrl-camp-id').value;
  if (!id) {{ toast('Enter a campaign ID','error'); return; }}
  const r = await api('POST',`/campaigns/${{id}}/${{action}}`);
  const el = document.getElementById('ctrl-out');
  el.style.display='block'; el.textContent = JSON.stringify(r,null,2);
  if (!r.detail) {{ toast(`Campaign ${{id}}: ${{action}} done ✅`,'success'); loadStats(); }}
  else toast(r.detail,'error');
}}

async function initiateCall() {{
  const id = document.getElementById('initiate-call-id').value;
  if (!id) {{ toast('Enter a call log ID','error'); return; }}
  const r = await api('POST',`/calls/${{id}}/initiate`);
  const el = document.getElementById('initiate-out');
  el.style.display='block'; el.textContent = JSON.stringify(r,null,2);
  if (r.id) {{ toast(`Call ${{id}} initiated ✅`,'success'); loadStats(); }}
  else toast(r.detail||'Error','error');
}}

async function pushAIResult() {{
  const id = document.getElementById('ai-call-id').value;
  if (!id) {{ toast('Enter a call log ID','error'); return; }}
  const payload = {{
    intent: document.getElementById('ai-intent').value || undefined,
    sentiment: document.getElementById('ai-sentiment').value,
    final_outcome: document.getElementById('ai-outcome').value,
  }};
  const r = await api('POST',`/calls/${{id}}/ai-result`, payload);
  const el = document.getElementById('ai-out');
  el.style.display='block'; el.textContent = JSON.stringify(r,null,2);
  if (r.id) {{ toast(`AI result applied to call ${{id}} ✅`,'success'); }}
  else toast(r.detail||'Error','error');
}}

/* ── Modal ── */
function showTranscript(text) {{
  document.getElementById('modal-content').textContent = text;
  document.getElementById('transcript-modal').style.display='flex';
}}
function closeModal() {{
  document.getElementById('transcript-modal').style.display='none';
}}
document.getElementById('transcript-modal').addEventListener('click', function(e) {{
  if (e.target === this) closeModal();
}});

/* ── Auto-refresh every 30s ── */
loadStats();
loadCustomers();
setInterval(loadStats, 30000);
</script>
</body>
</html>"""
    return HTMLResponse(content=html)


# ── Health check ──────────────────────────────────────────────────────────────
@app.get("/health", tags=["Health"], summary="Health check")
def health_check():
    """Returns service status and configuration summary."""
    return {
        "status": "ok",
        "app": settings.app_name,
        "version": settings.app_version,
        "mock_calls": settings.mock_calls,
        "database": settings.database_url,
    }


# ── Global exception handlers ─────────────────────────────────────────────────
@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return JSONResponse(
        status_code=404,
        content={"error": "Not found", "path": str(request.url.path)},
    )


@app.exception_handler(405)
async def method_not_allowed_handler(request: Request, exc):
    return JSONResponse(
        status_code=405,
        content={"error": "Method not allowed", "path": str(request.url.path)},
    )


@app.exception_handler(500)
async def internal_error_handler(request: Request, exc):
    logger.exception("Unhandled internal error on %s", request.url.path)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error. Check server logs."},
    )
