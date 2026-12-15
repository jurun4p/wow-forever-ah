from pathlib import Path

BASE_DIR = Path(r"D:\Project\AhStock")
STATIC_DIR = BASE_DIR / "static"

STYLES_CSS = """/* Base Design Tokens */
:root {
  --bg: #0f131a;
  --panel: #171d28;
  --panel-2: #1e2635;
  --panel-deep: #131823;
  --border: #2a3548;
  --text: #e6edf7;
  --muted: #8b9bb4;
  --accent: #4ea1ff;
  --green: #2ecc71;
  --red: #ff5c5c;
  --amber: #f5b041;
  --horde: #e74c3c;
  --alliance: #3b82f6;
  --blackwater: #f59e0b;
}

/* Base Elements */
* {
  box-sizing: border-box;
}

body {
  margin: 0;
  font-family: Inter, system-ui, -apple-system, sans-serif;
  background: var(--bg);
  color: var(--text);
}

select,
button,
input {
  background: var(--panel-2);
  color: var(--text);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 6px 10px;
  font-size: 0.85rem;
}

button {
  cursor: pointer;
  background: #22324d;
  border-color: #36527d;
}

button:hover {
  background: #2b4063;
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.84rem;
}

th,
td {
  padding: 8px 6px;
  text-align: right;
  border-bottom: 1px solid var(--border);
}

th:first-child,
td:first-child {
  text-align: left;
}

/* Header & Toolbar Components */
.topbar {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  padding: 14px 20px;
  background: var(--panel);
  border-bottom: 1px solid var(--border);
}

.topbar__title {
  margin: 0;
  font-size: 1.15rem;
  font-weight: 600;
}

.toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}

.flip-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: rgba(46, 204, 113, 0.1);
  border: 1px solid rgba(46, 204, 113, 0.35);
  border-radius: 6px;
  padding: 4px 9px;
  font-size: 0.84rem;
  color: #a7f3d0;
  cursor: pointer;
}

.flip-pill__select {
  padding: 2px 6px;
  font-size: 0.8rem;
  background: #142228;
  border-color: rgba(46, 204, 113, 0.35);
}

.toggle-control {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 0.84rem;
  color: var(--muted);
  cursor: pointer;
}

/* Server & Faction Navigation Tabs */
.nav-stack {
  background: #131822;
  border-bottom: 1px solid var(--border);
  padding: 10px 20px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.tab-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.tab-row__label {
  font-size: 0.78rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--muted);
  width: 68px;
}

.tab-btn {
  background: var(--panel);
  color: var(--muted);
  border: 1px solid var(--border);
  border-radius: 7px;
  padding: 6px 13px;
  font-size: 0.85rem;
  font-weight: 500;
  display: flex;
  align-items: center;
  gap: 7px;
  transition: 0.12s ease;
}

.tab-btn:hover {
  color: var(--text);
  background: var(--panel-2);
}

.tab-btn.is-active {
  background: #233859;
  border-color: var(--accent);
  color: #ffffff;
  font-weight: 600;
}

.tab-btn--horde.is-active {
  background: rgba(231, 76, 60, 0.18);
  border-color: var(--horde);
  color: #ffd6d2;
}

.tab-btn--alliance.is-active {
  background: rgba(59, 130, 246, 0.2);
  border-color: var(--alliance);
  color: #dbeafe;
}

.tab-btn--blackwater.is-active {
  background: rgba(245, 158, 11, 0.18);
  border-color: var(--blackwater);
  color: #fef3c7;
}

.faction-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  display: inline-block;
}

.faction-dot--horde { background: var(--horde); }
.faction-dot--alliance { background: var(--alliance); }
.faction-dot--blackwater { background: var(--blackwater); }

.badge {
  background: rgba(255, 255, 255, 0.08);
  padding: 1px 6px;
  border-radius: 999px;
  font-size: 0.75rem;
  color: var(--muted);
}

/* Layout Grids & Cards */
.market-grid {
  display: grid;
  grid-template-columns: 1.28fr 1fr;
  gap: 16px;
  padding: 16px 20px 0 20px;
}

.schedule-section {
  padding: 16px 20px 24px 20px;
}

.schedule-grid {
  display: grid;
  grid-template-columns: 1.15fr 1fr;
  gap: 16px;
  margin-top: 10px;
}

@media (max-width: 1120px) {
  .market-grid,
  .schedule-grid {
    grid-template-columns: 1fr;
  }
}

.card {
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 14px;
}

.card__header {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  margin-bottom: 10px;
}

.card__title {
  font-weight: 600;
  font-size: 0.98rem;
}

.table-scroll {
  overflow-x: auto;
}

/* Sortable Table Headers & Rows */
th.sortable {
  cursor: pointer;
  user-select: none;
  white-space: nowrap;
  transition: color 0.12s ease;
}

th.sortable:hover,
th.sortable.is-sorted {
  color: var(--accent);
}

.sort-arrow {
  display: inline-block;
  margin-left: 4px;
  font-size: 0.72rem;
  opacity: 0.85;
}

tr.mover-row {
  cursor: pointer;
}

tr.mover-row:hover {
  background: var(--panel-2);
}

tr.mover-row.is-selected {
  background: #223552;
}

/* Cross-Faction Panel */
.xfaction-panel {
  background: var(--panel-deep);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 10px 12px;
  margin-bottom: 14px;
}

.xfaction-panel__header {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 6px;
  margin-bottom: 8px;
}

.xfaction-panel__title {
  font-size: 0.84rem;
  font-weight: 600;
}

.xfaction-panel__arb {
  font-size: 0.78rem;
  padding: 3px 8px;
  border-radius: 5px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid var(--border);
}

.xfaction-table th,
.xfaction-table td {
  padding: 6px 5px;
  font-size: 0.8rem;
}

.xfaction-row {
  cursor: pointer;
  transition: background 0.1s ease;
}

.xfaction-row:hover {
  background: var(--panel-2);
}

.xfaction-row.is-active-house {
  background: rgba(78, 161, 255, 0.12);
}

.signal-tag {
  display: inline-block;
  margin-left: 5px;
  padding: 1px 5px;
  border-radius: 4px;
  font-size: 0.67rem;
  font-weight: 700;
  letter-spacing: 0.03em;
  vertical-align: middle;
}

.signal-tag--buy {
  background: rgba(59, 130, 246, 0.22);
  color: #93c5fd;
  border: 1px solid rgba(59, 130, 246, 0.45);
}

.signal-tag--sell {
  background: rgba(46, 204, 113, 0.2);
  color: #86efac;
  border: 1px solid rgba(46, 204, 113, 0.45);
}

/* Charts */
.chart-box {
  position: relative;
  height: 225px;
  margin-bottom: 12px;
}

.chart-box--compact {
  height: 190px;
  margin-bottom: 0;
}

/* 7-Day x 24-Hour Heatmap */
.heatmap-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 3px;
  font-size: 0.74rem;
}

.heatmap-table th {
  text-align: center;
  padding: 3px 2px;
  border: none;
  color: var(--muted);
  font-weight: 500;
}

.heatmap-table th:first-child {
  text-align: left;
  width: 68px;
  padding-left: 4px;
}

.hm-cell {
  height: 28px;
  border-radius: 4px;
  text-align: center;
  vertical-align: middle;
  font-size: 0.68rem;
  font-weight: 600;
  color: rgba(255, 255, 255, 0.88);
  border: 1px solid rgba(255, 255, 255, 0.06);
  cursor: default;
  transition: transform 0.08s ease;
}

.hm-cell:hover {
  transform: scale(1.08);
  border-color: #ffffff;
  z-index: 2;
}

.hm-cell--empty {
  background: #151b26;
  color: #4b5563;
}

.legend-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 0.78rem;
  color: var(--muted);
  margin-top: 8px;
}

.legend-chip {
  padding: 2px 8px;
  border-radius: 4px;
}

.legend-chip--quiet { background: #1c2536; }
.legend-chip--mid { background: rgba(46, 204, 113, 0.35); }
.legend-chip--peak {
  background: rgba(46, 204, 113, 0.85);
  color: #07190e;
  font-weight: 600;
}

.timing-pill {
  display: inline-block;
  padding: 2px 7px;
  border-radius: 5px;
  font-size: 0.78rem;
  font-weight: 600;
}

.timing-pill--buy {
  background: rgba(78, 161, 255, 0.16);
  color: #93c5fd;
  border: 1px solid rgba(78, 161, 255, 0.35);
}

.timing-pill--sell {
  background: rgba(46, 204, 113, 0.16);
  color: #86efac;
  border: 1px solid rgba(46, 204, 113, 0.35);
}

/* Text Utilities */
.muted {
  color: var(--muted);
  font-size: 0.8rem;
}

.pos {
  color: var(--green);
}

.neg {
  color: var(--red);
}

.sub-profit {
  display: block;
  font-size: 0.73rem;
  color: var(--muted);
}

.input-search { width: 175px; }
.input-item-id { width: 105px; }
.cell-center { text-align: center; }
.cell-empty { text-align: center; padding: 20px; }
"""

INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>WoW: Forever Server & Faction AH Terminal</title>
  <link rel="stylesheet" href="/static/styles.css" />
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <script src="/static/app.js" defer></script>
</head>
<body>
  <header class="topbar">
    <h1 class="topbar__title">WoW: Forever AH Market Terminal</h1>
    <div class="toolbar">
      <input id="searchInput" class="input-search" type="text" placeholder="Search item name or ID..." />
      <select id="marketTypeFilter">
        <option value="" selected>All Markets</option>
        <option value="regular">Regular Auctions</option>
        <option value="commodity">Commodities</option>
      </select>
      <select id="windowFilter">
        <option value="6">Last 6h</option>
        <option value="24" selected>Last 24h</option>
        <option value="72">Last 72h</option>
        <option value="168">Last 7d</option>
      </select>
      <label class="flip-pill" title="Filter items where Floor buyout is below after-cut VWAP">
        <input id="flipsOnlyToggle" type="checkbox" />
        <span>Flips Only</span>
        <select id="minFlipMargin" class="flip-pill__select" title="Minimum Net Flip ROI %">
          <option value="0" selected>&gt; 0%</option>
          <option value="10">&gt; 10%</option>
          <option value="25">&gt; 25%</option>
          <option value="50">&gt; 50%</option>
          <option value="100">&gt; 100%</option>
        </select>
      </label>
      <label class="toggle-control">
        <input id="soldOutToggle" type="checkbox" checked /> Show Sold Out (0)
      </label>
      <select id="sortFilter">
        <option value="demand:desc" selected>Sort: Demand/hr (High to Low)</option>
        <option value="flip_pct:desc">Sort: Flip Margin (High to Low)</option>
        <option value="flip_pct:asc">Sort: Flip Margin (Low to High)</option>
        <option value="demand:asc">Sort: Demand/hr (Low to High)</option>
        <option value="floor:asc">Sort: Floor (Low to High)</option>
        <option value="floor:desc">Sort: Floor (High to Low)</option>
        <option value="vwap:desc">Sort: VWAP (High to Low)</option>
        <option value="vwap:asc">Sort: VWAP (Low to High)</option>
        <option value="window_pct:desc">Sort: Window % (High to Low)</option>
        <option value="window_pct:asc">Sort: Window % (Low to High)</option>
        <option value="supply:desc">Sort: Supply (High to Low)</option>
        <option value="supply:asc">Sort: Supply (Low to High)</option>
        <option value="item:asc">Sort: Item (A to Z)</option>
        <option value="item:desc">Sort: Item (Z to A)</option>
      </select>
      <button id="refreshBtn">Refresh</button>
    </div>
  </header>

  <nav class="nav-stack" id="navStack" aria-label="Server Ruleset and Faction">
    <div class="tab-row">
      <span class="tab-row__label">Server</span>
      <div class="tab-row" id="rulesetTabs"></div>
    </div>
    <div class="tab-row">
      <span class="tab-row__label">Faction</span>
      <div class="tab-row" id="factionTabs"></div>
    </div>
  </nav>

  <main class="market-grid">
    <section class="card">
      <div class="card__header">
        <span class="card__title" id="tableTitle">Top Movers</span>
        <span class="muted" id="moversMeta">Net margin after 5% faction / 15% neutral AH cut</span>
      </div>
      <div class="table-scroll">
        <table>
          <thead>
            <tr>
              <th class="sortable" data-sort="item">Item<span class="sort-arrow"></span></th>
              <th class="sortable" data-sort="floor">Floor<span class="sort-arrow"></span></th>
              <th class="sortable" data-sort="vwap">VWAP<span class="sort-arrow"></span></th>
              <th class="sortable" data-sort="flip_pct" title="Net ROI after AH cut if bought at Floor and sold at VWAP">Flip %<span class="sort-arrow"></span></th>
              <th class="sortable" data-sort="window_pct">Window %<span class="sort-arrow"></span></th>
              <th class="sortable" data-sort="supply">Supply<span class="sort-arrow"></span></th>
              <th class="sortable" data-sort="demand">Demand/hr<span class="sort-arrow"></span></th>
            </tr>
          </thead>
          <tbody id="moversBody"></tbody>
        </table>
      </div>
    </section>

    <section class="card">
      <div class="card__header">
        <div>
          <div class="card__title" id="chartTitle">Select an item</div>
          <div class="muted" id="chartSubtitle">Price (VWAP & Floor) vs. Active Supply & Demand Score</div>
        </div>
        <input id="manualItemId" class="input-item-id" type="number" placeholder="Item ID..." />
      </div>

      <div class="xfaction-panel">
        <div class="xfaction-panel__header">
          <span class="xfaction-panel__title" id="xfactionTitle">Cross-Faction Price Comparison</span>
          <span class="xfaction-panel__arb" id="xfactionArbBadge">Select an item to compare factions</span>
        </div>
        <div class="table-scroll">
          <table class="xfaction-table">
            <thead>
              <tr>
                <th>Faction AH (Cut)</th>
                <th>Floor Buyout</th>
                <th>VWAP</th>
                <th>Supply</th>
                <th>Demand/hr</th>
              </tr>
            </thead>
            <tbody id="xfactionBody">
              <tr><td colspan="5" class="muted cell-center">Waiting for item selection...</td></tr>
            </tbody>
          </table>
        </div>
      </div>

      <div class="chart-box">
        <canvas id="priceChart"></canvas>
      </div>
      <div class="chart-box chart-box--compact">
        <canvas id="supplyDemandChart"></canvas>
      </div>
    </section>
  </main>

  <section class="schedule-section">
    <div class="card">
      <div class="card__header">
        <div>
          <div class="card__title" id="scheduleTitle">Weekly AH Activity & Buy / Sell Timing (30-Day History)</div>
          <div class="muted" id="scheduleSubtitle">Local time · Peak demand hours = best time to SELL · Lowest floor & highest supply hours = best time to BUY</div>
        </div>
        <div class="toolbar">
          <select id="scheduleScope">
            <option value="market" selected>Scope: Whole Market</option>
            <option value="item">Scope: Selected Item Only</option>
          </select>
          <select id="scheduleDays">
            <option value="7">Window: 7 Days</option>
            <option value="14">Window: 14 Days</option>
            <option value="30" selected>Window: 30 Days (1 Month)</option>
          </select>
          <select id="heatmapMetric">
            <option value="demand" selected>Heatmap: Demand/hr (Sell Activity)</option>
            <option value="vwap">Heatmap: Avg VWAP (Price Peak)</option>
            <option value="supply">Heatmap: Active Supply (Buy Window)</option>
          </select>
        </div>
      </div>

      <div class="schedule-grid">
        <div class="table-scroll">
          <table class="heatmap-table" id="heatmapTable"></table>
          <div class="legend-bar">
            <span>Intensity:</span>
            <span class="legend-chip legend-chip--quiet">Quiet</span>
            <span class="legend-chip legend-chip--mid">Moderate</span>
            <span class="legend-chip legend-chip--peak">Peak Active</span>
            <span class="muted">Hover any hour cell for exact stats</span>
          </div>
        </div>

        <div class="table-scroll">
          <table>
            <thead>
              <tr>
                <th>Day (7-Day Cycle)</th>
                <th>Best Time to BUY</th>
                <th>Best Time to SELL</th>
                <th>Peak Demand/hr</th>
                <th>Avg VWAP</th>
              </tr>
            </thead>
            <tbody id="dailyScheduleBody"></tbody>
          </table>
        </div>
      </div>
    </div>
  </section>
