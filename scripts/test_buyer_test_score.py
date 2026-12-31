"""Run: python3 scripts/test_buyer_test_score.py"""
import copy
import unittest
from datetime import datetime, timezone

from buyer_test_score import score

NOW = datetime(2027, 1, 10, tzinfo=timezone.utc)


def order(n, **kw):
    row = dict(order_id=str(n), offer_id="v1", buyer_id="buyer-%s" % n, status="paid", amount_minor=500,
               currency="USD", paid_at="2027-01-04T17:00:00Z", independent=True, test=False, source="receipt")
    row.update(kw)
    return row


def snap(orders, **kw):
    d = dict(live=True, offer_id="v1", price_minor=500, currency="USD", first_offer_at="2027-01-04T12:00:00Z",
             offer_evidence="page", checkout_verified=True, as_of="2027-01-07T12:00:00Z",
             ledger_evidence="export", ledger_complete=True, orders=orders)
    d.update(kw)
    return d


class Score(unittest.TestCase):
    def check(self, status, buyers, data):
        r = score(copy.deepcopy(data), NOW)
        self.assertEqual((r["status"], r["buyers"]), (status, buyers))
        self.assertFalse(r.get("build_authorized", False))

    def test_verdicts(self):
        self.check("STOP_OFFER", 0, snap([]))
        self.check("RETEST", 2, snap([order(1), order(2)]))
        self.check("REVIEW_FOR_FORGE", 3, snap([order(1), order(2), order(3)]))

    def test_what_does_not_count(self):
        self.check("STOP_OFFER", 0, snap([
            order(1, status="refunded"), order(2, independent=False), order(3, test=True),
            order(4, amount_minor=100), order(5, offer_id="v2"), order(6, paid_at="2027-01-06T12:00:00Z")]))

    def test_same_buyer_counts_once(self):
        self.check("RETEST", 1, snap([order(1, buyer_id="a"), order(2, buyer_id="a")]))

    def test_not_ready(self):
        self.check("UNRUN", None, {"live": False})
        self.check("INCONCLUSIVE", None, snap([order(1)], checkout_verified=False))
        self.check("IN_PROGRESS", 3, snap([order(1), order(2), order(3)], as_of="2027-01-05T12:00:00Z"))

    def test_bad_receipt_is_an_error(self):
        with self.assertRaises(ValueError):
            score(snap([order(1, source="")]), NOW)


if __name__ == "__main__":
    unittest.main()
