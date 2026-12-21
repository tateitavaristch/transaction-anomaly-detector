"""Avaliação sobre o conjunto sintético rotulado.

Precisão, revocação (recall) e F1 no limiar de positivo, revocação por
padrão injetado e varredura de limiares. Métricas sobre dados sintéticos
medem coerência entre gerador e regras — não desempenho em produção.
"""
from __future__ import annotations

from collections import Counter, defaultdict

from .detector import Detector
from .models import Transaction


def evaluate(transactions: list[Transaction], detector: Detector | None = None,
             threshold: int | None = None) -> dict:
    detector = detector or Detector()
    limit = detector.positive_threshold if threshold is None else threshold
    scored = {a.tx_id: a for a in detector.score_all(transactions)}

    tp = fp = fn = tn = 0
    per_pattern_total: Counter = Counter()
    per_pattern_hit: Counter = Counter()
    for tx in transactions:
        predicted = scored[tx.tx_id].score >= limit
        if tx.is_anomaly:
            per_pattern_total[tx.label] += 1
            if predicted:
                tp += 1
                per_pattern_hit[tx.label] += 1
            else:
                fn += 1
        elif predicted:
            fp += 1
        else:
            tn += 1

    # Revocação por episódio: um padrão em rajada (ex.: teste de cartão) só
    # vira anomalia observável depois de algumas transações; as primeiras são
    # indistinguíveis de uso legítimo. Por isso medimos também se cada
    # episódio (conta + padrão) gerou ao menos um alerta.
    episodes: dict[tuple[str, str], bool] = {}
    for tx in transactions:
        if tx.is_anomaly:
            key = (tx.account_id, tx.label)
            episodes[key] = episodes.get(key, False) or scored[tx.tx_id].score >= limit
    episodes_hit = sum(1 for hit in episodes.values() if hit)

    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "threshold": limit,
        "total": len(transactions),
        "anomalies": tp + fn,
        "legitimate": fp + tn,
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "true_negatives": tn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "episodes": len(episodes),
        "episodes_detected": episodes_hit,
        "episode_recall": round(episodes_hit / len(episodes), 4) if episodes else 0.0,
        "recall_by_pattern": {
            pattern: {
                "detected": per_pattern_hit[pattern],
                "total": total,
                "recall": round(per_pattern_hit[pattern] / total, 4) if total else 0.0,
            }
            for pattern, total in sorted(per_pattern_total.items())
        },
    }


def threshold_sweep(transactions: list[Transaction],
                    detector: Detector | None = None,
                    thresholds: tuple[int, ...] = (20, 30, 40, 50, 60, 70)) -> list[dict]:
    detector = detector or Detector()
    rows = []
    for limit in thresholds:
        result = evaluate(transactions, detector, threshold=limit)
        rows.append({key: result[key] for key in (
            "threshold", "true_positives", "false_positives",
            "false_negatives", "precision", "recall", "f1")})
    return rows