</body>
</html>
"""

APP_JS = """const STORAGE_KEY = "wow_forever_ah_terminal_state_v5";

function loadSavedState() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    return raw ? JSON.parse(raw) : {};
  } catch {
    return {};
  }
}

const saved = loadSavedState();

let priceChart = null;
let supplyDemandChart = null;
let allServers = [];
let activeRuleset = saved.activeRuleset || null;
let activeFaction = saved.activeFaction || "Horde";
let activeHouseId = null;
let activeServerLabel = "";
let activeAhCutPct = 5;
let activeItem = saved.activeItem || null;
let sortBy = saved.sortBy || "demand";
let sortDir = saved.sortDir || "desc";
let searchTimer = null;

function persistState() {
  try {
    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify({
        activeRuleset,
        activeFaction,
        activeItem,
        sortBy,
        sortDir,
        marketType: document.getElementById("marketTypeFilter").value,
        windowHours: document.getElementById("windowFilter").value,
        flipsOnly: document.getElementById("flipsOnlyToggle").checked,
        minFlipMargin: document.getElementById("minFlipMargin").value,
        includeSoldOut: document.getElementById("soldOutToggle").checked,
        search: document.getElementById("searchInput").value,
        scheduleScope: document.getElementById("scheduleScope").value,
        scheduleDays: document.getElementById("scheduleDays").value,
        heatmapMetric: document.getElementById("heatmapMetric").value
      })
    );
  } catch {
    // Ignore storage errors
  }
}

function restoreFilterControls() {
  if (saved.marketType !== undefined) document.getElementById("marketTypeFilter").value = saved.marketType;
  if (saved.windowHours !== undefined) document.getElementById("windowFilter").value = saved.windowHours;
  if (saved.flipsOnly !== undefined) document.getElementById("flipsOnlyToggle").checked = Boolean(saved.flipsOnly);
  if (saved.minFlipMargin !== undefined) document.getElementById("minFlipMargin").value = saved.minFlipMargin;
  if (saved.includeSoldOut !== undefined) document.getElementById("soldOutToggle").checked = Boolean(saved.includeSoldOut);
  if (saved.search !== undefined) document.getElementById("searchInput").value = saved.search;
  if (saved.scheduleScope !== undefined) document.getElementById("scheduleScope").value = saved.scheduleScope;
  if (saved.scheduleDays !== undefined) document.getElementById("scheduleDays").value = saved.scheduleDays;
  if (saved.heatmapMetric !== undefined) document.getElementById("heatmapMetric").value = saved.heatmapMetric;
}

function formatCopper(copper, allowSigned = false) {
  if (copper === null || copper === undefined || Number.isNaN(Number(copper))) return "-";
  const raw = Number(copper);
  if (!allowSigned && raw <= 0) return "-";
  const sign = raw < 0 ? "-" : (allowSigned && raw > 0 ? "+" : "");
  const val = Math.abs(raw);
  const gold = val / 10000;
  if (gold >= 100) return `${sign}${gold.toFixed(1)}g`;
  if (gold >= 1) return `${sign}${gold.toFixed(2)}g`;
  const silver = Math.floor((val % 10000) / 100);
  const c = Math.floor(val % 100);
  return `${sign}${silver}s ${c}c`;
}

function fmtHourWindow(hour) {
  if (hour === null || hour === undefined) return `<span class="muted">-</span>`;
  const h = Number(hour);
  const start = String(h).padStart(2, "0") + ":00";
  const end = String((h + 1) % 24).padStart(2, "0") + ":00";
  return `${start}–${end}`;
}

function fmtPct(val) {
  if (val === null || val === undefined) return "-";
  const n = Number(val);
  const cls = n > 0 ? "pos" : n < 0 ? "neg" : "";
  const sign = n > 0 ? "+" : "";
  return `<span class="${cls}">${sign}${n.toFixed(2)}%</span>`;
}

function fmtFlipCell(row) {
  const supply = Number(row.latest_supply ?? 0);
  const floor = Number(row.latest_min_copper ?? 0);
  if (supply <= 0 || floor <= 0) return `<span class="muted">-</span>`;

  const margin = Number(row.flip_margin_pct ?? 0);
  const profitCopper = Number(row.net_flip_profit_copper ?? 0);
  const cls = profitCopper > 0 ? "pos" : profitCopper < 0 ? "neg" : "muted";
  const sign = margin > 0 ? "+" : "";
  const profitText = formatCopper(profitCopper, true);
  return `<span class="${cls}">${sign}${margin.toFixed(1)}%</span><span class="sub-profit">${profitText}/ea</span>`;
}

function updateSortUI() {
  document.querySelectorAll("th.sortable").forEach(th => {
    const col = th.dataset.sort;
    const arrow = th.querySelector(".sort-arrow");
    if (col === sortBy) {
      th.classList.add("is-sorted");
      arrow.textContent = sortDir === "asc" ? "▲" : "▼";
    } else {
      th.classList.remove("is-sorted");
      arrow.textContent = "";
    }
  });

  const dropdown = document.getElementById("sortFilter");
  const combo = `${sortBy}:${sortDir}`;
  if ([...dropdown.options].some(o => o.value === combo)) {
    dropdown.value = combo;
  }
}

function setSort(column, direction = null) {
  if (direction) {
    sortBy = column;
    sortDir = direction;
  } else if (sortBy === column) {
    sortDir = sortDir === "desc" ? "asc" : "desc";
  } else {
    sortBy = column;
    sortDir = (column === "item" || column === "floor") ? "asc" : "desc";
  }
  updateSortUI();
  persistState();
  loadTopMovers(true);
}

async function loadServers() {
  const res = await fetch("/api/servers");
  allServers = await res.json();

  const rulesetEl = document.getElementById("rulesetTabs");
  const factionEl = document.getElementById("factionTabs");
  rulesetEl.innerHTML = "";
  factionEl.innerHTML = "";

  if (!allServers.length) {
    rulesetEl.innerHTML = `<span class="muted">No server snapshots yet. Run forever_ah_fetcher.py first.</span>`;
    return;
  }

  const rulesets = [...new Set(allServers.map(s => s.ruleset))];
  if (!activeRuleset || !rulesets.includes(activeRuleset)) {
    activeRuleset = rulesets[0];
  }

  renderTabs();
  persistState();
  await loadTopMovers(true);
  await loadActivitySchedule();
}

function renderTabs() {
  const rulesetEl = document.getElementById("rulesetTabs");
  const factionEl = document.getElementById("factionTabs");
  rulesetEl.innerHTML = "";
  factionEl.innerHTML = "";

  const rulesets = [...new Set(allServers.map(s => s.ruleset))];
  rulesets.forEach(rs => {
    const count = allServers.filter(s => s.ruleset === rs).length;
    const btn = document.createElement("button");
    btn.className = "tab-btn" + (rs === activeRuleset ? " is-active" : "");
    btn.innerHTML = `<span>${rs}</span><span class="badge">${count} AH</span>`;
    btn.addEventListener("click", () => {
      activeRuleset = rs;
      renderTabs();
      persistState();
      loadTopMovers(true);
      loadActivitySchedule();
    });
    rulesetEl.appendChild(btn);
  });

  const housesInRuleset = allServers.filter(s => s.ruleset === activeRuleset);
  if (!housesInRuleset.some(h => h.faction === activeFaction)) {
    activeFaction = housesInRuleset[0].faction;
  }

  housesInRuleset.forEach(h => {
    const fLower = h.faction.toLowerCase();
    const isActive = h.faction === activeFaction;
    if (isActive) {
      activeHouseId = h.house_id;
      activeServerLabel = `${h.ruleset} · ${h.faction}`;
      activeAhCutPct = h.ah_cut_pct ?? 5;
    }

    const btn = document.createElement("button");
    btn.className = `tab-btn tab-btn--${fLower}` + (isActive ? " is-active" : "");
    btn.innerHTML = `
      <span class="faction-dot faction-dot--${fLower}"></span>
      <span>${h.faction} AH</span>
      <span class="badge">#${h.house_id} · ${h.distinct_items.toLocaleString()}</span>
    `;
    btn.addEventListener("click", () => {
      activeFaction = h.faction;
      activeHouseId = h.house_id;
      activeServerLabel = `${h.ruleset} · ${h.faction}`;
      activeAhCutPct = h.ah_cut_pct ?? 5;
      renderTabs();
      persistState();
      loadTopMovers(true);
      loadActivitySchedule();
    });
    factionEl.appendChild(btn);
  });
}

