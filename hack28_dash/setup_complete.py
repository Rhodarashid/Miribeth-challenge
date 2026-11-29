#!/usr/bin/env python3
"""
Bristol Housing Dashboard - Complete Setup Script
Creates all necessary files and folders
Run with: python setup_complete.py
"""

import os

BASE = r"C:\Users\rashi\.vscode\hack28_dash"

# Create directories
print("Creating directories...")
os.makedirs(f"{BASE}/templates", exist_ok=True)
os.makedirs(f"{BASE}/static/css", exist_ok=True)
os.makedirs(f"{BASE}/static/js", exist_ok=True)

# requirements.txt
with open(f"{BASE}/requirements.txt", "w") as f:
    f.write("Flask==2.3.0\npandas==2.0.0\nopenpyxl==3.10.0\nWerkzeug==2.3.0\n")

# base.html
with open(f"{BASE}/templates/base.html", "w") as f:
    f.write("""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Bristol Housing Dashboard</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
    <script src="https://cdn.jsdelivr.net/npm/chart.js@3.7.0/dist/chart.min.js"></script>
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
        <div class="container-fluid">
            <a class="navbar-brand" href="/">Bristol Housing Dashboard</a>
            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse" id="navbarNav">
                <ul class="navbar-nav ms-auto">
                    <li class="nav-item"><a class="nav-link" href="/">📊 Overview</a></li>
                    <li class="nav-item"><a class="nav-link" href="/location">📍 Location</a></li>
                    <li class="nav-item"><a class="nav-link" href="/scoring">⭐ Scoring</a></li>
                    <li class="nav-item"><a class="nav-link" href="/segmentation">👥 Segments</a></li>
                    <li class="nav-item"><a class="nav-link" href="/campaigns">📢 Campaigns</a></li>
                </ul>
            </div>
        </div>
    </nav>
    <div class="container-fluid py-4">
        {% if error %}<div class="alert alert-danger alert-dismissible fade show">Error: {{ error }}<button type="button" class="btn-close" data-bs-dismiss="alert"></button></div>{% endif %}
        {% block content %}{% endblock %}
    </div>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    <script src="{{ url_for('static', filename='js/charts.js') }}"></script>
</body>
</html>
""")

# index.html
with open(f"{BASE}/templates/index.html", "w") as f:
    f.write("""{% extends "base.html" %}
{% block content %}
<div class="page-header">
    <h1> Business Overview</h1>
    <p>Bristol Housing Market Analysis - 125 Homes Pilot</p>
</div>
<div class="row mb-4">
    <div class="col-md-3"><div class="card stat-card"><div class="card-body text-center"><h6 class="card-subtitle">Bristol Wards Analysed</h6><div class="stat-value">{{ data.num_wards }}</div></div></div></div>
    <div class="col-md-3"><div class="card stat-card"><div class="card-body text-center"><h6 class="card-subtitle">Homes in Pilot</h6><div class="stat-value">{{ data.num_homes }}</div></div></div></div>
    <div class="col-md-3"><div class="card stat-card"><div class="card-body text-center"><h6 class="card-subtitle">Analysis Status</h6><div class="stat-value">85%</div></div></div></div>
    <div class="col-md-3"><div class="card stat-card"><div class="card-body text-center"><h6 class="card-subtitle">Top Opportunities</h6><div class="stat-value">{{ data.top_wards|length }}</div></div></div></div>
</div>
<div class="row">
    <div class="col-lg-8"><div class="card"><div class="card-header"><h5 class="mb-0">Highest-Ranked Wards</h5></div><div class="card-body"><table class="table table-hover mb-0"><thead><tr><th>Rank</th><th>Ward Name</th><th>Homes Analysed</th><th>Market Potential</th></tr></thead><tbody>{% for ward in data.top_wards %}<tr><td><span class="badge bg-primary">{{ ward.rank }}</span></td><td><strong>{{ ward.name }}</strong></td><td>{{ ward.count }} homes</td><td><div class="progress" style="height: 20px;"><div class="progress-bar bg-success" style="width: {% if loop.index <= 2 %}95{% elif loop.index == 3 %}85{% else %}75{% endif %}%"></div></div></td></tr>{% endfor %}</tbody></table></div></div></div>
    <div class="col-lg-4"><div class="card"><div class="card-header"><h5 class="mb-0">Key Findings</h5></div><div class="card-body">{% for finding in data.key_findings %}<div class="mb-3"><p class="mb-0"><strong>✓</strong> {{ finding }}</p></div>{% endfor %}</div></div></div>
</div>
{% endblock %}
""")

