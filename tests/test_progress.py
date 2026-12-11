import unittest
from copy import deepcopy
from fractions import Fraction

from tools.progress import aggregate, calculate, counts
from tests.common import example

class ProgressTests(unittest.TestCase):
    def test_normative_vectors(self):
        cases = [(10,0,0,0), (10,5,0,50), (10,10,0,100), (10,6,2,75),
                 (10,8,2,100), (10,0,10,None), (3,1,0,33), (3,2,0,67),
                 (5000,4999,0,99), (0,0,0,None), (8,1,0,13)]
        for t, c, n, expected in cases:
            with self.subTest(total=t, completed=c, na=n):
                p = counts(t,c,n)
                self.assertEqual(p.display_percent, expected)
                self.assertEqual(p.total, p.completed + p.not_applicable + p.pending)
                self.assertEqual(p.applicable, t-n)
                self.assertEqual(p.fraction, Fraction(c,t-n) if t-n else None)

    def test_invalid_counts(self):
        for values in ((-1,0,0), (1,2,0), (1,1,1), (1,-1,0), (1,0,-1),
                       (True,0,0), (1,0.5,0), ("1",0,0)):
            with self.assertRaises(ValueError):
                counts(*values)

    def test_sections_missing_states_and_priority(self):
        d = example("sectioned")
        self.assertEqual(calculate(d, "optional").display_percent, None)
        self.assertEqual(calculate(d, "entrance").pending, 2)
        self.assertEqual(calculate(d, None).total, 1)
        self.assertEqual(calculate(d).pending, len(d["items"]))
        with self.assertRaises(ValueError):
            calculate(d, "unknown")
        d = example("in-progress")
        p = calculate(d)
        d["items"][0]["priority"] = "low"
        d["items"].reverse()
        self.assertEqual(calculate(d), p)
        self.assertEqual(p.completed, 1)
        self.assertEqual(p.pending, 2)

    def test_aggregate_counts_not_average(self):
        a = example("completed")
        b = deepcopy(a)
        b["items"] = [{"id":str(i), "title":"Task"} for i in range(7)]
        b["run"]["states"] = {}
        self.assertEqual(aggregate([a,b,example()]).display_percent, 30)
        self.assertEqual(aggregate([]).display_percent, None)
        self.assertEqual(aggregate([example()]).total, 0)

    def test_no_false_completion(self):
        for total in range(1, 60):
            for completed in range(total + 1):
                for na in range(total - completed + 1):
                    p = counts(total, completed, na)
                    if p.pending:
                        self.assertLess(p.display_percent, 100)
                    if p.display_percent == 100:
                        self.assertEqual(p.pending, 0)
                        self.assertGreater(p.applicable, 0)

    def test_mixed_and_all_na_examples(self):
        from tools.parser import parse
        from tests.common import ROOT
        d = example("not-applicable")
        p = calculate(d)
        self.assertEqual((p.total,p.completed,p.not_applicable,p.pending,p.display_percent),
                         (3,1,1,1,50))
        all_na = parse((ROOT/"tests/valid/all-not-applicable.checklist").read_bytes())
        self.assertIsNone(calculate(all_na).fraction)
        self.assertIsNone(aggregate([all_na]).display_percent)

    def test_section_run_counts_are_independent(self):
        d = example("sectioned")
        d["kind"] = "run"
        d["run"] = {"id":"a07a3228-9857-42de-a3f3-35ea6e573777",
                    "startedAt":"2026-12-02T08:00:00Z",
                    "updatedAt":"2026-12-02T09:00:00Z",
                    "states":{"keys":{"status":"completed","completedAt":"2026-12-02T08:30:00Z"},
                              "locks":{"status":"completed","completedAt":"2026-12-02T08:30:00Z"}}}
        self.assertEqual(calculate(d,"entrance").display_percent,100)
        self.assertEqual(calculate(d,"rooms").display_percent,0)
        self.assertIsNone(calculate(d,"optional").display_percent)
        self.assertEqual(calculate(d,None).display_percent,0)
        self.assertEqual(calculate(d).display_percent,50)