async function loadTopMovers(preserveSelectedItem = false) {
  if (activeHouseId === null) return;
  document.getElementById("tableTitle").textContent = `${activeServerLabel} — Top Movers`;
  document.getElementById("moversMeta").textContent = `Net margin after ${activeAhCutPct}% ${activeFaction} AH cut`;

  const mType = document.getElementById("marketTypeFilter").value;
  const hours = document.getElementById("windowFilter").value;
  const flipsOnly = document.getElementById("flipsOnlyToggle").checked;
  const minFlipMargin = document.getElementById("minFlipMargin").value;
  const includeSoldOut = document.getElementById("soldOutToggle").checked;
  const search = document.getElementById("searchInput").value.trim();

  const qs = new URLSearchParams({
    house_id: String(activeHouseId),
    hours,
    flips_only: String(flipsOnly),
    min_flip_pct: minFlipMargin,
    include_sold_out: String(includeSoldOut),
    sort_by: sortBy,
    sort_dir: sortDir,
    limit: "50"
  });
  if (mType) qs.set("market_type", mType);
  if (search) qs.set("search", search);

  const res = await fetch(`/api/top-movers?${qs.toString()}`);
  const rows = await res.json();
  const tbody = document.getElementById("moversBody");
  tbody.innerHTML = "";

  if (!rows.length) {
    tbody.innerHTML = `<tr><td colspan="7" class="muted cell-empty">No items found in ${activeServerLabel} for this filter.</td></tr>`;
    return;
  }

  rows.forEach((r, idx) => {
    const isSoldOut = Number(r.latest_supply ?? 0) === 0;
    const floorText = isSoldOut ? `<span class="neg">SOLD OUT</span>` : formatCopper(r.latest_min_copper);
    const supplyText = isSoldOut ? `<span class="neg">0</span>` : Number(r.latest_supply ?? 0).toLocaleString();

    const tr = document.createElement("tr");
    tr.className = "mover-row";
    tr.dataset.itemId = r.item_id;
    tr.dataset.marketType = r.market_type;
    tr.innerHTML = `
      <td><strong>${r.item_name}</strong> <span class="muted">#${r.item_id}</span></td>
      <td>${floorText}</td>
      <td>${formatCopper(r.latest_vwap_copper)}</td>
      <td>${fmtFlipCell(r)}</td>
      <td>${fmtPct(r.window_price_pct)}</td>
      <td>${supplyText}</td>
      <td>${Number(r.total_demand_score ?? 0).toFixed(2)}</td>
    `;
    tr.addEventListener("click", () => selectItem(r.item_id, r.market_type, tr));
    tbody.appendChild(tr);

    if (preserveSelectedItem && activeItem && activeItem.itemId === r.item_id) {
      selectItem(r.item_id, r.market_type, tr);
    } else if (idx === 0 && (!preserveSelectedItem || !activeItem)) {
      selectItem(r.item_id, r.market_type, tr);
    }
  });

  if (preserveSelectedItem && activeItem && !rows.some(r => r.item_id === activeItem.itemId)) {
    selectItem(activeItem.itemId, activeItem.marketType, null);
  }
}

async function loadCrossFactionComparison(itemId, marketType) {
  if (!activeRuleset || !itemId) return;
  document.getElementById("xfactionTitle").textContent = `${activeRuleset} Ruleset — Cross-Faction Comparison`;

  const qs = new URLSearchParams({
    ruleset: activeRuleset,
    market_type: marketType
  });
  const res = await fetch(`/api/item/${itemId}/cross-faction?${qs.toString()}`);
  const data = await res.json();
  const houses = data.houses || [];
  const arb = data.arbitrage;
  const arbEl = document.getElementById("xfactionArbBadge");

  if (arb && arb.net_profit_copper > 0) {
    arbEl.innerHTML = `<span class="pos">Best Spread: Buy ${arb.buy_faction} (${formatCopper(arb.buy_floor_copper)}) → Sell ${arb.sell_faction} (${formatCopper(arb.sell_vwap_copper)}, -${arb.sell_cut_pct}% cut) = <strong>+${arb.roi_pct.toFixed(1)}% (${formatCopper(arb.net_profit_copper, true)}/ea)</strong></span>`;
  } else if (arb) {
    arbEl.innerHTML = `<span class="muted">No positive cross-faction spread after ${arb.sell_cut_pct}% AH cut (${formatCopper(arb.net_profit_copper, true)}/ea)</span>`;
  } else {
    arbEl.innerHTML = `<span class="muted">Insufficient active listings across factions</span>`;
  }

  const tbody = document.getElementById("xfactionBody");
  tbody.innerHTML = "";

  houses.forEach(h => {
    const fLower = h.faction.toLowerCase();
    const isCurrentHouse = h.house_id === activeHouseId;
    const isBestBuy = arb && arb.buy_house_id === h.house_id && h.supply > 0;
    const isBestSell = arb && arb.sell_house_id === h.house_id && h.vwap_copper > 0;

    const buyBadge = isBestBuy ? `<span class="signal-tag signal-tag--buy">BEST BUY</span>` : "";
    const sellBadge = isBestSell ? `<span class="signal-tag signal-tag--sell">BEST SELL</span>` : "";

    const floorCell = !h.has_data
      ? `<span class="muted">No data</span>`
      : (h.supply <= 0 || h.min_price_copper <= 0
          ? `<span class="neg">SOLD OUT</span>`
          : `${formatCopper(h.min_price_copper)}${buyBadge}`);

    const vwapCell = (!h.has_data || h.vwap_copper <= 0)
      ? `<span class="muted">-</span>`
      : `${formatCopper(h.vwap_copper)}${sellBadge}`;

    const supplyCell = !h.has_data
      ? `<span class="muted">-</span>`
      : (h.supply <= 0 ? `<span class="neg">0</span>` : Number(h.supply).toLocaleString());

    const demandCell = !h.has_data
      ? `<span class="muted">-</span>`
      : Number(h.demand_score ?? 0).toFixed(2);

    const tr = document.createElement("tr");
    tr.className = "xfaction-row" + (isCurrentHouse ? " is-active-house" : "");
    tr.title = `Click to switch active tab to ${h.ruleset} · ${h.faction} (#${h.house_id})`;
    tr.innerHTML = `
      <td>
        <span class="faction-dot faction-dot--${fLower}"></span>
        <strong>${h.faction}</strong>
        <span class="muted">(${h.ah_cut_pct}% cut)</span>
      </td>
      <td>${floorCell}</td>
      <td>${vwapCell}</td>
      <td>${supplyCell}</td>
      <td>${demandCell}</td>
    `;
    tr.addEventListener("click", () => {
      if (h.house_id !== activeHouseId) {
        activeFaction = h.faction;
        activeHouseId = h.house_id;
        activeServerLabel = `${h.ruleset} · ${h.faction}`;
        activeAhCutPct = h.ah_cut_pct;
        renderTabs();
        persistState();
        loadTopMovers(true);
        loadActivitySchedule();
      }
    });
    tbody.appendChild(tr);
  });
}