# location.html
with open(f"{BASE}/templates/location.html", "w") as f:
    f.write("""{% extends "base.html" %}
{% block content %}
<div class="page-header"><h1>Location Analysis</h1><p>Ward-by-ward breakdown of market opportunities</p></div>
<div class="row mb-4"><div class="col-12"><div class="card"><div class="card-header"><h5 class="mb-0">Ward Distribution & Market Data</h5></div><div class="card-body"><div class="table-responsive"><table class="table table-striped"><thead><tr><th>Ward Name</th><th>Homes Analysed</th><th>Median Price</th><th>Suitability</th><th>Ranking</th></tr></thead><tbody>{% for ward in data.wards %}<tr><td><strong>{{ ward.ward }}</strong></td><td>{{ ward.count }}</td><td>£{{ "{:,}".format(ward.avg_price) }}</td><td><div class="progress" style="height: 20px;"><div class="progress-bar bg-info" style="width: {% if loop.index <= 2 %}90{% elif loop.index <= 4 %}75{% else %}60{% endif %}%"></div></div></td><td><span class="badge bg-warning">#{{ loop.index }}</span></td></tr>{% endfor %}</tbody></table></div></div></div></div></div>
{% endblock %}
""")

# scoring.html
with open(f"{BASE}/templates/scoring.html", "w") as f:
    f.write("""{% extends "base.html" %}
{% block content %}
<div class="page-header"><h1> Scoring Model</h1><p>Compare wards, adjust weightings, and recalculate rankings</p></div>
<div class="row">
    <div class="col-lg-4"><div class="card"><div class="card-header"><h5 class="mb-0">Scoring Weights</h5></div><div class="card-body"><form id="weightsForm">{% for key, value in weights.items() %}<div class="mb-4"><label class="form-label"><strong>{{ key.replace("_", " ").title() }}</strong></label><input type="range" class="form-range" name="{{ key }}" value="{{ value }}" min="0" max="1" step="0.05" oninput="updateLabel(this)"><small class="text-muted">{{ (value * 100)|int }}%</small></div>{% endfor %}</form><button class="btn btn-primary w-100 mb-2" onclick="calculateScores()">🔄 Recalculate</button><button class="btn btn-success w-100" onclick="exportScores()">📥 Export CSV</button></div></div></div>
    <div class="col-lg-8"><div class="card"><div class="card-header"><h5 class="mb-0">Ward Rankings</h5></div><div class="card-body"><div id="rankingsContent" class="table-responsive"><p class="text-muted">Loading rankings...</p></div></div></div></div>
</div>
<script>
function updateLabel(input) { const percent = Math.round(input.value * 100); input.parentElement.querySelector('small').textContent = percent + '%'; }
function calculateScores() {
    const weights = {}; document.querySelectorAll("#weightsForm input[type=range]").forEach(input => { weights[input.name] = parseFloat(input.value); });
    fetch("/api/calculate-scores", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({weights:weights})})
    .then(r => r.json()).then(data => {
        if (data.success) {
            let html = "<table class='table table-hover'><thead><tr><th>Rank</th><th>Ward</th><th>Score</th><th>Price</th><th>Demand</th><th>Location</th></tr></thead><tbody>";
            data.data.forEach(d => {
                html += `<tr><td><span class="badge bg-primary">${d.rank}</span></td><td>${d.ward}</td><td><strong>${d.score}</strong></td><td>${Math.round(d.components.price_competitiveness)}</td><td>${Math.round(d.components.market_demand)}</td><td>${Math.round(d.components.location_quality)}</td></tr>`;
            }); html += "</tbody></table>"; document.getElementById("rankingsContent").innerHTML = html;
        }
    });
}
function exportScores() {
    const weights = {}; document.querySelectorAll("#weightsForm input[type=range]").forEach(input => { weights[input.name] = parseFloat(input.value); });
    fetch("/api/export-scores", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({weights:weights})})
    .then(r => r.blob()).then(blob => {
        const url = window.URL.createObjectURL(blob); const a = document.createElement("a"); a.href = url; a.download = "bristol_scores.csv"; a.click();
    });
}
calculateScores();
</script>
{% endblock %}
""")

