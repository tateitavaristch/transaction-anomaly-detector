"""Gerador de transações sintéticas rotuladas.

Cria contas fictícias com perfil próprio (mediana de gasto, beneficiários
habituais, horário típico, país, dispositivo) e injeta padrões anômalos
documentados nas fontes públicas citadas nas regras: conta mula / entrada e
saída rápidas, teste de cartão, tomada de conta, fracionamento aparente e
rajada de velocidade em dispositivo compartilhado. Tudo é inventado e
reproduzível por seed; nenhum dado real é usado ou imitado de perto.
"""
from __future__ import annotations

import random
from datetime import datetime, timedelta

from .models import Transaction

PATTERNS = (
    "money_mule",
    "card_testing",
    "account_takeover",
    "structuring",
    "velocity_shared_device",
)

_START = datetime(2026, 1, 5, 9, 0, 0)


class _Account:
    def __init__(self, rng: random.Random, index: int) -> None:
        self.account_id = f"acct-{index:04d}"
        self.median_spend = rng.choice([80, 150, 300, 600, 1200])
        self.beneficiaries = [f"ben-{index:04d}-{j}" for j in range(rng.randint(3, 6))]
        self.device_id = f"dev-{index:04d}"
        self.ip_id = f"ip-{index:04d}"
        self.country = "BR"
        self.age_days = rng.randint(180, 1500)
        self.typical_hours = list(range(7, 23))


def _legitimate(rng: random.Random, acct: _Account, tx_id: str,
                when: datetime) -> Transaction:
    amount = max(5.0, rng.lognormvariate(0, 0.45) * acct.median_spend)
    tx_type = rng.choices(
        ["transfer", "card_payment", "withdrawal", "deposit"],
        weights=[55, 30, 5, 10])[0]
    beneficiary = rng.choice(acct.beneficiaries) if tx_type == "transfer" else ""
    return Transaction(
        tx_id=tx_id, account_id=acct.account_id, timestamp=when,
        amount=round(amount, 2), tx_type=tx_type, beneficiary_id=beneficiary,
        country=acct.country, device_id=acct.device_id, ip_id=acct.ip_id,
        account_age_days=acct.age_days, label="legitimate")


def generate(seed: int = 42, accounts: int = 40,
             legitimate_per_account: int = 30,
             anomaly_accounts: int | None = None) -> list[Transaction]:
    """Gera o conjunto rotulado. Determinístico para a mesma seed."""
    rng = random.Random(seed)
    if anomaly_accounts is None:
        anomaly_accounts = max(5, accounts // 2)
    txs: list[Transaction] = []
    counter = 0

    def next_id() -> str:
        nonlocal counter
        counter += 1
        return f"tx-{counter:06d}"

    accts = [_Account(rng, i + 1) for i in range(accounts)]
    # Histórico legítimo de cada conta ao longo de ~60 dias.
    for acct in accts:
        for _ in range(legitimate_per_account):
            when = _START + timedelta(
                days=rng.randint(0, 59),
                hours=rng.choice(acct.typical_hours) - 9,
                minutes=rng.randint(0, 59))
            txs.append(_legitimate(rng, acct, next_id(), when))

    # Injeção de padrões anômalos depois do histórico (dia 61+).
    base = _START + timedelta(days=61)
    chosen = rng.sample(accts, min(anomaly_accounts, len(accts)))
    for i, acct in enumerate(chosen):
        pattern = PATTERNS[i % len(PATTERNS)]
        start = base + timedelta(days=rng.randint(0, 6),
                                 hours=rng.randint(0, 10),
                                 minutes=rng.randint(0, 59))
        if pattern == "money_mule":
            # Conta nova: depósito alto e saída quase total em minutos.
            mule_age = rng.randint(0, 5)
            deposit = round(rng.uniform(6000, 15000), 2)
            txs.append(Transaction(
                tx_id=next_id(), account_id=acct.account_id, timestamp=start,
                amount=deposit, tx_type="deposit", country=acct.country,
                device_id=acct.device_id, ip_id=acct.ip_id,
                account_age_days=mule_age, label=pattern))
            txs.append(Transaction(
                tx_id=next_id(), account_id=acct.account_id,
                timestamp=start + timedelta(minutes=rng.randint(10, 90)),
                amount=round(deposit * rng.uniform(0.85, 0.98), 2),
                tx_type="transfer", beneficiary_id=f"ben-novo-{i}",
                country=acct.country, device_id=acct.device_id,
                ip_id=acct.ip_id, account_age_days=mule_age, label=pattern))
        elif pattern == "card_testing":
            for j in range(rng.randint(5, 8)):
                txs.append(Transaction(
                    tx_id=next_id(), account_id=acct.account_id,
                    timestamp=start + timedelta(minutes=j * rng.randint(1, 4)),
                    amount=round(rng.uniform(0.5, 4.9), 2),
                    tx_type="card_payment", country=acct.country,
                    device_id=f"dev-desconhecido-{i}", ip_id=f"ip-desconhecido-{i}",
                    account_age_days=acct.age_days, label=pattern))
        elif pattern == "account_takeover":
            # Madrugada, país novo, beneficiário novo, valor muito acima do perfil.
            when = start.replace(hour=rng.randint(1, 4), minute=rng.randint(0, 59))
            txs.append(Transaction(
                tx_id=next_id(), account_id=acct.account_id, timestamp=when,
                amount=round(max(3000.0, acct.median_spend * rng.uniform(8, 20)), 2),
                tx_type="transfer", beneficiary_id=f"ben-novo-{i}",
                country=rng.choice(["US", "GB", "DE", "NG"]),
                device_id=f"dev-desconhecido-{i}", ip_id=f"ip-desconhecido-{i}",
                account_age_days=acct.age_days, label=pattern))
        elif pattern == "structuring":
            for j in range(rng.randint(3, 5)):
                txs.append(Transaction(
                    tx_id=next_id(), account_id=acct.account_id,
                    timestamp=start + timedelta(hours=j * rng.randint(1, 4)),
                    amount=round(rng.uniform(8200, 9850), 2),
                    tx_type="transfer",
                    beneficiary_id=rng.choice(acct.beneficiaries),
                    country=acct.country, device_id=acct.device_id,
                    ip_id=acct.ip_id, account_age_days=acct.age_days,
                    label=pattern))
        elif pattern == "velocity_shared_device":
            # Rajada em dispositivo/IP compartilhados entre várias contas.
            for j in range(rng.randint(6, 9)):
                txs.append(Transaction(
                    tx_id=next_id(), account_id=acct.account_id,
                    timestamp=start + timedelta(minutes=j * rng.randint(2, 6)),
                    amount=round(rng.uniform(200, 900), 2),
                    tx_type="transfer", beneficiary_id=f"ben-novo-{i}",
                    country=acct.country, device_id="dev-compartilhado",
                    ip_id="ip-compartilhado",
                    account_age_days=acct.age_days, label=pattern))

    txs.sort(key=lambda t: (t.timestamp, t.tx_id))
    return txs