async function selectItem(itemId, marketType, trEl = null) {
  activeItem = { itemId, marketType };
  persistState();
  document.querySelectorAll("tr.mover-row").forEach(el => el.classList.remove("is-selected"));
  if (trEl) trEl.classList.add("is-selected");

  loadCrossFactionComparison(itemId, marketType);

  const qs = new URLSearchParams({
    house_id: String(activeHouseId),
    market_type: marketType,
    limit: "120"
  });
  const res = await fetch(`/api/item/${itemId}/history?${qs.toString()}`);
  const data = await res.json();
  const pts = data.points || [];
  const latestPt = pts.length ? pts[pts.length - 1] : null;
  const latestFloorStr = latestPt && latestPt.supply > 0 ? formatCopper(latestPt.min_price_copper) : "SOLD OUT";

  document.getElementById("chartTitle").textContent = `${data.item_name} · ${data.server_label}`;
  document.getElementById("chartSubtitle").textContent = `${pts.length} snapshots · Latest floor: ${latestFloorStr} · AH cut: ${data.ah_cut_pct}%`;

  if (document.getElementById("scheduleScope").value === "item") {
    loadActivitySchedule();
  }

  const labels = pts.map(p => p.utc_time.slice(5, 16).replace("T", " "));
  const vwapGold = pts.map(p => Number((p.vwap_copper / 10000).toFixed(3)));
  const minGold = pts.map(p => (p.supply > 0 && p.min_price_copper > 0 ? Number((p.min_price_copper / 10000).toFixed(3)) : null));
  const supplyVals = pts.map(p => p.supply);
  const demandVals = pts.map(p => p.demand_score ?? 0);

  if (priceChart) priceChart.destroy();
  priceChart = new Chart(document.getElementById("priceChart"), {
    type: "line",
    data: {
      labels,
      datasets: [
        { label: "VWAP (Gold)", data: vwapGold, borderColor: "#4ea1ff", tension: 0.2, pointRadius: 2 },
        { label: "Floor Buyout (Gold)", data: minGold, borderColor: "#f5b041", borderDash: [4, 4], tension: 0.2, pointRadius: 2 }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { labels: { color: "#e6edf7" } } },
      scales: {
        x: { ticks: { color: "#8b9bb4" }, grid: { color: "#232d3f" } },
        y: { ticks: { color: "#8b9bb4" }, grid: { color: "#232d3f" } }
      }
    }
  });

  if (supplyDemandChart) supplyDemandChart.destroy();
  supplyDemandChart = new Chart(document.getElementById("supplyDemandChart"), {
    type: "bar",
    data: {
      labels,
      datasets: [
        { label: "Active Supply", data: supplyVals, backgroundColor: "rgba(78, 161, 255, 0.35)", yAxisID: "y" },
        { type: "line", label: "Demand Score (/hr)", data: demandVals, borderColor: "#2ecc71", tension: 0.2, pointRadius: 2, yAxisID: "y1" }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { labels: { color: "#e6edf7" } } },
      scales: {
        x: { ticks: { color: "#8b9bb4" }, grid: { color: "#232d3f" } },
        y: { type: "linear", position: "left", ticks: { color: "#8b9bb4" }, grid: { color: "#232d3f" } },
        y1: { type: "linear", position: "right", ticks: { color: "#2ecc71" }, grid: { drawOnChartArea: false } }
      }
    }
  });
}

async function loadActivitySchedule() {
  if (activeHouseId === null) return;
  const days = document.getElementById("scheduleDays").value;
  const scope = document.getElementById("scheduleScope").value;
  const metric = document.getElementById("heatmapMetric").value;
  const mType = document.getElementById("marketTypeFilter").value;

  const qs = new URLSearchParams({
    house_id: String(activeHouseId),
    days
  });
  if (mType) qs.set("market_type", mType);
  if (scope === "item" && activeItem && activeItem.itemId) {
    qs.set("item_id", String(activeItem.itemId));
  }

  const scopeLabel = (scope === "item" && activeItem) ? `Item #${activeItem.itemId}` : "All Listed Items";
  document.getElementById("scheduleTitle").textContent = `${activeServerLabel} — Weekly AH Activity & Buy / Sell Timing (${days}-Day History · ${scopeLabel})`;

  const res = await fetch(`/api/activity-schedule?${qs.toString()}`);
  const data = await res.json();
  const cells = data.cells || [];
  const summary = data.daily_summary || [];

  const gridMap = {};
  let maxVal = 0;
  cells.forEach(c => {
    const key = `${c.dow}:${c.hour_local}`;
    gridMap[key] = c;
    const val = metric === "vwap" ? (c.avg_vwap_copper || 0) :
                metric === "supply" ? (c.avg_supply || 0) :
                (c.avg_demand_hr || 0);
    if (val > maxVal) maxVal = val;
  });

  const shortDays = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
  const hmTable = document.getElementById("heatmapTable");
  let headHtml = "<thead><tr><th>Day</th>";
  for (let h = 0; h < 24; h++) {
    headHtml += `<th>${String(h).padStart(2, "0")}</th>`;
  }
  headHtml += "</tr></thead>";

  let bodyHtml = "<tbody>";
  for (let d = 0; d < 7; d++) {
    bodyHtml += `<tr><th>${shortDays[d]}</th>`;
    for (let h = 0; h < 24; h++) {
      const cell = gridMap[`${d}:${h}`];
      if (!cell) {
        bodyHtml += `<td class="hm-cell hm-cell--empty" title="${shortDays[d]} ${String(h).padStart(2, "0")}:00 — No data yet">-</td>`;
        continue;
      }
      const val = metric === "vwap" ? (cell.avg_vwap_copper || 0) :
                  metric === "supply" ? (cell.avg_supply || 0) :
                  (cell.avg_demand_hr || 0);
      const ratio = maxVal > 0 ? Math.min(1, val / maxVal) : 0;

      const bg = metric === "supply"
        ? `rgba(59, 130, 246, ${(0.12 + ratio * 0.78).toFixed(2)})`
        : `rgba(46, 204, 113, ${(0.12 + ratio * 0.78).toFixed(2)})`;
      const textColor = ratio > 0.65 ? "#06140c" : "#e6edf7";
      const displayNum = metric === "vwap"
        ? (val >= 10000 ? `${Math.round(val / 10000)}g` : "")
        : (val >= 1000 ? `${(val / 1000).toFixed(0)}k` : (val > 0 ? Math.round(val) : "0"));

      const tip = `${shortDays[d]} ${String(h).padStart(2, "0")}:00–${String((h + 1) % 24).padStart(2, "0")}:00 (${cell.sample_polls} polls)\\n`
                + `Demand/hr: ${cell.avg_demand_hr} | Cleared: ${cell.avg_cleared_units}\\n`
                + `Avg Floor: ${formatCopper(cell.avg_floor_copper)} | Avg VWAP: ${formatCopper(cell.avg_vwap_copper)}\\n`
                + `Avg Supply: ${Number(cell.avg_supply || 0).toLocaleString()}`;

      bodyHtml += `<td class="hm-cell" style="background:${bg}; color:${textColor};" title="${tip}">${displayNum}</td>`;
    }
    bodyHtml += "</tr>";
  }
  bodyHtml += "</tbody>";
  hmTable.innerHTML = headHtml + bodyHtml;

  const schedBody = document.getElementById("dailyScheduleBody");
  schedBody.innerHTML = "";
  summary.forEach(row => {
    const tr = document.createElement("tr");
    if (!row.samples) {
      tr.innerHTML = `
        <td><strong>${row.day_name}</strong></td>
        <td colspan="4" class="muted cell-center">Waiting for ${row.day_name} snapshots...</td>
      `;
    } else {
      tr.innerHTML = `
        <td><strong>${row.day_name}</strong> <span class="muted">(${row.samples}p)</span></td>
        <td><span class="timing-pill timing-pill--buy">${fmtHourWindow(row.best_buy_hour)}</span><span class="sub-profit">Floor ${formatCopper(row.best_buy_floor_copper)} · Sup ${Number(row.best_buy_supply).toLocaleString()}</span></td>
        <td><span class="timing-pill timing-pill--sell">${fmtHourWindow(row.best_sell_hour)}</span><span class="sub-profit">VWAP ${formatCopper(row.best_sell_vwap_copper)}</span></td>
        <td class="pos"><strong>${Number(row.peak_demand_hr ?? 0).toFixed(1)}</strong>/hr</td>
        <td>${formatCopper(row.avg_vwap_copper)}</td>
      `;
    }
    schedBody.appendChild(tr);
  });
}

document.querySelectorAll("th.sortable").forEach(th => {
  th.addEventListener("click", () => setSort(th.dataset.sort));
});

document.getElementById("sortFilter").addEventListener("change", (e) => {
  const [col, dir] = e.target.value.split(":");
  setSort(col, dir);
});

