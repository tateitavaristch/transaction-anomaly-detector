"""Modelos de dados: transação sintética e alerta explicável."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass(frozen=True)
class Transaction:
    """Uma transação sintética. Nenhum campo corresponde a pessoa real."""

    tx_id: str
    account_id: str
    timestamp: datetime
    amount: float
    tx_type: str = "transfer"  # transfer | deposit | withdrawal | card_payment
    beneficiary_id: str = ""
    channel: str = "app"
    country: str = "BR"
    device_id: str = ""
    ip_id: str = ""
    account_age_days: int = 365
    label: str = ""  # "" ou "legitimate" = legítima; senão, nome do padrão

    @property
    def is_anomaly(self) -> bool:
        return bool(self.label) and self.label != "legitimate"

    def to_dict(self) -> dict:
        return {
            "tx_id": self.tx_id,
            "account_id": self.account_id,
            "timestamp": self.timestamp.isoformat(),
            "amount": round(self.amount, 2),
            "tx_type": self.tx_type,
            "beneficiary_id": self.beneficiary_id,
            "channel": self.channel,
            "country": self.country,
            "device_id": self.device_id,
            "ip_id": self.ip_id,
            "account_age_days": self.account_age_days,
            "label": self.label,
        }

    @classmethod
    def from_dict(cls, row: dict) -> "Transaction":
        ts = row["timestamp"]
        if isinstance(ts, str):
            ts = datetime.fromisoformat(ts)
        return cls(
            tx_id=str(row["tx_id"]),
            account_id=str(row["account_id"]),
            timestamp=ts,
            amount=float(row["amount"]),
            tx_type=str(row.get("tx_type") or "transfer"),
            beneficiary_id=str(row.get("beneficiary_id") or ""),
            channel=str(row.get("channel") or "app"),
            country=str(row.get("country") or "BR"),
            device_id=str(row.get("device_id") or ""),
            ip_id=str(row.get("ip_id") or ""),
            account_age_days=int(float(row.get("account_age_days") or 365)),
            label=str(row.get("label") or ""),
        )


@dataclass
class TriggeredRule:
    rule_id: str
    name: str
    weight: int
    evidence: str
    source: str
    legitimate_explanations: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "rule_id": self.rule_id,
            "name": self.name,
            "weight": self.weight,
            "evidence": self.evidence,
            "source": self.source,
            "legitimate_explanations": list(self.legitimate_explanations),
        }


@dataclass
class Alert:
    tx_id: str
    account_id: str
    timestamp: datetime
    amount: float
    score: int
    band: str
    recommendation: str
    rules: list[TriggeredRule] = field(default_factory=list)
    label: str = ""

    def to_dict(self) -> dict:
        return {
            "tx_id": self.tx_id,
            "account_id": self.account_id,
            "timestamp": self.timestamp.isoformat(),
            "amount": round(self.amount, 2),
            "score": self.score,
            "band": self.band,
            "recommendation": self.recommendation,
            "label": self.label,
            "rules": [r.to_dict() for r in self.rules],
        }
