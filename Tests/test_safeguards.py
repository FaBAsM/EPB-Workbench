"""Fictional cases only. Exercise the failure and the allowed recovery."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from Tools import safeguards as s, editorial as e, release as r


def data(a, b):
    return dict(case="example", period="fiction", scope=list(r.CODES),
                original=[a]*6, revised=[b]*6)


def ledger(d, i=1):
    rows = s.ledger(d, i)
    for row in rows:
        row.update(candidate=row["source"], credit="operator", method="repair",
                   effect="availability", disposition="preserved")
    return rows


class Protection(unittest.TestCase):
    def test_cosmetic_multi(self):
        for version in ("She aided the team.", "She aided the crew!", "SHE HELPED THE CREW"):
            d = data("She helped the crew.", version)
            x = e.template(d, 2)
            x.update(decision="clarity", before=d["original"][2], after=version,
                     meaning_change="Different words", reason="New verbs", syntax="Same subject",
                     strongest=version, measures="No numbers", focus=dict.fromkeys(x["focus"], "Team"))
            self.assertTrue(e.issues(d, 2, x))

    def test_missing_effort(self):
        d = data("She inspected the pump. She trained others.", "She inspected the pump.")
        self.assertFalse(r.evidence_ok(ledger(d)[:1], d, 1))

    def test_identifiers_cannot_repeat(self):
        d = data("One. Two.", "One. Two.")
        rows = ledger(d)
        self.assertTrue(r.evidence_ok(rows, d, 1))
        rows[1]["id"] = rows[0]["id"]
        self.assertFalse(r.evidence_ok(rows, d, 1))

    def test_join_requires_mapping(self):
        d = data("One. Two.", "Both.")
        rows = ledger(d)
        for item in rows:
            item.update(candidate="Both.")
        self.assertFalse(r.evidence_ok(rows, d, 1))
        for item in rows:
            item.update(disposition="combined", basis="Both inspections are explicitly named")
        self.assertTrue(r.evidence_ok(rows, d, 1))

    def test_withheld_cannot_clear(self):
        d = data("One.", "One.")
        row = ledger(d)[0]
        row.update(disposition="withheld", basis="Disputed claim")
        self.assertFalse(r.evidence_ok([row], d, 1))

    def test_private_split(self):
        d = data("Fixed 1.5 tons and directed staff.", "Same")
        d["cuts"] = {"02": [d["original"][1].index("and")]}
        self.assertEqual(list(s.units(d, 1).values()), ["Fixed 1.5 tons", "and directed staff."])

    def test_bad_split(self):
        for value in ([False], [1, 1], [-1], [40]):
            d = data("abc", "abc")
            d["cuts"] = {"02": value}
            with self.assertRaises(ValueError):
                s.units(d, 1)

    def test_qualification(self):
        self.assertIn("qualification", r.signal("Cut-trained", "Cross-trained"))

    def test_actor(self):
        self.assertIn("authority", r.signal("Assisted the crew", "Led the crew"))

    def test_credit(self):
        self.assertIn("credit", r.signal("The crew fixed it.", "She fixed it."))

    def test_swapped_units(self):
        self.assertIn("quantity and object", r.signal("8 kits for 4 teams", "4 kits for 8 teams"))

    def test_financial_basis(self):
        for a, b in [("preserved", "saved"), ("revenue", "profit"), ("avoided", "saved")]:
            self.assertIn("finance distinction", r.signal(a+" $1M", b+" $1M"))

    def test_labor_basis(self):
        self.assertIn("time type", r.signal("20 labor hours", "20 elapsed hours"))

    def test_award(self):
        self.assertIn("recognition", r.signal("Nominated", "Won"))

    def test_technical(self):
        self.assertIn("technical work", r.signal("Overhauled", "Repaired"))

    def test_endorsement(self):
        self.assertIn("endorsement", r.signal("She excelled.", "She worked."))

    def test_change_stage(self):
        self.assertIn("stage", r.signal("Proposed", "Implemented"))

    def test_expansion(self):
        self.assertIn("expansion purpose", r.signal("Repaired", "Successfully repaired"))

    def test_specific_reviews(self):
        for i, key in enumerate(["independent_scope", "mission_boundary", "people_action",
                                 "time_and_money", "documented_change", "judgment_preserved"]):
            d = data("Same.", "Same.")
            v = s.review_template(d, i)
            v.update(mode="retain", original_verdict="same", rationale="Original names actor and outcome")
            v["checks"] = dict.fromkeys(v["checks"], True)
            self.assertFalse(s.review_issues(d, i, {"review":v}, "Same."))
            for item in (key, "original_meaning", "whole_record", "reverse_read", "pacing"):
                v["checks"][item] = False
                self.assertIn("unverified "+item, s.review_issues(d, i, {"review":v}, "Same."))
                v["checks"][item] = True

    def test_independent_comparisons(self):
        d = data("Old.", "Better.")
        v = s.review_template(d, 0)
        v.update(mode="retain", original_verdict="weaker", rationale="Prior version lost authority")
        v["checks"] = dict.fromkeys(v["checks"], True)
        self.assertIn("unresolved original comparison", s.review_issues(d, 0, {"review":v}, "Better."))

    def test_partial_stays_local(self):
        d = data("Old.", "New.")
        d["scope"] = ["02"]
        self.assertNotIn("whole_record", s.review_template(d, 1)["checks"])

    def test_placeholder(self):
        for note in ("OK", "checked", "Reviewed.", "true", ""):
            self.assertFalse(s.substantive(note))