document.getElementById("marketTypeFilter").addEventListener("change", () => {
  persistState();
  loadTopMovers(true);
  loadActivitySchedule();
});
document.getElementById("windowFilter").addEventListener("change", () => {
  persistState();
  loadTopMovers(true);
});
document.getElementById("flipsOnlyToggle").addEventListener("change", (e) => {
  if (e.target.checked && sortBy === "demand") {
    setSort("flip_pct", "desc");
    return;
  }
  persistState();
  loadTopMovers(true);
});
document.getElementById("minFlipMargin").addEventListener("change", () => {
  document.getElementById("flipsOnlyToggle").checked = true;
  persistState();
  loadTopMovers(true);
});
document.getElementById("soldOutToggle").addEventListener("change", () => {
  persistState();
  loadTopMovers(true);
});
document.getElementById("scheduleScope").addEventListener("change", () => {
  persistState();
  loadActivitySchedule();
});
document.getElementById("scheduleDays").addEventListener("change", () => {
  persistState();
  loadActivitySchedule();
});
document.getElementById("heatmapMetric").addEventListener("change", () => {
  persistState();
  loadActivitySchedule();
});
document.getElementById("refreshBtn").addEventListener("click", () => loadServers());
document.getElementById("searchInput").addEventListener("input", () => {
  persistState();
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => loadTopMovers(true), 250);
});
document.getElementById("manualItemId").addEventListener("keydown", (e) => {
  if (e.key === "Enter" && e.target.value) {
    const mType = document.getElementById("marketTypeFilter").value || "regular";
    selectItem(Number(e.target.value), mType);
  }
});

restoreFilterControls();
updateSortUI();
loadServers();
"""

MARKET_DASHBOARD_PY = """import os
import sqlite3
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, Query
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
import uvicorn

DB_PATH = os.getenv("MARKET_DB_PATH", r"D:\\Project\\AhStock\\forever_market.db")
DEFAULT_REGION = os.getenv("WOW_REGION", "us").lower()
STATIC_DIR = Path(__file__).parent / "static"

HOUSE_META = {
    0: {"ruleset": "Legacy", "faction": "Combined", "order": 99},
    110: {"ruleset": "PvP", "faction": "Alliance", "order": 1},
    113: {"ruleset": "PvP", "faction": "Horde", "order": 1},
    116: {"ruleset": "PvP", "faction": "Blackwater", "order": 1},
    111: {"ruleset": "Normal", "faction": "Alliance", "order": 2},
    114: {"ruleset": "Normal", "faction": "Horde", "order": 2},
    117: {"ruleset": "Normal", "faction": "Blackwater", "order": 2},
    119: {"ruleset": "RP", "faction": "Alliance", "order": 3},
    120: {"ruleset": "RP", "faction": "Horde", "order": 3},
    121: {"ruleset": "RP", "faction": "Blackwater", "order": 3},
    123: {"ruleset": "RP-PvP", "faction": "Alliance", "order": 4},
    124: {"ruleset": "RP-PvP", "faction": "Horde", "order": 4},
    125: {"ruleset": "RP-PvP", "faction": "Blackwater", "order": 4},
    112: {"ruleset": "Hardcore", "faction": "Alliance", "order": 5},
    115: {"ruleset": "Hardcore", "faction": "Horde", "order": 5},
    118: {"ruleset": "Hardcore", "faction": "Blackwater", "order": 5},
}

BLACKWATER_HOUSE_IDS = {116, 117, 118, 121, 125}

app = FastAPI(title="WoW: Forever Server & Faction AH Terminal")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.executescript(
        \"\"\"
        CREATE TABLE IF NOT EXISTS poll_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            observed_at_utc TEXT NOT NULL,
            observed_ts INTEGER NOT NULL,
            region TEXT NOT NULL,
            ruleset_id INTEGER NOT NULL,
            houses_json TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS market_snapshots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            poll_id INTEGER NOT NULL REFERENCES poll_runs(id) ON DELETE CASCADE,
            observed_ts INTEGER NOT NULL,
            region TEXT NOT NULL,
            ruleset_id INTEGER NOT NULL,
            house_id INTEGER NOT NULL DEFAULT 0,
            item_id INTEGER NOT NULL,
            market_type TEXT NOT NULL CHECK (market_type IN ('regular', 'commodity')),
            supply INTEGER NOT NULL,
            listings INTEGER NOT NULL,
            min_price_copper INTEGER NOT NULL,
            vwap_copper REAL NOT NULL,
            price_delta_pct REAL,
            supply_delta INTEGER,
            estimated_cleared_qty INTEGER,
            demand_score REAL
        );

        CREATE TABLE IF NOT EXISTS item_metadata (
            item_id INTEGER PRIMARY KEY,
            name TEXT,
            updated_ts INTEGER
        );
        \"\"\"
    )
    cols = {r[1] for r in conn.execute("PRAGMA table_info(market_snapshots)").fetchall()}
    if "house_id" not in cols:
        conn.execute("ALTER TABLE market_snapshots ADD COLUMN house_id INTEGER NOT NULL DEFAULT 0;")
    return conn


@app.get("/api/servers")
def list_servers(region: str = DEFAULT_REGION):
    with get_conn() as conn:
        rows = conn.execute(
            \"\"\"
            SELECT
                house_id,
                COUNT(DISTINCT item_id) AS distinct_items,
                MAX(observed_ts) AS last_seen_ts
            FROM market_snapshots
            WHERE region = ?
            GROUP BY house_id
            ORDER BY house_id ASC
            \"\"\",
            (region.lower(),),
        ).fetchall()

    result = []
    for r in rows:
        hid = r["house_id"]
        meta = HOUSE_META.get(hid, {"ruleset": f"House #{hid}", "faction": "Unknown", "order": 50})
        result.append(
            {
                "house_id": hid,
                "ruleset": meta["ruleset"],
                "faction": meta["faction"],
                "order": meta["order"],
                "ah_cut_pct": 15 if hid in BLACKWATER_HOUSE_IDS else 5,
                "label": f"{meta['ruleset']} · {meta['faction']}",
                "distinct_items": r["distinct_items"],
                "last_seen_ts": r["last_seen_ts"],
            }
        )

    result.sort(key=lambda x: (x["order"], {"Horde": 1, "Alliance": 2, "Blackwater": 3}.get(x["faction"], 9)))
    return result


