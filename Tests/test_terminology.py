"""Synthetic readings only. No external search or member data in CI."""
from unittest import TestCase
from unittest.mock import patch
from test_release import fixture, reviewed, r, DAY


class Context(TestCase):
    def setUp(self):
        self.x = fixture()
        self.cue = "battery terminal"
        self.x["research_terms"] = {"02": [self.cue]}
        self.m = reviewed(self.x)
        self.entry = self.m["fields"]["02"]["research"][self.cue]
        self.entry.update(candidate=self.cue, context="Generator loses power",
                          meaning="Electrical connection", alternatives="Airport building ruled out",
                          basis="Synthetic equipment manual", eligibility="Plain words",
                          decision="confirmed", role_preserved=True)

    def status(self):
        with patch.object(r, "inspect_pdf", return_value=[]):
            return r.evaluate(self.x, self.m, b"saved", b"blank", DAY)["fields"]["02"]["status"]

    def test_supported(self):
        self.assertEqual(self.status(), "READY")

    def test_no_guess(self):
        for state in ("likely", "unresolved", "95%", ""):
            self.entry["decision"] = state
            self.assertEqual(self.status(), "DRAFT")

    def test_equivalent_keeps_role(self):
        self.entry["decision"] = "equivalent"
        self.assertEqual(self.status(), "READY")
        self.entry["role_preserved"] = False
        self.assertEqual(self.status(), "DRAFT")

    def test_missing_notes(self):
        for key in ("meaning", "context", "alternatives", "basis", "eligibility"):
            saved = self.entry[key]
            self.entry[key] = "checked"
            self.assertEqual(self.status(), "DRAFT")
            self.entry[key] = saved

    def test_wrong_final_wording(self):
        self.entry["candidate"] = "building entrance"
        self.assertEqual(self.status(), "DRAFT")

    def test_missing_research(self):
        self.m["fields"]["02"].pop("research")
        self.assertEqual(self.status(), "DRAFT")

    def test_does_not_approve_short_form(self):
        self.m["references"]["afpc"]["status"]["02"] = "unknown"
        self.assertEqual(self.status(), "DRAFT")

    def test_invalid_cues(self):
        for terms in ({"02":["bogus"]}, {"03":[self.cue]}, {"02":[self.cue]*2}, {"07":[]}, {"02":True}):
            self.x["research_terms"] = terms
            with self.assertRaises(ValueError):
                r.prepare(self.x)
