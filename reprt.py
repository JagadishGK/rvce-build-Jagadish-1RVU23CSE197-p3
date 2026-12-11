"""P3 Late Delivery Report - data loading."""

import csv
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Optional

DATA_DIR = Path(__file__).resolve().parent / "data"
SHIPMENTS_FILE = DATA_DIR / "p3_shipments.csv"
HOLIDAYS_FILE = DATA_DIR / "p3_holidays.txt"

# Tried in order. The slash format is DD/MM/YYYY (see ASSUMPTIONS.md #2).
DATETIME_FORMATS = ("%Y-%m-%d %H:%M", "%d/%m/%Y %H:%M")


@dataclass
class Shipment:
    shipment_id: str
    hub: str
    created_at: datetime
    promised_by: datetime
    delivered_at: Optional[datetime]  # None if not delivered yet


def parse_datetime(value: str) -> datetime:
    """Parse a timestamp using the known formats only. Raises ValueError if none match."""
    value = value.strip()
    for fmt in DATETIME_FORMATS:
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    raise ValueError(f"Unrecognised datetime format: {value!r}")


def parse_optional_datetime(value: Optional[str]) -> Optional[datetime]:
    """Blank or missing becomes None; anything else must parse."""
    if value is None or not value.strip():
        return None
    return parse_datetime(value)


def load_shipments(path: Path = SHIPMENTS_FILE) -> list[Shipment]:
    shipments = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for line_no, row in enumerate(reader, start=2):  # line 1 is the header
            try:
                shipments.append(
                    Shipment(
                        shipment_id=row["shipment_id"].strip(),
                        hub=row["hub"].strip(),
                        created_at=parse_datetime(row["created_at"]),
                        promised_by=parse_datetime(row["promised_by"]),
                        delivered_at=parse_optional_datetime(row["delivered_at"]),
                    )
                )
            except (ValueError, KeyError, AttributeError) as e:
                raise ValueError(f"{path.name} line {line_no}: {e}") from e
    return shipments


def load_holidays(path: Path = HOLIDAYS_FILE) -> set[tuple[str, date]]:
    """Returns {(hub, date)}. Skips blank lines and lines starting with '#'."""
    holidays = set()
    with open(path, encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) != 2:
                raise ValueError(f"{path.name} line {line_no}: expected 'HUB YYYY-MM-DD', got {line!r}")
            hub, day = parts
            holidays.add((hub, datetime.strptime(day, "%Y-%m-%d").date()))
    return holidays


# ---------------------------------------------------------------------------
# Report logic
# ---------------------------------------------------------------------------

REPORT_TIME = datetime(2026, 12, 8, 23, 59, 59)  # end of day 8 Dec 2026


def adjust_deadline(hub: str, promised_by: datetime, holidays: set[tuple[str, date]]) -> datetime:
    """If promised_by falls on a holiday for this hub, push it to the next
    non-holiday day for that hub, keeping the same time. Other hubs unaffected."""
    deadline = promised_by
    while (hub, deadline.date()) in holidays:
        deadline += timedelta(days=1)
    return deadline


def validate(s: Shipment) -> Optional[str]:
    """Returns a reason string if the row is bad data, else None."""
    if s.promised_by < s.created_at:
        return f"promised_by ({s.promised_by}) is before created_at ({s.created_at})"
    return None


def build_report(
    shipments: Optional[list[Shipment]] = None,
    holidays: Optional[set[tuple[str, date]]] = None,
    report_time: datetime = REPORT_TIME,
) -> tuple[list[dict], list[dict]]:
    """Returns (rows, data_issues).
    rows: one dict per hub {hub, due, on_time, breached, breach_pct}, highest breach_pct first.
    data_issues: [{shipment_id, hub, reason}] for rows left out of all counts."""
    if shipments is None:
        shipments = load_shipments()
    if holidays is None:
        holidays = load_holidays()

    counts: dict[str, dict] = {}
    data_issues: list[dict] = []

    for s in shipments:
        reason = validate(s)
        if reason:
            data_issues.append({"shipment_id": s.shipment_id, "hub": s.hub, "reason": reason})
            continue

        deadline = adjust_deadline(s.hub, s.promised_by, holidays)
        if deadline > report_time:
            continue  # not due yet

        c = counts.setdefault(s.hub, {"hub": s.hub, "due": 0, "on_time": 0, "breached": 0})
        c["due"] += 1
        if s.delivered_at is not None and s.delivered_at <= deadline:
            c["on_time"] += 1
        else:
            # undelivered past deadline, or delivered after deadline
            c["breached"] += 1

    rows = []
    for c in counts.values():
        c["breach_pct"] = round(c["breached"] / c["due"] * 100, 1) if c["due"] else 0.0
        rows.append(c)
    rows.sort(key=lambda r: (-r["breach_pct"], r["hub"]))
    return rows, data_issues


if __name__ == "__main__":
    rows, data_issues = build_report()
    print(f"{'hub':<10} {'due':>4} {'on_time':>8} {'breached':>9} {'breach_pct':>11}")
    for r in rows:
        print(f"{r['hub']:<10} {r['due']:>4} {r['on_time']:>8} {r['breached']:>9} {r['breach_pct']:>10.1f}%")
    print("\nData issues:")
    for d in data_issues:
        print(f"  {d['shipment_id']} ({d['hub']}): {d['reason']}")