@app.get("/api/top-movers")
def top_movers(
    house_id: int = Query(default=114),
    region: str = DEFAULT_REGION,
    market_type: Optional[str] = Query(default=None, pattern="^(regular|commodity)$"),
    hours: int = Query(default=24, ge=1, le=720),
    include_sold_out: bool = Query(default=True),
    flips_only: bool = Query(default=False),
    min_flip_pct: float = Query(default=0.0, ge=-100.0, le=10000.0),
    sort_by: str = Query(
        default="demand",
        pattern="^(item|floor|vwap|flip_pct|window_pct|supply|demand|price_change|supply_drop)$",
    ),
    sort_dir: str = Query(default="desc", pattern="^(asc|desc)$"),
    search: str = Query(default=""),
    limit: int = Query(default=50, ge=1, le=250),
):
    net_multiplier = 0.85 if house_id in BLACKWATER_HOUSE_IDS else 0.95

    with get_conn() as conn:
        latest_row = conn.execute(
            \"\"\"
            SELECT MAX(observed_ts) AS max_ts
            FROM market_snapshots
            WHERE region = ? AND house_id = ?
            \"\"\",
            (region.lower(), house_id),
        ).fetchone()

        max_ts = latest_row["max_ts"] if latest_row and latest_row["max_ts"] else 0
        if not max_ts:
            return []
        cutoff_ts = max_ts - (hours * 3600)

        filters = ["s.region = ?", "s.house_id = ?", "s.observed_ts >= ?"]
        params: list = [region.lower(), house_id, cutoff_ts]

        if market_type:
            filters.append("s.market_type = ?")
            params.append(market_type)

        where_clause = " AND ".join(filters)

        outer_conditions = []
        if search.strip():
            term = search.strip()
            if term.isdigit():
                outer_conditions.append("(c.item_id = ? OR LOWER(c.item_name) LIKE ?)")
                params.extend([int(term), f"%{term.lower()}%"])
            else:
                outer_conditions.append("LOWER(c.item_name) LIKE ?")
                params.append(f"%{term.lower()}%")

        if flips_only:
            outer_conditions.append("c.latest_supply > 0")
            outer_conditions.append("c.latest_min_copper > 0")
            outer_conditions.append("c.net_flip_profit_copper > 0")
            if min_flip_pct > 0:
                outer_conditions.append("c.flip_margin_pct >= ?")
                params.append(min_flip_pct)

        outer_where = f"WHERE {' AND '.join(outer_conditions)}" if outer_conditions else ""
        having_clause = "" if (include_sold_out and not flips_only) else "HAVING MAX(CASE WHEN rn_desc = 1 THEN supply END) > 0"

        direction = "ASC" if sort_dir.lower() == "asc" else "DESC"
        order_expr_map = {
            "item": f"LOWER(c.item_name) {direction}, c.item_id {direction}",
            "floor": f"c.latest_min_copper {direction}, c.total_demand_score DESC",
            "vwap": f"c.latest_vwap_copper {direction}, c.total_demand_score DESC",
            "flip_pct": f"c.flip_margin_pct {direction}, c.net_flip_profit_copper DESC",
            "window_pct": f"c.window_price_pct {direction}, c.total_demand_score DESC",
            "supply": f"c.latest_supply {direction}, c.total_demand_score DESC",
            "demand": f"c.total_demand_score {direction}, c.latest_vwap_copper DESC",
            "price_change": f"ABS(COALESCE(c.window_price_pct, 0)) {direction}, c.total_demand_score DESC",
            "supply_drop": f"c.net_supply_delta {direction}, c.total_demand_score DESC",
        }
        order_clause = order_expr_map[sort_by]

        sql = f\"\"\"
            WITH windowed AS (
                SELECT
                    s.*,
                    ROW_NUMBER() OVER (
                        PARTITION BY s.item_id, s.market_type
                        ORDER BY s.observed_ts DESC
                    ) AS rn_desc,
                    ROW_NUMBER() OVER (
                        PARTITION BY s.item_id, s.market_type
                        ORDER BY s.observed_ts ASC
                    ) AS rn_asc
                FROM market_snapshots s
                WHERE {where_clause}
            ),
            agg AS (
                SELECT
                    item_id,
                    market_type,
                    ROUND(SUM(COALESCE(demand_score, 0)), 2) AS total_demand_score,
                    SUM(COALESCE(estimated_cleared_qty, 0)) AS total_cleared_qty,
                    SUM(COALESCE(supply_delta, 0)) AS net_supply_delta,
                    MIN(min_price_copper) AS min_price_window,
                    MAX(vwap_copper) AS max_vwap_window,
                    MAX(CASE WHEN rn_desc = 1 THEN vwap_copper END) AS latest_vwap_copper,
                    MAX(CASE WHEN rn_desc = 1 THEN min_price_copper END) AS latest_min_copper,
                    MAX(CASE WHEN rn_desc = 1 THEN supply END) AS latest_supply,
                    MAX(CASE WHEN rn_desc = 1 THEN price_delta_pct END) AS latest_price_delta_pct,
                    MAX(CASE WHEN rn_asc = 1 THEN vwap_copper END) AS first_vwap_copper
                FROM windowed
                GROUP BY item_id, market_type
                {having_clause}
            ),
            calc AS (
                SELECT
                    a.*,
                    COALESCE(m.name, 'Item #' || a.item_id) AS item_name,
                    CASE
                        WHEN a.first_vwap_copper > 0
                        THEN ROUND(((a.latest_vwap_copper - a.first_vwap_copper) / a.first_vwap_copper) * 100.0, 2)
                        ELSE 0.0
                    END AS window_price_pct,
                    CASE
                        WHEN a.latest_supply > 0 AND a.latest_min_copper > 0 AND a.latest_vwap_copper > 0
                        THEN ROUND((a.latest_vwap_copper * {net_multiplier}) - a.latest_min_copper, 2)
                        ELSE 0.0
                    END AS net_flip_profit_copper,
                    CASE
                        WHEN a.latest_supply > 0 AND a.latest_min_copper > 0 AND a.latest_vwap_copper > 0
                        THEN ROUND((((a.latest_vwap_copper * {net_multiplier}) - a.latest_min_copper) / a.latest_min_copper) * 100.0, 2)
                        ELSE -100.0
                    END AS flip_margin_pct
                FROM agg a
                LEFT JOIN item_metadata m ON m.item_id = a.item_id
            )
            SELECT *
            FROM calc c
            {outer_where}
            ORDER BY {order_clause}
            LIMIT ?
        \"\"\"
        params.append(limit)
        rows = conn.execute(sql, params).fetchall()

    return [dict(r) for r in rows]


@app.get("/api/item/{item_id}/history")
def item_history(
    item_id: int,
    house_id: int = Query(default=114),
    region: str = DEFAULT_REGION,
    market_type: str = Query(default="regular", pattern="^(regular|commodity)$"),
    limit: int = Query(default=120, ge=1, le=1000),
):
    meta_info = HOUSE_META.get(house_id, {"ruleset": f"House #{house_id}", "faction": "Unknown"})
    with get_conn() as conn:
        meta = conn.execute(
            "SELECT name FROM item_metadata WHERE item_id = ?", (item_id,)
        ).fetchone()
        rows = conn.execute(
            \"\"\"
            SELECT
                observed_ts,
                datetime(observed_ts, 'unixepoch') AS utc_time,
                min_price_copper,
                vwap_copper,
                price_delta_pct,
                supply,
                supply_delta,
                listings,
                estimated_cleared_qty,
                demand_score
            FROM market_snapshots
            WHERE region = ?
              AND house_id = ?
              AND market_type = ?
              AND item_id = ?
            ORDER BY observed_ts DESC
            LIMIT ?
            \"\"\",
            (region.lower(), house_id, market_type, item_id, limit),
        ).fetchall()

    points = [dict(r) for r in reversed(rows)]
    return {
        "house_id": house_id,
        "ah_cut_pct": 15 if house_id in BLACKWATER_HOUSE_IDS else 5,
        "server_label": f"{meta_info['ruleset']} · {meta_info['faction']}",
        "item_id": item_id,
        "item_name": meta["name"] if meta and meta["name"] else f"Item #{item_id}",
        "market_type": market_type,
        "points": points,
    }


@app.get("/api/item/{item_id}/cross-faction")
def item_cross_faction(
    item_id: int,
    ruleset: str = Query(default="Normal"),
    region: str = DEFAULT_REGION,
    market_type: Optional[str] = Query(default=None, pattern="^(regular|commodity)$"),
):
    ruleset_houses = [
        (hid, meta)
        for hid, meta in HOUSE_META.items()
        if meta["ruleset"].lower() == ruleset.lower() and hid != 0
    ]
    faction_order = {"Horde": 1, "Alliance": 2, "Blackwater": 3}
    ruleset_houses.sort(key=lambda x: faction_order.get(x[1]["faction"], 9))

    with get_conn() as conn:
        meta_row = conn.execute(
            "SELECT name FROM item_metadata WHERE item_id = ?", (item_id,)
        ).fetchone()
        item_name = meta_row["name"] if meta_row and meta_row["name"] else f"Item #{item_id}"

        houses_out = []
        for hid, meta in ruleset_houses:
            params: list = [region.lower(), hid, item_id]
            m_filter = ""
            if market_type:
                m_filter = "AND market_type = ?"
                params.append(market_type)

            row = conn.execute(
                f\"\"\"
                SELECT
                    market_type,
                    observed_ts,
                    datetime(observed_ts, 'unixepoch', 'localtime') AS local_time,
                    supply,
                    listings,
                    min_price_copper,
                    vwap_copper,
                    demand_score
                FROM market_snapshots
                WHERE region = ?
                  AND house_id = ?
                  AND item_id = ?
                  {m_filter}
                ORDER BY observed_ts DESC
                LIMIT 1
                \"\"\",
                params,
            ).fetchone()

            ah_cut = 15 if hid in BLACKWATER_HOUSE_IDS else 5
            if row:
                houses_out.append(
                    {
                        "house_id": hid,
                        "ruleset": meta["ruleset"],
                        "faction": meta["faction"],
                        "ah_cut_pct": ah_cut,
                        "has_data": True,
                        "market_type": row["market_type"],
                        "observed_ts": row["observed_ts"],
                        "local_time": row["local_time"],
                        "supply": row["supply"],
                        "listings": row["listings"],
                        "min_price_copper": row["min_price_copper"],
                        "vwap_copper": row["vwap_copper"],
                        "demand_score": row["demand_score"] or 0.0,
                    }
                )
            else:
                houses_out.append(
                    {
                        "house_id": hid,
                        "ruleset": meta["ruleset"],
                        "faction": meta["faction"],
                        "ah_cut_pct": ah_cut,
                        "has_data": False,
                        "market_type": market_type or "regular",
                        "observed_ts": None,
                        "local_time": None,
                        "supply": 0,
                        "listings": 0,
                        "min_price_copper": 0,
                        "vwap_copper": 0.0,
                        "demand_score": 0.0,
                    }
                )

    active_buy = [
        h for h in houses_out if h["has_data"] and h["supply"] > 0 and h["min_price_copper"] > 0
    ]
    active_sell = [
        h for h in houses_out if h["has_data"] and h["vwap_copper"] > 0
    ]

    best_buy = min(active_buy, key=lambda h: h["min_price_copper"]) if active_buy else None
    best_sell = (
        max(active_sell, key=lambda h: h["vwap_copper"] * (1.0 - h["ah_cut_pct"] / 100.0))
        if active_sell
        else None
    )

    arbitrage = None
    if best_buy and best_sell:
        sell_net_copper = best_sell["vwap_copper"] * (1.0 - best_sell["ah_cut_pct"] / 100.0)
        profit_copper = round(sell_net_copper - best_buy["min_price_copper"], 2)
        roi_pct = round((profit_copper / best_buy["min_price_copper"]) * 100.0, 2)
        arbitrage = {
            "buy_faction": best_buy["faction"],
            "buy_house_id": best_buy["house_id"],
            "buy_floor_copper": best_buy["min_price_copper"],
            "sell_faction": best_sell["faction"],
            "sell_house_id": best_sell["house_id"],
            "sell_vwap_copper": best_sell["vwap_copper"],
            "sell_cut_pct": best_sell["ah_cut_pct"],
            "net_profit_copper": profit_copper,
            "roi_pct": roi_pct,
        }

    return {
        "item_id": item_id,
        "item_name": item_name,
        "ruleset": ruleset,
        "houses": houses_out,
        "arbitrage": arbitrage,
    }


