import json
import os
import sqlite3
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import nx_budget as budget

SPEC = dict(daily_usd=1.0, per_request_usd=0.5, input_usd_per_1k=0.003, output_usd_per_1k=0.015)


class BudgetTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.env = patch.dict(os.environ, NX_BUDGETS=json.dumps(dict(advisor=SPEC)))
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.db.close()

    def test_reserve_and_settle_with_usage(self):
        reservation, amount = budget.reserve(self.db, 'advisor', 4000, 1000, day='2026-12-20')
        self.assertGreater(amount, 0)
        settled = budget.settle(self.db, reservation, 'advisor',
                                dict(prompt_tokens=1000, completion_tokens=500))
        self.assertLess(settled, amount)
        self.assertEqual(budget.spent_today(self.db, 'advisor', '2026-12-20'), settled)
        with self.assertRaises(ValueError):  # double settle denied
            budget.settle(self.db, reservation, 'advisor')

    def test_unknown_usage_settles_at_reservation(self):
        reservation, amount = budget.reserve(self.db, 'advisor', 4000, 1000, day='2026-12-20')
        self.assertEqual(budget.settle(self.db, reservation, 'advisor'), amount)

    def test_no_budget_denied_by_default(self):
        with self.assertRaises(ValueError):
            budget.reserve(self.db, 'unconfigured', 100, 100)

    def test_per_request_and_daily_caps(self):
        with self.assertRaises(ValueError):  # huge prompt exceeds per-request cap
            budget.reserve(self.db, 'advisor', 10_000_000, 1000, day='2026-12-20')
        for _ in range(80):  # fill the daily cap
            try:
                reservation, _ = budget.reserve(self.db, 'advisor', 4000, 1000, day='2026-12-20')
                budget.settle(self.db, reservation, 'advisor')
            except ValueError:
                break
        else:
            self.fail('daily cap never enforced')
        self.assertLessEqual(budget.spent_today(self.db, 'advisor', '2026-12-20'), SPEC['daily_usd'])

    def test_release_only_unsettled(self):
        reservation, _ = budget.reserve(self.db, 'advisor', 4000, 1000, day='2026-12-20')
        budget.release(self.db, reservation)
        self.assertEqual(budget.spent_today(self.db, 'advisor', '2026-12-20'), 0)


if __name__ == '__main__':
    unittest.main()
