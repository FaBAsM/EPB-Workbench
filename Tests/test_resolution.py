"""Only the fictional guide examples are used here."""
import unittest
from unittest.mock import patch
from test_release import DAY, fixture, reviewed, r


def plan():
    x = fixture()
    a, b = x["original"][1:3]
    first, second = a.split(". ", 1)
    third, fourth = b.split(". ", 1)
    x["original"][1:3] = [first+". "+fourth, third+". "+second]
    x["redistribution"] = dict(authorized=True, authority="Synthetic swap permitted",
        case=x["case"], period=x["period"], moves=[
            dict(id="02.2", source=fourth, to="03", reason="Conflict resolution"),
            dict(id="03.2", source=second, to="02", reason="Repair outcome")])
    return x


class Resolution(unittest.TestCase):
    def setUp(self):
        self.x = plan()
        self.moves = self.x["redistribution"]["moves"]
        self.m = reviewed(self.x)
        for k in ("02","03"):
            f = self.m["fields"][k]
            f["review"].update(mode="rewrite", original_verdict="improved")
            f["editorial"].update(decision="clarity", meaning_change="Matched conduct to field",
                                   before=self.x["original"][int(k)-1], after=self.x["revised"][int(k)-1])
            for row in f["evidence"]:
                row["basis"] = "Whole action and consequence carried together"
            for cue in f["resolve"]:
                f["resolve"][cue] = "Figures checked with the original effort"

    def invalid(self):
        with self.assertRaises(ValueError):
            r.prepare(self.x)

    def evaluate(self):
        with patch.object(r, "inspect_pdf", return_value=[]):
            return r.evaluate(self.x, self.m, b"saved", b"blank", DAY)

    def held(self):
        out = self.evaluate()["fields"]
        self.assertEqual([k for k in out if out[k]["status"]=="DRAFT"], ["02","03"])

    def test_allowed(self):
        self.assertEqual(self.evaluate()["overall"], "READY")

    def test_narrow(self):
        self.x["scope"] = ["02","03"]
        self.invalid()

    def test_unauthorized(self):
        self.x["redistribution"]["authorized"] = False
        self.invalid()

    def test_case(self):
        self.x["case"] = "other"
        self.invalid()

    def test_period(self):
        self.x["period"] = "other"
        self.invalid()

    def test_partial_clause(self):
        self.moves[0]["source"] = "Shortened"
        self.invalid()

    def test_invalid_target(self):
        for t in ("01","02","06"):
            self.moves[0]["to"] = t
            self.invalid()

    def test_repeat(self):
        self.moves.append(self.moves[0])
        self.invalid()

    def test_empty_source(self):
        self.moves.append(dict(id="02.1", source=self.x["original"][1].split(". ")[0]+".",
                               to="04", reason="Synthetic transfer"))
        self.invalid()

    def test_missing_row(self):
        self.m["fields"]["03"]["evidence"].pop(0)
        self.held()

    def test_ownership(self):
        self.m["fields"]["03"]["review"]["checks"]["quantity_owner"] = False
        self.held()

    def test_weaker_partner(self):
        self.m["fields"]["02"]["checks"]["no_regression"] = False
        self.held()

    def test_missing_basis(self):
        self.m["fields"]["02"]["evidence"][-1]["basis"] = ""
        self.held()

    def test_reused_excerpt(self):
        self.m["fields"]["03"]["evidence"][0]["candidate"] = "she"
        self.held()

    def test_changed_figure(self):
        self.x["revised"][1] = self.x["revised"][1].replace("2 aircraft", "3 aircraft")
        self.assertIn("transferred measures differ", self.evaluate()["fields"]["02"]["issues"])

    def test_unmapped_origin(self):
        self.m["fields"]["03"]["evidence"][0]["from"] = "04"
        self.held()

    def test_unverified_term(self):
        self.m["references"]["afpc"]["status"]["05"] = "unknown"
        self.assertIn("unverified afpc", self.evaluate()["fields"]["05"]["issues"])

    def test_disputed_inventory(self):
        self.m["references"]["organization"]["status"]["01"] = "unknown"
        self.assertEqual(self.evaluate()["fields"]["01"]["status"], "DRAFT")

    def test_judgment_needs_evidence(self):
        self.m["fields"]["06"]["evidence"].append({
            "from":"02", "source":"Invented selection", "credit":"Person", "method":"Work",
            "candidate":"She", "effect":"Result"})
        self.assertIn("incomplete evidence", self.evaluate()["fields"]["06"]["issues"])
