import json
import geopandas as gpd
import pandas as pd

# Load processed spatial and analytical datasets
gdf = gpd.read_file("data/processed/odisha_districts.geojson")
rdi = pd.read_csv("data/processed/odisha_rdi_results.csv")

# Simplify geometry slightly for fast browser rendering while keeping crisp borders
gdf["geometry"] = gdf["geometry"].simplify(tolerance=0.002, preserve_topology=True)
merged = gdf.merge(rdi, on="District")

geojson_str = merged.to_json()
records_str = rdi.round(2).to_json(orient="records")

html_template = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Odisha Rural Development Index (RDI) — Interactive Spatial Dashboard</title>
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
  <style>
    :root {{
      --bg: #000000;
      --surface: rgba(18, 20, 26, 0.88);
      --border: rgba(255, 255, 255, 0.12);
      --text: #f1f5f9;
      --muted: #94a3b8;
      --accent: #00e5ff;
      --tier1: #10b981;
      --tier2: #f59e0b;
      --tier3: #ef4444;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
    body {{ background: var(--bg); color: var(--text); line-height: 1.5; padding: 20px; }}
    .container {{ max-width: 1440px; margin: 0 auto; display: flex; flex-direction: column; gap: 20px; }}
    header {{
      background: var(--surface); border: 1px solid var(--border); border-radius: 14px;
      padding: 22px 28px; display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 16px;
      backdrop-filter: blur(12px);
    }}
    header h1 {{ font-size: 1.45rem; font-weight: 700; letter-spacing: -0.02em; }}
    header p {{ color: var(--muted); font-size: 0.9rem; margin-top: 4px; }}
    .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; }}
    .kpi {{
      background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 16px 20px;
    }}
    .kpi .label {{ font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted); }}
    .kpi .val {{ font-size: 1.55rem; font-weight: 700; margin-top: 4px; color: var(--accent); }}
    .kpi .sub {{ font-size: 0.82rem; color: var(--muted); margin-top: 2px; }}
    .main-grid {{ display: grid; grid-template-columns: 1.25fr 1fr; gap: 20px; }}
    @media (max-width: 1024px) {{ .main-grid {{ grid-template-columns: 1fr; }} }}
    .card {{
      background: var(--surface); border: 1px solid var(--border); border-radius: 14px; padding: 20px;
      display: flex; flex-direction: column; gap: 14px;
    }}
    .card-header {{ display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; }}
    .card-header h2 {{ font-size: 1.05rem; font-weight: 600; }}
    select, input {{
      background: #0f172a; color: var(--text); border: 1px solid var(--border);
      padding: 8px 12px; border-radius: 8px; font-size: 0.88rem; outline: none;
    }}
    select:focus, input:focus {{ border-color: var(--accent); }}
    #map {{ height: 520px; width: 100%; border-radius: 10px; background: #090d16; }}
    .charts-col {{ display: flex; flex-direction: column; gap: 20px; }}
    .chart-box {{ position: relative; height: 235px; width: 100%; }}
    .table-controls {{ display: flex; gap: 12px; flex-wrap: wrap; }}
    .table-wrap {{ overflow-x: auto; max-height: 460px; border-radius: 10px; border: 1px solid var(--border); }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.88rem; text-align: left; }}
    th, td {{ padding: 11px 14px; border-bottom: 1px solid var(--border); }}
    th {{ background: #0f172a; position: sticky; top: 0; cursor: pointer; user-select: none; color: var(--muted); font-weight: 600; }}
    th:hover {{ color: var(--text); }}
    tr:hover {{ background: rgba(255, 255, 255, 0.04); cursor: pointer; }}
    .badge {{ padding: 3px 9px; border-radius: 999px; font-size: 0.76rem; font-weight: 600; }}
    .t1 {{ background: rgba(16, 185, 129, 0.18); color: #34d399; }}
    .t2 {{ background: rgba(245, 158, 11, 0.18); color: #fbbf24; }}
    .t3 {{ background: rgba(239, 68, 68, 0.18); color: #f87171; }}
    .legend {{
      background: rgba(15, 23, 42, 0.92); padding: 10px 12px; border-radius: 8px;
      border: 1px solid var(--border); font-size: 0.78rem; color: var(--text); line-height: 1.6;
    }}
    .legend i {{ width: 12px; height: 12px; float: left; margin-right: 8px; margin-top: 3px; border-radius: 2px; }}
  </style>
</head>
<body>
<div class="container">
  <header>
    <div>
      <h1>Data-Driven Assessment of Rural Development in Odisha</h1>
      <p>PCA-Weighted Composite Index (64.0% Variance) &bull; K-Means District Tiers &bull; NFHS-4 to NFHS-5 Trajectory</p>
    </div>
    <div>
      <select id="districtFocus" onchange="focusDistrict(this.value)">
        <option value="ALL">Compare: State Average vs. Top &amp; Bottom</option>
      </select>
    </div>
  </header>

  <div class="kpi-grid">
    <div class="kpi">
      <div class="label">Top Ranked District</div>
      <div class="val">Khordha (88.29)</div>
      <div class="sub">Tier 1 &bull; +39.86 pts 5-yr gain</div>
    </div>
    <div class="kpi">
      <div class="label">Fastest 5-Year Improver</div>
      <div class="val">Jharsuguda (+40.80)</div>
      <div class="sub">Rank #4 (79.61) &bull; Industrial belt</div>
    </div>
    <div class="kpi">
      <div class="label">Priority Focus (Tier 3)</div>
      <div class="val">7 Districts</div>
      <div class="sub">Lowest: Mayurbhanj (25.03)</div>
    </div>
    <div class="kpi">
      <div class="label">Statewide Mean RDI</div>
      <div class="val" id="meanRdi">--</div>
      <div class="sub">Across all 30 administrative districts</div>
    </div>
  </div>

  <div class="main-grid">
    <div class="card">
      <div class="card-header">
        <h2>Interactive District Choropleth Map</h2>
        <select id="metricSelect" onchange="updateMapLayer()">
          <option value="RDI_PCA">Composite Rural Development Index (RDI)</option>
          <option value="Development_Tier">K-Means Development Tiers (3 Clusters)</option>
          <option value="RDI_Gain_5Yr">5-Year RDI Gain (NFHS-4 to NFHS-5)</option>
          <option value="Pillar_Infrastructure">Pillar 1: Household Infrastructure</option>
          <option value="Pillar_Education_Social">Pillar 2: Education &amp; Social Empowerment</option>
          <option value="Pillar_Healthcare">Pillar 3: Maternal &amp; Child Healthcare</option>
          <option value="Pillar_Nutrition">Pillar 4: Child Nutrition Status</option>
        </select>
      </div>
      <div id="map"></div>
    </div>

    <div class="charts-col">
      <div class="card">
        <div class="card-header">
          <h2 id="radarTitle">Four-Pillar Profile Comparison (0–100 Scale)</h2>
        </div>
        <div class="chart-box"><canvas id="radarChart"></canvas></div>
      </div>
      <div class="card">
        <div class="card-header">
          <h2>Top 5 vs. Bottom 5 Districts (NFHS-4 vs. NFHS-5)</h2>
        </div>
        <div class="chart-box"><canvas id="barChart"></canvas></div>
      </div>
    </div>
  </div>

  <div class="card">
    <div class="card-header">
      <h2>All 30 Districts — Multi-Dimensional Scorecard</h2>
      <div class="table-controls">
        <input type="text" id="searchInput" placeholder="Search district name..." oninput="renderTable()" />
        <select id="tierFilter" onchange="renderTable()">
          <option value="ALL">All Development Tiers (30)</option>
          <option value="Tier 1: High Performing">Tier 1: High Performing (10)</option>
          <option value="Tier 2: Transitioning">Tier 2: Transitioning (13)</option>
          <option value="Tier 3: Priority Focus">Tier 3: Priority Focus (7)</option>
        </select>
      </div>
    </div>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th onclick="sortTable('Rank_PCA')">Rank &#x2195;</th>
            <th onclick="sortTable('District')">District &#x2195;</th>
            <th onclick="sortTable('RDI_PCA')">RDI (PCA) &#x2195;</th>
            <th onclick="sortTable('RDI_NFHS4')">Baseline &#x2195;</th>
            <th onclick="sortTable('RDI_Gain_5Yr')">5-Yr Gain &#x2195;</th>
            <th onclick="sortTable('Pillar_Infrastructure')">Infra &#x2195;</th>
            <th onclick="sortTable('Pillar_Education_Social')">Edu/Social &#x2195;</th>
            <th onclick="sortTable('Pillar_Healthcare')">Health &#x2195;</th>
            <th onclick="sortTable('Pillar_Nutrition')">Nutrition &#x2195;</th>
            <th onclick="sortTable('Development_Tier')">Cluster Tier &#x2195;</th>
          </tr>
        </thead>
        <tbody id="tableBody"></tbody>
      </table>
    </div>
  </div>
</div>

<script>
const GEOJSON_DATA = {geojson_str};
const RDI_DATA = {records_str};

// Compute State Mean KPI
const meanScore = (RDI_DATA.reduce((s, d) => s + d.RDI_PCA, 0) / RDI_DATA.length).toFixed(2);
document.getElementById("meanRdi").textContent = meanScore + " / 100";

// Populate District Selector
const focusSel = document.getElementById("districtFocus");
[...RDI_DATA].sort((a, b) => a.District.localeCompare(b.District)).forEach(d => {{
  const opt = document.createElement("option");
  opt.value = d.District;
  opt.textContent = `#${{d.Rank_PCA}} ${{d.District}} (RDI: ${{d.RDI_PCA}})`;
  focusSel.appendChild(opt);
}});

// Initialize Leaflet Map
const map = L.map("map", {{ zoomControl: true, attributionControl: false }}).setView([20.45, 84.4], 7);
let geoLayer = null;
let legendControl = null;

function getColor(val, metric) {{
  if (metric === "Development_Tier") {{
    if (val === "Tier 1: High Performing") return "#10b981";
    if (val === "Tier 2: Transitioning") return "#f59e0b";
    return "#ef4444";
  }}
  if (metric === "RDI_Gain_5Yr") {{
    return val > 35 ? "#047857" : val > 28 ? "#10b981" : val > 22 ? "#3b82f6" : val > 15 ? "#f59e0b" : "#ef4444";
  }}
  return val > 75 ? "#065f46" : val > 60 ? "#10b981" : val > 45 ? "#3b82f6" : val > 30 ? "#f59e0b" : "#ef4444";
}}

function updateMapLayer() {{
  const metric = document.getElementById("metricSelect").value;
  if (geoLayer) map.removeLayer(geoLayer);
  if (legendControl) map.removeControl(legendControl);

  geoLayer = L.geoJSON(GEOJSON_DATA, {{
    style: feat => ({{
      fillColor: getColor(feat.properties[metric], metric),
      weight: 1.3,
      opacity: 1,
      color: "#0f172a",
      fillOpacity: 0.86
    }}),
    onEachFeature: (feat, layer) => {{
      const p = feat.properties;
      layer.bindTooltip(
        `<strong>#${{p.Rank_PCA}} ${{p.District}}</strong><br/>` +
        `RDI (PCA): <b>${{p.RDI_PCA.toFixed(2)}}</b> (+${{p.RDI_Gain_5Yr.toFixed(2)}})<br/>` +
        `Tier: ${{p.Development_Tier}}<br/>` +
        `Infra: ${{p.Pillar_Infrastructure.toFixed(1)}} | Edu: ${{p.Pillar_Education_Social.toFixed(1)}}<br/>` +
        `Health: ${{p.Pillar_Healthcare.toFixed(1)}} | Nutr: ${{p.Pillar_Nutrition.toFixed(1)}}`,
        {{ sticky: true }}
      );
      layer.on("click", () => {{
        focusSel.value = p.District;
        focusDistrict(p.District);
      }});
    }}
  }}).addTo(map);

  legendControl = L.control({{ position: "bottomright" }});
  legendControl.onAdd = () => {{
    const div = L.DomUtil.create("div", "legend");
    if (metric === "Development_Tier") {{
      div.innerHTML =
        `<div><i style="background:#10b981"></i>Tier 1: High Performing</div>` +
        `<div><i style="background:#f59e0b"></i>Tier 2: Transitioning</div>` +
        `<div><i style="background:#ef4444"></i>Tier 3: Priority Focus</div>`;
    }} else if (metric === "RDI_Gain_5Yr") {{
      div.innerHTML =
        `<div><i style="background:#047857"></i>&gt; 35 pts</div>` +
        `<div><i style="background:#10b981"></i>28 – 35 pts</div>` +
        `<div><i style="background:#3b82f6"></i>22 – 28 pts</div>` +
        `<div><i style="background:#f59e0b"></i>15 – 22 pts</div>` +
        `<div><i style="background:#ef4444"></i>&lt; 15 pts</div>`;
    }} else {{
      div.innerHTML =
        `<div><i style="background:#065f46"></i>&gt; 75 (High)</div>` +
        `<div><i style="background:#10b981"></i>60 – 75</div>` +
        `<div><i style="background:#3b82f6"></i>45 – 60</div>` +
        `<div><i style="background:#f59e0b"></i>30 – 45</div>` +
        `<div><i style="background:#ef4444"></i>&lt; 30 (Low)</div>`;
    }}
    return div;
  }};
  legendControl.addTo(map);
}}

// Radar Chart
const stateAvgPillars = [
  RDI_DATA.reduce((s, d) => s + d.Pillar_Infrastructure, 0) / 30,
  RDI_DATA.reduce((s, d) => s + d.Pillar_Education_Social, 0) / 30,
  RDI_DATA.reduce((s, d) => s + d.Pillar_Healthcare, 0) / 30,
  RDI_DATA.reduce((s, d) => s + d.Pillar_Nutrition, 0) / 30
];

const radarCtx = document.getElementById("radarChart").getContext("2d");
const radarChart = new Chart(radarCtx, {{
  type: "radar",
  data: {{
    labels: ["Infrastructure", "Education & Social", "Healthcare", "Nutrition"],
    datasets: [
      {{
        label: "Odisha State Average",
        data: stateAvgPillars,
        borderColor: "#00e5ff",
        backgroundColor: "rgba(0, 229, 255, 0.16)",
        borderWidth: 2
      }},
      {{
        label: "Khordha (#1)",
        data: [RDI_DATA[0].Pillar_Infrastructure, RDI_DATA[0].Pillar_Education_Social, RDI_DATA[0].Pillar_Healthcare, RDI_DATA[0].Pillar_Nutrition],
        borderColor: "#10b981",
        backgroundColor: "rgba(16, 185, 129, 0.14)",
        borderWidth: 2
      }}
    ]
  }},
  options: {{
    responsive: true, maintainAspectRatio: false,
    scales: {{ r: {{ min: 0, max: 100, ticks: {{ display: false }}, grid: {{ color: "rgba(255,255,255,0.12)" }}, pointLabels: {{ color: "#cbd5e1", font: {{ size: 11 }} }} }} }},
    plugins: {{ legend: {{ labels: {{ color: "#e2e8f0", font: {{ size: 11 }} }} }} }}
  }}
}});

function focusDistrict(distName) {{
  if (distName === "ALL") {{
    document.getElementById("radarTitle").textContent = "Four-Pillar Profile Comparison (0–100 Scale)";
    radarChart.data.datasets[1] = {{
      label: "Khordha (#1)",
      data: [RDI_DATA[0].Pillar_Infrastructure, RDI_DATA[0].Pillar_Education_Social, RDI_DATA[0].Pillar_Healthcare, RDI_DATA[0].Pillar_Nutrition],
      borderColor: "#10b981",
      backgroundColor: "rgba(16, 185, 129, 0.14)",
      borderWidth: 2
    }};
    radarChart.update();
    return;
  }}
  const d = RDI_DATA.find(x => x.District === distName);
  if (!d) return;
  document.getElementById("radarTitle").textContent = `${{d.District}} (#${{d.Rank_PCA}}) vs. State Average`;
  radarChart.data.datasets[1] = {{
    label: `${{d.District}} (RDI: ${{d.RDI_PCA}})`,
    data: [d.Pillar_Infrastructure, d.Pillar_Education_Social, d.Pillar_Healthcare, d.Pillar_Nutrition],
    borderColor: "#f59e0b",
    backgroundColor: "rgba(245, 158, 11, 0.22)",
    borderWidth: 2.5
  }};
  radarChart.update();
}}

// Top 5 vs Bottom 5 Bar Chart
const subset = [...RDI_DATA.slice(0, 5), ...RDI_DATA.slice(-5)];
new Chart(document.getElementById("barChart").getContext("2d"), {{
  type: "bar",
  data: {{
    labels: subset.map(d => d.District),
    datasets: [
      {{ label: "NFHS-4 Baseline", data: subset.map(d => d.RDI_NFHS4), backgroundColor: "rgba(148, 163, 184, 0.55)" }},
      {{ label: "NFHS-5 Current", data: subset.map(d => d.RDI_PCA), backgroundColor: "#00e5ff" }}
    ]
  }},
  options: {{
    responsive: true, maintainAspectRatio: false,
    scales: {{
      x: {{ ticks: {{ color: "#cbd5e1", font: {{ size: 10 }} }}, grid: {{ display: false }} }},
      y: {{ min: 0, max: 100, ticks: {{ color: "#94a3b8" }}, grid: {{ color: "rgba(255,255,255,0.08)" }} }}
    }},
    plugins: {{ legend: {{ labels: {{ color: "#e2e8f0", font: {{ size: 11 }} }} }} }}
  }}
}});

// Searchable & Sortable Table
let sortCol = "Rank_PCA";
let sortAsc = true;

function sortTable(col) {{
  if (sortCol === col) sortAsc = !sortAsc;
  else {{ sortCol = col; sortAsc = true; }}
  renderTable();
}}

function renderTable() {{
  const q = document.getElementById("searchInput").value.trim().toLowerCase();
  const tier = document.getElementById("tierFilter").value;
  let rows = RDI_DATA.filter(d => {{
    const matchName = d.District.toLowerCase().includes(q);
    const matchTier = tier === "ALL" || d.Development_Tier === tier;
    return matchName && matchTier;
  }});

  rows.sort((a, b) => {{
    const v1 = a[sortCol], v2 = b[sortCol];
    if (typeof v1 === "string") return sortAsc ? v1.localeCompare(v2) : v2.localeCompare(v1);
    return sortAsc ? v1 - v2 : v2 - v1;
  }});

  const tbody = document.getElementById("tableBody");
  tbody.innerHTML = rows.map(d => {{
    const badgeCls = d.Development_Tier.startsWith("Tier 1") ? "t1" : d.Development_Tier.startsWith("Tier 2") ? "t2" : "t3";
    return `<tr onclick="focusSel.value='${{d.District}}'; focusDistrict('${{d.District}}'); window.scrollTo({{top:0, behavior:'smooth'}})">
      <td><strong>#${{d.Rank_PCA}}</strong></td>
      <td><strong>${{d.District}}</strong></td>
      <td style="color:#00e5ff;font-weight:700">${{d.RDI_PCA.toFixed(2)}}</td>
      <td>${{d.RDI_NFHS4.toFixed(2)}}</td>
      <td style="color:#34d399">+${{d.RDI_Gain_5Yr.toFixed(2)}}</td>
      <td>${{d.Pillar_Infrastructure.toFixed(1)}}</td>
      <td>${{d.Pillar_Education_Social.toFixed(1)}}</td>
      <td>${{d.Pillar_Healthcare.toFixed(1)}}</td>
      <td>${{d.Pillar_Nutrition.toFixed(1)}}</td>
      <td><span class="badge ${{badgeCls}}">${{d.Development_Tier}}</span></td>
    </tr>`;
  }}).join("");
}}

updateMapLayer();
renderTable();
</script>
</body>
</html>
"""

with open("outputs/odisha_rdi_dashboard.html", "w", encoding="utf-8") as f:
    f.write(html_template)

print("Generated standalone interactive dashboard at outputs/odisha_rdi_dashboard.html")
