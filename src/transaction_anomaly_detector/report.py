"""Relatório de alertas em Markdown: fila explicada para revisão humana."""
from __future__ import annotations

from .models import Alert


def alerts_to_markdown(alerts: list[Alert], total_transactions: int,
                       rules_version: str = "") -> str:
    lines = [
        "# Fila de alertas — anomalias transacionais (dados sintéticos)",
        "",
        f"Transações analisadas: **{total_transactions}** · "
        f"alertas na fila: **{len(alerts)}**"
        + (f" · regras v{rules_version}" if rules_version else ""),
        "",
        "> Score é soma de pesos heurísticos de triagem, não probabilidade. "
        "Cada alerta exige revisão humana; explicações legítimas possíveis "
        "acompanham cada regra disparada.",
        "",
    ]
    if not alerts:
        lines.append("Nenhum alerta acima do limiar configurado.")
        return "\n".join(lines) + "\n"
    for alert in alerts:
        lines += [
            f"## {alert.tx_id} — score {alert.score} ({alert.band})",
            "",
            f"- Conta: `{alert.account_id}` · "
            f"{alert.timestamp.isoformat(sep=' ', timespec='minutes')} · "
            f"valor {alert.amount:.2f}",
            f"- Recomendação: {alert.recommendation}",
            "",
            "| Regra | Peso | Evidência |",
            "|---|---|---|",
        ]
        for rule in alert.rules:
            lines.append(f"| {rule.name} (`{rule.rule_id}`) | {rule.weight} "
                         f"| {rule.evidence} |")
        lines.append("")
        for rule in alert.rules:
            legit = "; ".join(rule.legitimate_explanations)
            lines.append(f"- **{rule.rule_id}** — fonte: {rule.source}"
                         + (f" Explicações legítimas possíveis: {legit}." if legit else ""))
        lines.append("")
    return "\n".join(lines) + "\n"


def evaluation_to_markdown(result: dict, sweep: list[dict] | None = None) -> str:
    lines = [
        "# Avaliação sobre dados sintéticos rotulados",
        "",
        f"Limiar de positivo: score ≥ {result['threshold']} · "
        f"transações: {result['total']} "
        f"({result['anomalies']} anômalas injetadas, "
        f"{result['legitimate']} legítimas)",
        "",
        f"- Precisão: **{result['precision']:.3f}** "
        f"({result['true_positives']} acertos, "
        f"{result['false_positives']} falsos positivos)",
        f"- Revocação (recall): **{result['recall']:.3f}** "
        f"({result['false_negatives']} anomalias não sinalizadas)",
        f"- F1: **{result['f1']:.3f}**",
        f"- Revocação por episódio: **{result['episode_recall']:.3f}** "
        f"({result['episodes_detected']}/{result['episodes']} episódios "
        f"injetados geraram ao menos um alerta; as primeiras transações de "
        f"uma rajada são indistinguíveis de uso legítimo)",
        "",
        "## Revocação por padrão injetado",
        "",
        "| Padrão | Detectadas | Total | Revocação |",
        "|---|---|---|---|",
    ]
    for pattern, row in result["recall_by_pattern"].items():
        lines.append(f"| {pattern} | {row['detected']} | {row['total']} "
                     f"| {row['recall']:.3f} |")
    if sweep:
        lines += ["", "## Varredura de limiares", "",
                  "| Limiar | VP | FP | FN | Precisão | Revocação | F1 |",
                  "|---|---|---|---|---|---|---|"]
        for row in sweep:
            lines.append(
                f"| {row['threshold']} | {row['true_positives']} "
                f"| {row['false_positives']} | {row['false_negatives']} "
                f"| {row['precision']:.3f} | {row['recall']:.3f} "
                f"| {row['f1']:.3f} |")
    lines += ["",
              "> Métricas sobre dados sintéticos medem a coerência entre o "
              "gerador e as regras. Não são desempenho em produção nem "
              "promessa de detecção."]
    return "\n".join(lines) + "\n"
