"""Detector explicável de anomalias transacionais sobre dados sintéticos.

Processa o fluxo em ordem cronológica, mantendo o histórico de cada conta
(perfil) e índices globais de dispositivo/IP. Cada transação recebe um score
0-100 (soma dos pesos das regras disparadas, com teto) e a explicação regra
a regra: evidência, peso, fonte pública do sinal e explicações legítimas
possíveis. O resultado é uma fila de alertas para revisão humana — nunca um
veredito automático.
"""
from __future__ import annotations

import json
import statistics
from collections import defaultdict
from datetime import timedelta
from pathlib import Path

from .models import Alert, Transaction, TriggeredRule

_RULES_PATH = Path(__file__).with_name("rules.json")


def load_rules(path: str | Path | None = None) -> dict:
    with open(path or _RULES_PATH, encoding="utf-8") as fh:
        return json.load(fh)


class Detector:
    def __init__(self, rules_config: dict | None = None) -> None:
        self.config = rules_config or load_rules()
        self.rules = {r["id"]: r for r in self.config["rules"]}
        self.alert_threshold = int(self.config.get("alert_threshold", 20))
        self.positive_threshold = int(self.config.get("positive_threshold", 40))

    # -- utilidades -----------------------------------------------------
    def _trigger(self, rule_id: str, evidence: str) -> TriggeredRule:
        rule = self.rules[rule_id]
        return TriggeredRule(
            rule_id=rule_id,
            name=rule["name"],
            weight=int(rule["weight"]),
            evidence=evidence,
            source=rule["source"],
            legitimate_explanations=list(rule.get("legitimate_explanations", [])),
        )

    def _params(self, rule_id: str) -> dict:
        return self.rules[rule_id].get("params", {})

    def band_for(self, score: int) -> tuple[str, str]:
        for band in sorted(self.config["bands"], key=lambda b: -b["min_score"]):
            if score >= band["min_score"]:
                return band["band"], band["recommendation"]
        return "sem alerta", "Sem ação."

    # -- núcleo ---------------------------------------------------------
    def score_all(self, transactions: list[Transaction]) -> list[Alert]:
        """Pontua todas as transações (inclusive as sem alerta)."""
        ordered = sorted(transactions, key=lambda t: (t.timestamp, t.tx_id))
        history: dict[str, list[Transaction]] = defaultdict(list)
        device_accounts: dict[str, set[str]] = defaultdict(set)
        ip_accounts: dict[str, set[str]] = defaultdict(set)
        results: list[Alert] = []

        for tx in ordered:
            past = history[tx.account_id]
            triggered: list[TriggeredRule] = []
            amounts = [p.amount for p in past if p.tx_type != "deposit"]
            median = statistics.median(amounts) if amounts else 0.0

            # 1. Velocidade: muitas transações em janela curta
            p = self._params("velocity_count")
            window_start = tx.timestamp - timedelta(minutes=p["window_minutes"])
            recent = [t for t in past if t.timestamp >= window_start]
            if len(recent) + 1 >= p["min_count"]:
                triggered.append(self._trigger(
                    "velocity_count",
                    f"{len(recent) + 1} transações da conta em {p['window_minutes']} min "
                    f"(limiar: {p['min_count']})."))

            # 2. Valor muito acima do perfil
            p = self._params("amount_outlier")
            if (len(amounts) >= p["min_history"] and median > 0
                    and tx.amount >= p["min_amount"]
                    and tx.amount > p["median_multiplier"] * median):
                triggered.append(self._trigger(
                    "amount_outlier",
                    f"valor {tx.amount:.2f} é {tx.amount / median:.1f}x a mediana "
                    f"histórica da conta ({median:.2f})."))

            # 3. Horário atípico (madrugada nunca usada)
            p = self._params("unusual_hour")
            if len(past) >= p["min_history"]:
                seen_hours = {t.timestamp.hour for t in past}
                if (p["night_start"] <= tx.timestamp.hour < p["night_end"]
                        and tx.timestamp.hour not in seen_hours):
                    triggered.append(self._trigger(
                        "unusual_hour",
                        f"transação às {tx.timestamp.hour:02d}h; a conta nunca "
                        f"movimentou nesse horário em {len(past)} transações anteriores."))

            # 4. País nunca visto
            p = self._params("unusual_location")
            if len(past) >= p["min_history"]:
                seen_countries = {t.country for t in past}
                if tx.country not in seen_countries:
                    triggered.append(self._trigger(
                        "unusual_location",
                        f"país {tx.country} nunca visto; histórico só em "
                        f"{', '.join(sorted(seen_countries))}."))

            # 5. Beneficiário novo com valor relevante
            p = self._params("new_beneficiary_large")
            if tx.beneficiary_id and len(past) >= p["min_history"] and median > 0:
                known = {t.beneficiary_id for t in past if t.beneficiary_id}
                if (tx.beneficiary_id not in known
                        and tx.amount >= p["min_amount"]
                        and tx.amount > p["median_multiplier"] * median):
                    triggered.append(self._trigger(
                        "new_beneficiary_large",
                        f"beneficiário {tx.beneficiary_id} nunca recebeu da conta e o "
                        f"valor {tx.amount:.2f} supera {p['median_multiplier']:.0f}x a "
                        f"mediana ({median:.2f})."))

            # 6. Fracionamento aparente logo abaixo de limite
            p = self._params("structuring")
            low = p["band_ratio"] * p["limit"]
            if low <= tx.amount < p["limit"]:
                since = tx.timestamp - timedelta(hours=p["window_hours"])
                similar = [t for t in past
                           if t.timestamp >= since and low <= t.amount < p["limit"]]
                if len(similar) + 1 >= p["min_count"]:
                    total = sum(t.amount for t in similar) + tx.amount
                    triggered.append(self._trigger(
                        "structuring",
                        f"{len(similar) + 1} transações entre {low:.0f} e "
                        f"{p['limit']:.0f} em {p['window_hours']}h, somando "
                        f"{total:.2f} — padrão compatível com fracionamento."))

            # 7. Entrada e saída rápidas (mula / abuso de bônus)
            p = self._params("rapid_in_out")
            if tx.tx_type in {"withdrawal", "transfer"} and tx.amount >= p["min_amount"]:
                since = tx.timestamp - timedelta(hours=p["window_hours"])
                deposits = [t for t in past
                            if t.tx_type == "deposit" and t.timestamp >= since
                            and tx.amount >= p["min_ratio"] * t.amount]
                if deposits:
                    dep = deposits[-1]
                    minutes = (tx.timestamp - dep.timestamp).total_seconds() / 60
                    triggered.append(self._trigger(
                        "rapid_in_out",
                        f"saída de {tx.amount:.2f} apenas {minutes:.0f} min após "
                        f"depósito de {dep.amount:.2f} "
                        f"({tx.amount / dep.amount:.0%} do valor)."))

            # 8. Teste de cartão: microtransações repetidas
            p = self._params("card_testing")
            if tx.tx_type == "card_payment" and tx.amount <= p["max_amount"]:
                since = tx.timestamp - timedelta(minutes=p["window_minutes"])
                micro = [t for t in past
                         if t.tx_type == "card_payment" and t.timestamp >= since
                         and t.amount <= p["max_amount"]]
                if len(micro) + 1 >= p["min_count"]:
                    triggered.append(self._trigger(
                        "card_testing",
                        f"{len(micro) + 1} pagamentos de cartão de até "
                        f"{p['max_amount']:.2f} em {p['window_minutes']} min."))

            # 9. Dispositivo nunca visto na conta
            p = self._params("new_device")
            if tx.device_id and len(past) >= p["min_history"]:
                known_devices = {t.device_id for t in past if t.device_id}
                if known_devices and tx.device_id not in known_devices:
                    triggered.append(self._trigger(
                        "new_device",
                        f"dispositivo {tx.device_id} nunca usado pela conta "
                        f"(histórico: {', '.join(sorted(known_devices))})."))

            # 10. Mesmo dispositivo/IP em várias contas
            p = self._params("shared_device")
            shared = []
            if tx.device_id:
                accounts = device_accounts[tx.device_id] | {tx.account_id}
                if len(accounts) >= p["min_accounts"]:
                    shared.append(f"dispositivo {tx.device_id} já operou "
                                  f"{len(accounts)} contas")
            if tx.ip_id:
                accounts = ip_accounts[tx.ip_id] | {tx.account_id}
                if len(accounts) >= p["min_accounts"]:
                    shared.append(f"IP {tx.ip_id} já operou {len(accounts)} contas")
            if shared:
                triggered.append(self._trigger("shared_device", "; ".join(shared) + "."))

            # 11. Conta nova com valor alto
            p = self._params("new_account_high_value")
            if (tx.account_age_days <= p["max_age_days"]
                    and tx.amount >= p["min_amount"]):
                triggered.append(self._trigger(
                    "new_account_high_value",
                    f"conta com {tx.account_age_days} dia(s) movimentando "
                    f"{tx.amount:.2f} (limiar {p['min_amount']:.0f})."))

            # 12. Conta dormente reativada com valor alto
            p = self._params("dormant_reactivation")
            if past and median > 0:
                gap_days = (tx.timestamp - past[-1].timestamp).days
                if (gap_days >= p["min_gap_days"]
                        and tx.amount >= p["min_amount"]
                        and tx.amount > p["median_multiplier"] * median):
                    triggered.append(self._trigger(
                        "dormant_reactivation",
                        f"conta sem movimentar há {gap_days} dias e agora "
                        f"movimenta {tx.amount:.2f} "
                        f"({tx.amount / median:.1f}x a mediana)."))

            score = min(100, sum(r.weight for r in triggered))
            band, recommendation = self.band_for(score)
            results.append(Alert(
                tx_id=tx.tx_id, account_id=tx.account_id, timestamp=tx.timestamp,
                amount=tx.amount, score=score, band=band,
                recommendation=recommendation, rules=triggered, label=tx.label))

            history[tx.account_id].append(tx)
            if tx.device_id:
                device_accounts[tx.device_id].add(tx.account_id)
            if tx.ip_id:
                ip_accounts[tx.ip_id].add(tx.account_id)

        return results

    def alerts(self, transactions: list[Transaction],
               threshold: int | None = None) -> list[Alert]:
        """Fila de alertas para revisão humana, do maior score para o menor."""
        limit = self.alert_threshold if threshold is None else threshold
        found = [a for a in self.score_all(transactions) if a.score >= limit]
        return sorted(found, key=lambda a: (-a.score, a.timestamp, a.tx_id))
