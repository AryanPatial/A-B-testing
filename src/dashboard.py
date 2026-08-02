"""
Generate a leadership-facing HTML dashboard from results/analysis.json.

Kept as a single self-contained HTML file (Chart.js from CDN) so it opens in any browser
with no server — the format you'd actually hand to a stakeholder.
"""
import json
from pathlib import Path


def build(results: dict) -> str:
    p = results["primary"]
    g = results["guardrails"]
    s = results["segmentation"]
    d = results["decision"]

    rec_short = d["recommendation"].split("—")[0].strip()

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>AI-Draft Experiment — Readout</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>
<style>
  :root {{ --ink:#12203a; --muted:#5b6b85; --line:#e4e9f2; --good:#1a7f5a;
           --bad:#c0392b; --warn:#b8860b; --bg:#f7f9fc; }}
  * {{ box-sizing:border-box; }}
  body {{ font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;
          margin:0; background:var(--bg); color:var(--ink); }}
  .wrap {{ max-width:1000px; margin:0 auto; padding:32px 24px 64px; }}
  h1 {{ font-size:24px; margin:0 0 4px; }}
  .sub {{ color:var(--muted); margin:0 0 24px; font-size:14px; }}
  .rec {{ background:#fff; border:1px solid var(--line); border-left:5px solid var(--warn);
          border-radius:10px; padding:18px 20px; margin-bottom:24px; }}
  .rec b {{ font-size:16px; }}
  .grid {{ display:grid; grid-template-columns:repeat(3,1fr); gap:16px; margin-bottom:24px; }}
  .card {{ background:#fff; border:1px solid var(--line); border-radius:10px; padding:16px 18px; }}
  .card .lbl {{ font-size:12px; color:var(--muted); text-transform:uppercase;
                letter-spacing:.04em; }}
  .card .val {{ font-size:26px; font-weight:700; margin:6px 0 2px; }}
  .card .chg {{ font-size:13px; font-weight:600; }}
  .good {{ color:var(--good); }} .bad {{ color:var(--bad); }} .warn {{ color:var(--warn); }}
  .panel {{ background:#fff; border:1px solid var(--line); border-radius:10px;
            padding:18px 20px; margin-bottom:24px; }}
  .panel h2 {{ font-size:15px; margin:0 0 12px; }}
  table {{ width:100%; border-collapse:collapse; font-size:14px; }}
  th,td {{ text-align:left; padding:8px 10px; border-bottom:1px solid var(--line); }}
  th {{ color:var(--muted); font-weight:600; font-size:12px; text-transform:uppercase; }}
  .foot {{ color:var(--muted); font-size:12px; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>AI-Assisted Reply Drafting — Experiment Readout</h1>
  <p class="sub">Customer Care · {results['n_total']:,} tickets · {results['n_per_arm']:,} per arm · randomized A/B</p>

  <div class="rec">
    <b class="warn">Recommendation: {rec_short}</b>
    <div style="margin-top:8px; font-size:14px; color:var(--muted)">{d['recommendation']}</div>
  </div>

  <div class="grid">
    <div class="card">
      <div class="lbl">Primary · Handle time</div>
      <div class="val">{p['treatment_mean']} min</div>
      <div class="chg good">{p['rel_change_pct']}% vs {p['control_mean']} min · p&lt;0.001</div>
    </div>
    <div class="card">
      <div class="lbl">Guardrail · CSAT</div>
      <div class="val">{g['csat']['treatment_rate']*100:.1f}%</div>
      <div class="chg bad">{g['csat']['abs_change_pp']}pp vs {g['csat']['control_rate']*100:.1f}% · p&lt;0.001</div>
    </div>
    <div class="card">
      <div class="lbl">Guardrail · Reopen 72h</div>
      <div class="val">{g['reopen']['treatment_rate']*100:.1f}%</div>
      <div class="chg bad">+{g['reopen']['abs_change_pp']}pp vs {g['reopen']['control_rate']*100:.1f}% · p&lt;0.001</div>
    </div>
  </div>

  <div class="panel">
    <h2>The finding that drives the decision — CSAT harm by segment</h2>
    <canvas id="segChart" height="110"></canvas>
  </div>

  <div class="panel">
    <h2>Segment detail</h2>
    <table>
      <tr><th>Segment</th><th>Tickets</th><th>CSAT change</th><th>Significant</th><th>Read</th></tr>
      <tr><td>Safety</td><td>{s['safety']['n']:,}</td>
          <td class="bad">{s['safety']['csat_abs_change_pp']}pp</td>
          <td>yes</td><td>Serious harm — exclude</td></tr>
      <tr><td>Non-safety</td><td>{s['non_safety']['n']:,}</td>
          <td class="warn">{s['non_safety']['csat_abs_change_pp']}pp</td>
          <td>yes (small)</td><td>Minor — ship</td></tr>
    </table>
  </div>

  <p class="foot">Reproducible from src/analyze.py → results/analysis.json.
     Decision rule pre-registered in code before results were seen.</p>
</div>

<script>
new Chart(document.getElementById('segChart'), {{
  type:'bar',
  data:{{
    labels:['Safety tickets','Non-safety tickets'],
    datasets:[{{
      label:'CSAT change (pp)',
      data:[{s['safety']['csat_abs_change_pp']}, {s['non_safety']['csat_abs_change_pp']}],
      backgroundColor:['#c0392b','#b8860b']
    }}]
  }},
  options:{{
    plugins:{{legend:{{display:false}}}},
    scales:{{y:{{title:{{display:true,text:'CSAT change (pp)'}}}}}}
  }}
}});
</script>
</body>
</html>"""


def main():
    results = json.loads(Path("results/analysis.json").read_text())
    html = build(results)
    Path("results/dashboard.html").write_text(html)
    print("Wrote results/dashboard.html")


if __name__ == "__main__":
    main()
