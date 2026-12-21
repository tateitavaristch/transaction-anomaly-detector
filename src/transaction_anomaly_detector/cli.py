"""CLI: generate | detect | evaluate | demo | rules."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .detector import Detector, load_rules
from .evaluate import evaluate, threshold_sweep
from .generator import generate
from .io import read_transactions, write_transactions
from .report import alerts_to_markdown, evaluation_to_markdown


def _emit(text: str, output: str | None) -> None:
    if output:
        Path(output).write_text(text, encoding="utf-8")
        print(f"escrito em {output}")
    else:
        print(text, end="" if text.endswith("\n") else "\n")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="transaction-anomaly-detector",
        description="Detector explicável de anomalias transacionais "
                    "sobre dados sintéticos (revisão humana, sem veredito).")
    sub = parser.add_subparsers(dest="command", required=True)

    gen = sub.add_parser("generate", help="gera transações sintéticas rotuladas")
    gen.add_argument("--seed", type=int, default=42)
    gen.add_argument("--accounts", type=int, default=40)
    gen.add_argument("--output", default="transactions.csv")

    det = sub.add_parser("detect", help="pontua um arquivo e emite a fila de alertas")
    det.add_argument("--input", required=True, help="CSV ou JSON de transações")
    det.add_argument("--threshold", type=int, default=None,
                     help="score mínimo para entrar na fila (padrão: regras)")
    det.add_argument("--format", choices=["md", "json"], default="md")
    det.add_argument("--output", default=None)

    ev = sub.add_parser("evaluate", help="precisão/revocação sobre dados rotulados")
    ev.add_argument("--input", default=None, help="CSV/JSON rotulado; sem ele, gera")
    ev.add_argument("--seed", type=int, default=42)
    ev.add_argument("--accounts", type=int, default=40)
    ev.add_argument("--threshold", type=int, default=None)
    ev.add_argument("--format", choices=["md", "json"], default="md")
    ev.add_argument("--output", default=None)

    demo = sub.add_parser("demo", help="gera, avalia e mostra os principais alertas")
    demo.add_argument("--seed", type=int, default=42)
    demo.add_argument("--accounts", type=int, default=40)
    demo.add_argument("--top", type=int, default=5)

    sub.add_parser("rules", help="lista as regras versionadas e suas fontes")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    detector = Detector()

    if args.command == "generate":
        txs = generate(seed=args.seed, accounts=args.accounts)
        write_transactions(txs, args.output)
        anomalies = sum(1 for t in txs if t.is_anomaly)
        print(f"{len(txs)} transações sintéticas ({anomalies} anômalas "
              f"rotuladas) escritas em {args.output}")
        return 0

    if args.command == "detect":
        txs = read_transactions(args.input)
        alerts = detector.alerts(txs, threshold=args.threshold)
        if args.format == "json":
            payload = {"total_transactions": len(txs),
                       "rules_version": detector.config.get("version", ""),
                       "alerts": [a.to_dict() for a in alerts]}
            _emit(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                  args.output)
        else:
            _emit(alerts_to_markdown(alerts, len(txs),
                                     detector.config.get("version", "")),
                  args.output)
        return 0

    if args.command == "evaluate":
        txs = (read_transactions(args.input) if args.input
               else generate(seed=args.seed, accounts=args.accounts))
        result = evaluate(txs, detector, threshold=args.threshold)
        if args.format == "json":
            result["threshold_sweep"] = threshold_sweep(txs, detector)
            _emit(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                  args.output)
        else:
            _emit(evaluation_to_markdown(result, threshold_sweep(txs, detector)),
                  args.output)
        return 0

    if args.command == "demo":
        txs = generate(seed=args.seed, accounts=args.accounts)
        result = evaluate(txs, detector)
        print(evaluation_to_markdown(result, threshold_sweep(txs, detector)))
        alerts = detector.alerts(txs)[:args.top]
        print(alerts_to_markdown(alerts, len(txs),
                                 detector.config.get("version", "")))
        return 0

    if args.command == "rules":
        config = load_rules()
        print(f"Regras v{config['version']} — {config['description']}\n")
        for rule in config["rules"]:
            print(f"- {rule['id']} (peso {rule['weight']}): {rule['name']}")
            print(f"  fonte: {rule['source']}")
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
