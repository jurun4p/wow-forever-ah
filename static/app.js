const STORAGE_KEY = "wow_forever_ah_terminal_state_v5";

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

      const tip = `${shortDays[d]} ${String(h).padStart(2, "0")}:00–${String((h + 1) % 24).padStart(2, "0")}:00 (${cell.sample_polls} polls)\n`
                + `Demand/hr: ${cell.avg_demand_hr} | Cleared: ${cell.avg_cleared_units}\n`
                + `Avg Floor: ${formatCopper(cell.avg_floor_copper)} | Avg VWAP: ${formatCopper(cell.avg_vwap_copper)}\n`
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
