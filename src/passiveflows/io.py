import csv
import json
from pathlib import Path


def ensure_dir(path: str) -> None:
    Path(path).mkdir(parents=True, exist_ok=True)


def _coerce(v: str):
    if v is None:
        return None
    s = v.strip()
    if s.lower() in {"true", "false"}:
        return s.lower() == "true"
    try:
        if s == "":
            return ""
        if "." in s or "e" in s.lower():
            return float(s)
        return int(s)
    except Exception:
        return s


def read_csv_records(path: str):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return [{k: _coerce(v) for k, v in r.items()} for r in rows]


def write_csv_records(path: str, records, fieldnames=None):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    if not records:
        return
    fields = fieldnames or list(records[0].keys())
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in records:
            w.writerow(r)


def read_json(path: str):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path: str, payload):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(payload, indent=2), encoding="utf-8")
