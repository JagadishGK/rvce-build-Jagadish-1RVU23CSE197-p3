# P3 – Late Delivery Report

A small Flask app that shows, for each hub, how many shipments were due, how many were delivered on time, how many breached their promised time, and the breach %. Report date is **2026-12-08**.

## How to run
```bash
pip install flask pytest
python app.py
```
Open **http://127.0.0.1:5000**

Run tests:
```bash
pytest -q
```

## Project structure
```
data/
  p3_shipments.csv   # one row per shipment
  p3_holidays.txt    # hub holidays (no deliveries)
report.py            # loading, date parsing, holiday shift, per-hub counts
app.py               # Flask page that shows the report table
test_report.py       # tests from hand-checked rows
ASSUMPTIONS.md       # decisions on the open points (committed first)
SUBMIT.md            # how to run, first prompt, AI mistake, bug, next steps
```

## How it works
1. Load shipments and holidays from the `data/` folder (relative path).
2. Parse dates in both formats: `2026-12-04 18:30` and `04/12/2026 18:30` (DD/MM/YYYY).
3. If a deadline falls on that hub's holiday, move it to the next working day.
4. Leave out rows with bad data (promise before creation) and list them separately.
5. Count each due shipment as on time (delivered by the deadline) or breached (late, or still not delivered).
6. Show one row per hub, worst breach % first.

See `ASSUMPTIONS.md` for every decision, with the row IDs it affects.