# segmentation.html
with open(f"{BASE}/templates/segmentation.html", "w") as f:
    f.write("""{% extends "base.html" %}
{% block content %}
<div class="page-header"><h1>Customer Segmentation</h1><p>Demographic breakdown of target audiences</p></div>
<div class="row mb-4">
    <div class="col-md-6 col-lg-3"><div class="card stat-card"><div class="card-body text-center"><h6>Renting Families with Children</h6><div class="stat-value text-primary">{{ data.renting_with_children }}</div><small class="text-muted">35% of market</small></div></div></div>
    <div class="col-md-6 col-lg-3"><div class="card stat-card"><div class="card-body text-center"><h6>Young Couples</h6><div class="stat-value text-success">{{ data.couples }}</div><small class="text-muted">30% of market</small></div></div></div>
    <div class="col-md-6 col-lg-3"><div class="card stat-card"><div class="card-body text-center"><h6>Single Professionals</h6><div class="stat-value text-info">{{ data.single_professionals }}</div><small class="text-muted">25% of market</small></div></div></div>
    <div class="col-md-6 col-lg-3"><div class="card stat-card"><div class="card-body text-center"><h6>Other Groups</h6><div class="stat-value text-warning">{{ data.other }}</div><small class="text-muted">10% of market</small></div></div></div>
</div>
<div class="row"><div class="col-lg-6"><div class="card"><div class="card-header"><h5 class="mb-0">Segment Characteristics</h5></div><div class="card-body"><div class="mb-3"><h6>Renting Families</h6><p>Seeking 2-3 bedroom homes in family-friendly wards with good schools and amenities.</p></div><div class="mb-3"><h6>Young Couples</h6><p>Interested in stylish 1-2 bedroom properties in vibrant, urban neighborhoods.</p></div><div class="mb-3"><h6>Professionals</h6><p>Looking for convenient studio to 1 bedroom flats near employment centers.</p></div></div></div></div>
<div class="col-lg-6"><div class="card"><div class="card-header"><h5 class="mb-0">Market Comparison</h5></div><div class="card-body"><canvas id="segmentChart" height="300"></canvas></div></div></div></div>
<script>
const ctx = document.getElementById("segmentChart").getContext("2d");
new Chart(ctx, {type:"doughnut", data:{labels:["Families", "Couples", "Professionals", "Other"], datasets:[{data:[{{ data.renting_with_children }}, {{ data.couples }}, {{ data.single_professionals }}, {{ data.other }}], backgroundColor:["#0d6efd", "#198754", "#0dcaf0", "#ffc107"]}]}});
</script>
{% endblock %}
""")

