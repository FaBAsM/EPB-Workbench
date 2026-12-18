"""Synthetic wording comparisons. Keep actual records outside this checkout."""
import sys
from pathlib import Path
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from Tools import editorial as e, release as r


def record(a, b):
    return dict(case="fiction", period="cycle", scope=list(r.CODES),
                original=[a] * 6, revised=[b] * 6)


def decision(data, i):
    row = e.template(data, i)
    row.update(before=e.baseline(data, i), after=data["revised"][i], reason="Restored agency",
               syntax="Named actor", measures="No reported measures", strongest="repaired")
    row["focus"] = dict.fromkeys(row["focus"], "Checked the stated limits")
    return row


class Editorial(unittest.TestCase):
    def setUp(self):
        self.d = record("The unit fixed the pump.", "The unit repaired the pump.")

    def test_scope_and_specific_grammar(self):
        for i in range(6):
            row = decision(self.d, i)
            row["syntax"] = ""
            self.assertIn("missing syntax", e.issues(self.d, i, row))
            for item in row["focus"]:
                row["focus"][item] = ""
                self.assertIn("missing assessment of " + item, e.issues(self.d, i, row))

    def test_cosmetic_edit(self):
        row = decision(self.d, 1)
        row.update(decision="clarity")
        self.assertIn("single substitution requires meaning change", e.issues(self.d, 1, row))

    def test_one_word_can_restore_credit(self):
        data = record("He repaired the pump.", "They repaired the pump.")
        row = decision(data, 2)
        row.update(decision="ownership", meaning_change="The crew performed the repair.")
        self.assertEqual(e.issues(data, 2, row), [])

    def test_retained_text_is_not_gain(self):
        self.d["original"] = self.d["revised"].copy()
        row = decision(self.d, 1)
        self.assertEqual(e.issues(self.d, 1, row), [])
        row["decision"] = "clarity"
        self.assertTrue(e.issues(self.d, 1, row))

    def test_comparison_is_bound_to_case_and_period(self):
        for key in ("period", "case"):
            self.d["comparison"] = dict(case="fiction", period="cycle", fields=[None]*6)
            self.d["comparison"][key] = "other"
            with self.assertRaises(ValueError):
                r.prepare(self.d)

    def test_partial_baseline(self):
        self.d["comparison"] = dict(case="fiction", period="cycle",
                                    fields=["Earlier"] + [None]*5)
        self.assertEqual(e.baseline(self.d, 0), "Earlier")
        self.assertEqual(e.baseline(self.d, 1), self.d["original"][1])

    def test_local_measure_review(self):
        row = decision(self.d, 3)
        row["measures"] = ""
        self.assertIn("missing measures", e.issues(self.d, 3, row))

    def test_anchor_must_exist(self):
        row = decision(self.d, 4)
        row["strongest"] = "imaginary breakthrough"
        self.assertIn("unmatched strongest", e.issues(self.d, 4, row))

    def test_award_first_requires_reason(self):
        data = record("She repaired it.", "She won an award. She repaired it.")
        row = decision(data, 5)
        row["decision"] = "judgment"
        self.assertIn("recognition precedes evidence without explanation", e.issues(data, 5, row))
        row["opening_reason"] = "Expressly locked opening in this fictional case"
        self.assertEqual(e.issues(data, 5, row), [])

    def test_mixed_stays_draft(self):
        row = decision(self.d, 0)
        row["decision"] = "mixed"
        self.assertIn("unresolved tradeoff", e.issues(self.d, 0, row))

    def test_checker_requires_editorial_review(self):
        data = record("Old wording", "She repaired the pump.")
        with patch.object(r, "inspect_pdf", return_value=[]):
            review, _, _ = r.prepare(data)
            self.assertIn("editorial", review["fields"]["02"])
            del review["fields"]["02"]["editorial"]
            result = r.evaluate(data, review)
            self.assertIn("missing editorial review", result["fields"]["02"]["issues"])

    def test_baseline_cannot_become_member_evidence(self):
        self.d["comparison"] = dict(case="fiction", period="cycle", fields=["Other work"]*6)
        self.assertFalse(r.evidence_ok([dict(source="Other work", candidate="repaired",
                                            credit="unit", method="repair", effect="service")], self.d, 1))
