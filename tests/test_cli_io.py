import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from transaction_anomaly_detector import generate
from transaction_anomaly_detector.cli import main
from transaction_anomaly_detector.io import read_transactions, write_transactions


class TestIo(unittest.TestCase):
    def test_csv_roundtrip(self):
        txs = generate(seed=42, accounts=5)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "txs.csv"
            write_transactions(txs, path)
            back = read_transactions(path)
        self.assertEqual([t.to_dict() for t in txs],
                         [t.to_dict() for t in back])

    def test_json_roundtrip(self):
        txs = generate(seed=42, accounts=5)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "txs.json"
            write_transactions(txs, path)
            back = read_transactions(path)
        self.assertEqual(len(back), len(txs))
        self.assertEqual(back[0].tx_id, txs[0].tx_id)


class TestCli(unittest.TestCase):
    def test_generate_detect_evaluate_rules(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = str(Path(tmp) / "txs.csv")
            self.assertEqual(main(["generate", "--seed", "42",
                                   "--accounts", "10",
                                   "--output", csv_path]), 0)
            self.assertTrue(Path(csv_path).exists())

            md_path = str(Path(tmp) / "alertas.md")
            self.assertEqual(main(["detect", "--input", csv_path,
                                   "--output", md_path]), 0)
            self.assertIn("Fila de alertas",
                          Path(md_path).read_text(encoding="utf-8"))

            json_path = str(Path(tmp) / "alertas.json")
            self.assertEqual(main(["detect", "--input", csv_path,
                                   "--format", "json",
                                   "--output", json_path]), 0)
            payload = json.loads(Path(json_path).read_text(encoding="utf-8"))
            self.assertIn("alerts", payload)
            self.assertGreater(payload["total_transactions"], 0)

            eval_path = str(Path(tmp) / "avaliacao.json")
            self.assertEqual(main(["evaluate", "--input", csv_path,
                                   "--format", "json",
                                   "--output", eval_path]), 0)
            result = json.loads(Path(eval_path).read_text(encoding="utf-8"))
            self.assertIn("precision", result)
            self.assertIn("threshold_sweep", result)

        self.assertEqual(main(["rules"]), 0)
        self.assertEqual(main(["demo", "--accounts", "10", "--top", "2"]), 0)


if __name__ == "__main__":
    unittest.main()
