from flask import Flask, render_template_string

from report import build_report

app = Flask(__name__)

PAGE = """<!doctype html>
<html>
<head><meta charset="utf-8"><title>P3 Late Delivery Report</title></head>
<body>
<h1>P3 Late Delivery Report</h1>
<table border="1" cellpadding="4">
  <tr>
    <th>Hub</th><th>Shipments due</th><th>Delivered on time</th><th>Breached</th><th>Breach %</th>
  </tr>
  {% for r in rows %}
  <tr>
    <td>{{ r.hub }}</td><td>{{ r.due }}</td><td>{{ r.on_time }}</td>
    <td>{{ r.breached }}</td><td>{{ "%.1f"|format(r.breach_pct) }}%</td>
  </tr>
  {% endfor %}
</table>

<h2>Data issues</h2>
{% if data_issues %}
<ul>
  {% for d in data_issues %}
  <li>{{ d.shipment_id }}: {{ d.reason }}</li>
  {% endfor %}
</ul>
{% else %}
<p>None</p>
{% endif %}
</body>
</html>"""


@app.route("/")
def index():
    rows, data_issues = build_report()  # already sorted, worst hub first
    return render_template_string(PAGE, rows=rows, data_issues=data_issues)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)