# campaigns.html
with open(f"{BASE}/templates/campaigns.html", "w") as f:
    f.write("""{% extends "base.html" %}
{% block content %}
<div class="page-header"><h1> Campaign Planning</h1><p>Recommended target audiences, locations, and messaging</p></div>
<div class="row mb-4">
    <div class="col-lg-6"><div class="card"><div class="card-header"><h5 class="mb-0">Target Audiences</h5></div><div class="card-body">{% for audience in data.target_audiences %}<div class="d-flex align-items-center mb-3"><span style="color: #198754; margin-right: 10px;">✓</span><span>{{ audience }}</span></div>{% endfor %}</div></div></div>
    <div class="col-lg-6"><div class="card"><div class="card-header"><h5 class="mb-0">Campaign Channels</h5></div><div class="card-body">{% for channel in data.campaign_channels %}<label class="d-flex align-items-center mb-3"><input type="checkbox" class="form-check-input me-3" checked><span>{{ channel }}</span></label>{% endfor %}</div></div></div>
</div>
<div class="row mb-4"><div class="col-12"><div class="card"><div class="card-header"><h5 class="mb-0">Suggested Campaign Locations</h5></div><div class="card-body"><div class="row">{% for location in data.recommended_locations %}<div class="col-md-4 mb-3"><div class="alert alert-info mb-0"><strong>📍 {{ location }}</strong><br><small>High suitability score</small></div></div>{% endfor %}</div></div></div></div></div>
<div class="row"><div class="col-12"><div class="card"><div class="card-header"><h5 class="mb-0">Marketing Messages</h5></div><div class="card-body"><div class="row">{% for message in data.marketing_messages %}<div class="col-md-6 mb-3"><div class="p-3 border rounded bg-light"><p class="mb-0">💡 <strong>{{ message }}</strong></p></div></div>{% endfor %}</div></div></div></div></div>
{% endblock %}
""")

# style.css
with open(f"{BASE}/static/css/style.css", "w") as f:
    f.write("""* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif; background-color: #f8f9fa; }
.navbar { box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
.navbar-brand { font-weight: 700; font-size: 1.3rem; }
.page-header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 2rem; border-radius: 8px; margin-bottom: 2rem; }
.page-header h1 { margin-bottom: 0.5rem; }
.stat-card { box-shadow: 0 2px 8px rgba(0,0,0,0.1); transition: transform 0.2s, box-shadow 0.2s; }
.stat-card:hover { transform: translateY(-5px); box-shadow: 0 4px 12px rgba(0,0,0,0.15); }
.stat-value { color: #0d6efd; font-weight: 700; margin-top: 0.5rem; font-size: 2rem; }
.card { border: none; box-shadow: 0 2px 8px rgba(0,0,0,0.1); margin-bottom: 1.5rem; border-radius: 8px; transition: box-shadow 0.2s; }
.card:hover { box-shadow: 0 4px 12px rgba(0,0,0,0.15); }
.card-header { background-color: #f8f9fa; border-bottom: 1px solid #dee2e6; padding: 1.25rem; }
.card-header h5 { margin: 0; color: #333; font-weight: 600; }
.table { margin-bottom: 0; }
.badge { padding: 0.5rem 0.75rem; font-weight: 500; }
.form-range { height: 0.5rem; }
.progress { background-color: #e0e0e0; }
.alert { border-radius: 8px; border: none; }
.btn { border-radius: 6px; font-weight: 500; transition: all 0.2s; }
.btn:hover { transform: translateY(-2px); }
@media (max-width: 768px) { .page-header { padding: 1.5rem 1rem; } .stat-card { margin-bottom: 1rem; } }
""")

# charts.js
with open(f"{BASE}/static/js/charts.js", "w") as f:
    f.write("""console.log("Bristol Dashboard initialized");
function initCharts() {
    const chartColors = { primary: "#0d6efd", success: "#198754", info: "#0dcaf0", warning: "#ffc107", danger: "#dc3545" };
    window.chartColors = chartColors;
}
document.addEventListener("DOMContentLoaded", initCharts);
""")

print("All files created successfully!")
print("\ Files created:")
print("  requirements.txt")
print("   templates/base.html")
print("   templates/index.html")
print("   templates/location.html")
print("   templates/scoring.html")
print("   templates/segmentation.html")
print("   templates/campaigns.html")
print("   static/css/style.css")
print("   static/js/charts.js")
print("\nNext steps:")
print("  1. pip install -r requirements.txt")
print("  2. python app.py")
print("  3. Open http://localhost:5000")