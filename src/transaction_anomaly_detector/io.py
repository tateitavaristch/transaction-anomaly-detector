"""Leitura e escrita de transações em CSV/JSON (somente biblioteca padrão)."""
from __future__ import annotations

import csv
import json
from pathlib import Path

from .models import Transaction

FIELDS = ["tx_id", "account_id", "timestamp", "amount", "tx_type",
          "beneficiary_id", "channel", "country", "device_id", "ip_id",
          "account_age_days", "label"]


def read_transactions(path: str | Path) -> list[Transaction]:
    path = Path(path)
    if path.suffix.lower() == ".json":
        rows = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(rows, dict):
            rows = rows.get("transactions", [])
        return [Transaction.from_dict(row) for row in rows]
    with path.open(newline="", encoding="utf-8") as fh:
        return [Transaction.from_dict(row) for row in csv.DictReader(fh)]


def write_transactions(transactions: list[Transaction],
                       path: str | Path) -> Path:
    path = Path(path)
    rows = [tx.to_dict() for tx in transactions]
    if path.suffix.lower() == ".json":
        path.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
    else:
        with path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
    return path
