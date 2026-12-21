import sys
import unittest
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from transaction_anomaly_detector import Detector, Transaction, load_rules

BASE = datetime(2026, 1, 5, 10, 0)


def tx(tx_id, when, amount=100.0, **kwargs):
    defaults = dict(account_id="acct-1", tx_type="transfer",
                    beneficiary_id="ben-1", country="BR",
                    device_id="dev-1", ip_id="ip-1", account_age_days=500)
    defaults.update(kwargs)
    return Transaction(tx_id=tx_id, timestamp=when, amount=amount, **defaults)


def history(n=10, amount=100.0):
    return [tx(f"h-{i}", BASE + timedelta(days=i), amount) for i in range(n)]


def rule_ids(alert):
    return {r.rule_id for r in alert.rules}


class TestRulesConfig(unittest.TestCase):
    def test_rules_are_versioned_and_sourced(self):
        config = load_rules()
        self.assertTrue(config["version"])
        self.assertGreaterEqual(len(config["rules"]), 8)
        for rule in config["rules"]:
            self.assertIn("http", rule["source"], rule["id"])
            self.assertGreater(rule["weight"], 0)
            self.assertTrue(rule["legitimate_explanations"], rule["id"])

    def test_rule_ids_unique(self):
        ids = [r["id"] for r in load_rules()["rules"]]
        self.assertEqual(len(ids), len(set(ids)))


class TestDetector(unittest.TestCase):
    def setUp(self):
        self.detector = Detector()

    def last(self, txs):
        return self.detector.score_all(txs)[-1]

    def test_legitimate_history_scores_zero(self):
        alerts = self.detector.score_all(history())
        self.assertTrue(all(a.score == 0 for a in alerts))
        self.assertEqual(self.detector.alerts(history()), [])

    def test_amount_outlier_and_new_beneficiary(self):
        alert = self.last(history() + [
            tx("x", BASE + timedelta(days=11), 5000.0, beneficiary_id="ben-novo")])
        self.assertIn("amount_outlier", rule_ids(alert))
        self.assertIn("new_beneficiary_large", rule_ids(alert))
        self.assertGreaterEqual(alert.score, 40)

    def test_unusual_hour_and_location_and_device(self):
        when = (BASE + timedelta(days=11)).replace(hour=2)
        alert = self.last(history() + [
            tx("x", when, 100.0, country="US", device_id="dev-novo")])
        self.assertIn("unusual_hour", rule_ids(alert))
        self.assertIn("unusual_location", rule_ids(alert))
        self.assertIn("new_device", rule_ids(alert))

    def test_velocity(self):
        burst = [tx(f"b-{i}", BASE + timedelta(days=11, minutes=i * 5))
                 for i in range(6)]
        alert = self.last(history() + burst)
        self.assertIn("velocity_count", rule_ids(alert))

    def test_structuring(self):
        parts = [tx(f"s-{i}", BASE + timedelta(days=11, hours=i * 2), 9000.0)
                 for i in range(3)]
        alert = self.last(history(amount=500.0) + parts)
        self.assertIn("structuring", rule_ids(alert))

    def test_rapid_in_out_and_new_account(self):
        txs = history() + [
            tx("dep", BASE + timedelta(days=11), 10000.0, tx_type="deposit",
               beneficiary_id="", account_age_days=2),
            tx("out", BASE + timedelta(days=11, minutes=30), 9500.0,
               beneficiary_id="ben-novo", account_age_days=2),
        ]
        alert = self.last(txs)
        self.assertIn("rapid_in_out", rule_ids(alert))
        self.assertIn("new_account_high_value", rule_ids(alert))
        self.assertEqual(alert.band, "alto")

    def test_card_testing(self):
        micros = [tx(f"c-{i}", BASE + timedelta(days=11, minutes=i * 2), 2.0,
                     tx_type="card_payment", beneficiary_id="")
                  for i in range(5)]
        alert = self.last(history() + micros)
        self.assertIn("card_testing", rule_ids(alert))

    def test_shared_device_across_accounts(self):
        txs = []
        for acct in ("acct-1", "acct-2", "acct-3"):
            txs.append(tx(f"t-{acct}", BASE, 100.0, account_id=acct,
                          device_id="dev-shared", ip_id="ip-shared"))
        alert = self.last(txs)
        self.assertIn("shared_device", rule_ids(alert))

    def test_dormant_reactivation(self):
        alert = self.last(history() + [
            tx("x", BASE + timedelta(days=200), 5000.0)])
        self.assertIn("dormant_reactivation", rule_ids(alert))

    def test_score_capped_at_100_and_explained(self):
        when = (BASE + timedelta(days=11)).replace(hour=2)
        txs = history() + [
            tx("dep", when - timedelta(minutes=20), 20000.0,
               tx_type="deposit", beneficiary_id="", account_age_days=1),
            tx("x", when, 19000.0, beneficiary_id="ben-novo", country="US",
               device_id="dev-novo", account_age_days=1),
        ]
        alert = self.last(txs)
        self.assertLessEqual(alert.score, 100)
        for rule in alert.rules:
            self.assertTrue(rule.evidence)
            self.assertIn("http", rule.source)
        self.assertIn("revisão humana", alert.recommendation.lower())

    def test_alerts_sorted_by_score_desc(self):
        txs = history() + [
            tx("small", BASE + timedelta(days=11), 600.0,
               beneficiary_id="ben-novo"),
            tx("big", BASE + timedelta(days=12), 9000.0,
               beneficiary_id="ben-novo-2", country="US"),
        ]
        alerts = self.detector.alerts(txs)
        scores = [a.score for a in alerts]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_bands(self):
        self.assertEqual(self.detector.band_for(0)[0], "sem alerta")
        self.assertEqual(self.detector.band_for(20)[0], "baixo")
        self.assertEqual(self.detector.band_for(30)[0], "médio")
        self.assertEqual(self.detector.band_for(70)[0], "alto")


if __name__ == "__main__":
    unittest.main()