@app.get("/api/activity-schedule")
def activity_schedule(
    house_id: int = Query(default=114),
    region: str = DEFAULT_REGION,
    days: int = Query(default=30, ge=1, le=90),
    market_type: Optional[str] = Query(default=None, pattern="^(regular|commodity)$"),
    item_id: Optional[int] = Query(default=None),
):
    with get_conn() as conn:
        latest_row = conn.execute(
            \"\"\"
            SELECT MAX(observed_ts) AS max_ts
            FROM market_snapshots
            WHERE region = ? AND house_id = ?
            \"\"\",
            (region.lower(), house_id),
        ).fetchone()

        max_ts = latest_row["max_ts"] if latest_row and latest_row["max_ts"] else 0
        if not max_ts:
            return {"days": days, "cells": [], "daily_summary": []}

        cutoff_ts = max_ts - (days * 86400)

        filters = ["region = ?", "house_id = ?", "observed_ts >= ?"]
        params: list = [region.lower(), house_id, cutoff_ts]

        if market_type:
            filters.append("market_type = ?")
            params.append(market_type)

        if item_id is not None:
            filters.append("item_id = ?")
            params.append(item_id)

        where_clause = " AND ".join(filters)

        sql = f\"\"\"
            WITH per_poll AS (
                SELECT
                    observed_ts,
                    ((CAST(strftime('%w', observed_ts, 'unixepoch', 'localtime') AS INTEGER) + 6) % 7) AS dow,
                    CAST(strftime('%H', observed_ts, 'unixepoch', 'localtime') AS INTEGER) AS hour_local,
                    SUM(COALESCE(demand_score, 0)) AS poll_demand,
                    SUM(COALESCE(estimated_cleared_qty, 0)) AS poll_cleared,
                    SUM(supply) AS poll_supply,
                    AVG(CASE WHEN supply > 0 AND min_price_copper > 0 THEN min_price_copper END) AS avg_floor,
                    AVG(CASE WHEN supply > 0 AND vwap_copper > 0 THEN vwap_copper END) AS avg_vwap
                FROM market_snapshots
                WHERE {where_clause}
                GROUP BY observed_ts
            )
            SELECT
                dow,
                hour_local,
                COUNT(*) AS sample_polls,
                ROUND(AVG(poll_demand), 2) AS avg_demand_hr,
                ROUND(AVG(poll_cleared), 1) AS avg_cleared_units,
                ROUND(AVG(poll_supply), 0) AS avg_supply,
                ROUND(AVG(avg_floor), 1) AS avg_floor_copper,
                ROUND(AVG(avg_vwap), 1) AS avg_vwap_copper
            FROM per_poll
            GROUP BY dow, hour_local
            ORDER BY dow ASC, hour_local ASC
        \"\"\"
        rows = [dict(r) for r in conn.execute(sql, params).fetchall()]

    day_names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    by_day: dict[int, list[dict]] = {d: [] for d in range(7)}
    for r in rows:
        by_day[r["dow"]].append(r)

    daily_summary = []
    for dow in range(7):
        slots = by_day[dow]
        if not slots:
            daily_summary.append(
                {
                    "dow": dow,
                    "day_name": day_names[dow],
                    "samples": 0,
                    "best_buy_hour": None,
                    "best_sell_hour": None,
                    "peak_demand_hr": 0.0,
                    "avg_vwap_copper": 0.0,
                    "avg_supply": 0,
                }
            )
            continue

        priced_slots = [s for s in slots if (s["avg_floor_copper"] or 0) > 0]
        if priced_slots:
            buy_slot = min(
                priced_slots,
                key=lambda s: (s["avg_floor_copper"], s["avg_vwap_copper"] or 1e18, -(s["avg_supply"] or 0)),
            )
        else:
            buy_slot = max(slots, key=lambda s: s["avg_supply"] or 0)

        sell_slot = max(
            slots,
            key=lambda s: (s["avg_demand_hr"] or 0.0, s["avg_vwap_copper"] or 0.0),
        )

        avg_vwap = sum((s["avg_vwap_copper"] or 0) for s in slots) / len(slots)
        avg_sup = int(round(sum((s["avg_supply"] or 0) for s in slots) / len(slots)))

        daily_summary.append(
            {
                "dow": dow,
                "day_name": day_names[dow],
                "samples": sum(s["sample_polls"] for s in slots),
                "best_buy_hour": buy_slot["hour_local"],
                "best_buy_floor_copper": buy_slot["avg_floor_copper"],
                "best_buy_supply": int(buy_slot["avg_supply"] or 0),
                "best_sell_hour": sell_slot["hour_local"],
                "best_sell_vwap_copper": sell_slot["avg_vwap_copper"],
                "peak_demand_hr": sell_slot["avg_demand_hr"],
                "avg_vwap_copper": round(avg_vwap, 1),
                "avg_supply": avg_sup,
            }
        )

    return {
        "days": days,
        "item_id": item_id,
        "cells": rows,
        "daily_summary": daily_summary,
    }


@app.get("/", response_class=HTMLResponse)
def dashboard_ui():
    return FileResponse(STATIC_DIR / "index.html")


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
"""


def main() -> None:
    STATIC_DIR.mkdir(parents=True, exist_ok=True)
    (STATIC_DIR / "styles.css").write_text(STYLES_CSS.strip() + "\n", encoding="utf-8")
    (STATIC_DIR / "index.html").write_text(INDEX_HTML.strip() + "\n", encoding="utf-8")
    (STATIC_DIR / "app.js").write_text(APP_JS.strip() + "\n", encoding="utf-8")
    (BASE_DIR / "market_dashboard.py").write_text(MARKET_DASHBOARD_PY.strip() + "\n", encoding="utf-8")

    print("Setup complete:")
    print(f"  - {STATIC_DIR / 'styles.css'}")
    print(f"  - {STATIC_DIR / 'index.html'}")
    print(f"  - {STATIC_DIR / 'app.js'}")
    print(f"  - {BASE_DIR / 'market_dashboard.py'}")
    print("\nNext: restart 'python .\\market_dashboard.py' and open http://127.0.0.1:8000")


if __name__ == "__main__":
    main()