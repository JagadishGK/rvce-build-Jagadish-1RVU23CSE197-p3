"""P3 Late Delivery Report - data loading."""

import csv
from dataclasses import dataclass
from datetime import date, datetime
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


if __name__ == "__main__":
    shipments = load_shipments()
    holidays = load_holidays()
    print(f"Loaded {len(shipments)} shipments, {len(holidays)} holidays")
    for s in shipments:
        print(s)
    print(sorted(holidays))