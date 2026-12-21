import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from transaction_anomaly_detector import PATTERNS, evaluate, generate, threshold_sweep


class TestGenerator(unittest.TestCase):
    def test_deterministic_by_seed(self):
        a = generate(seed=42, accounts=10)
        b = generate(seed=42, accounts=10)
        self.assertEqual([t.to_dict() for t in a], [t.to_dict() for t in b])
        c = generate(seed=43, accounts=10)
        self.assertNotEqual([t.to_dict() for t in a], [t.to_dict() for t in c])

    def test_labels_and_patterns(self):
        txs = generate(seed=42, accounts=40)
        labels = {t.label for t in txs}
        self.assertIn("legitimate", labels)
        for pattern in PATTERNS:
            self.assertIn(pattern, labels)
        anomalies = [t for t in txs if t.is_anomaly]
        self.assertGreater(len(anomalies), 0)
        self.assertLess(len(anomalies), len(txs) // 2)

    def test_chronological_and_unique_ids(self):
        txs = generate(seed=7, accounts=20)
        self.assertEqual(len({t.tx_id for t in txs}), len(txs))
        stamps = [t.timestamp for t in txs]
        self.assertEqual(stamps, sorted(stamps))


class TestEvaluate(unittest.TestCase):
    def test_metrics_on_synthetic_set(self):
        result = evaluate(generate(seed=42, accounts=40))
        self.assertEqual(result["total"],
                         result["anomalies"] + result["legitimate"])
        self.assertGreaterEqual(result["precision"], 0.9)
        self.assertGreaterEqual(result["recall"], 0.5)
        # Todo episódio injetado gera ao menos um alerta na seed padrão.
        self.assertEqual(result["episode_recall"], 1.0)
        self.assertEqual(set(result["recall_by_pattern"]), set(PATTERNS))
        # Padrões de evento único são detectados por completo.
        self.assertEqual(
            result["recall_by_pattern"]["account_takeover"]["recall"], 1.0)
        self.assertEqual(
            result["recall_by_pattern"]["money_mule"]["recall"], 1.0)

    def test_threshold_sweep_monotonic_recall(self):
        sweep = threshold_sweep(generate(seed=42, accounts=40))
        recalls = [row["recall"] for row in sweep]
        self.assertEqual(recalls, sorted(recalls, reverse=True))

    def test_evaluate_empty(self):
        result = evaluate([])
        self.assertEqual(result["total"], 0)
        self.assertEqual(result["precision"], 0.0)


if __name__ == "__main__":
    unittest.main()
