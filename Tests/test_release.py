"""Only synthetic cases. No PDF dependency or personal material in CI."""
from datetime import date
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from Tools import assemble, release as r, verify

DAY = date(2026, 12, 18)


def fixture():
    items = [(verify.ROOT / p).read_text(encoding="utf8").split("## Fictional example\n\n")[1].split("\n")[0]
             for p in assemble.FIELDS]
    return dict(case="fiction", period="test", scope=list(r.CODES), original=items, revised=items.copy())


def reviewed(data):
    model, _, _ = r.prepare(data, b"saved", b"blank")
    for k in model["form_checks"]:
        model["form_checks"][k] = True
    for source in model["references"].values():
        source.update(edition="fixture", checked=DAY.isoformat(), basis="synthetic")
        source["status"] = dict.fromkeys(data["scope"], "checked")
    for k, field in model["fields"].items():
        field["checks"] = dict.fromkeys(r.TESTS, True)
        idx = int(k) - 1
        edit = field["editorial"]
        edit.update(before=(data["original"][idx] or "")[:12], after=(data["revised"][idx] or "")[:12],
                    strongest=(data["revised"][idx] or "")[:12], syntax="Compared verbs",
                    measures="Compared units", reason="Preserved actor",
                    focus=dict.fromkeys(edit["focus"], "Reviewed"))
        audit = field["review"]
        audit.update(mode="retain", original_verdict="same", rationale="All original clauses retained")
        audit["checks"] = dict.fromkeys(audit["checks"], True)
        for row in field["evidence"]:
            row.update(candidate=row["source"], credit="fiction", method="example", effect="example",
                       disposition="preserved")
            if not row["candidate"]:
                row["candidate"] = (data["revised"][idx] or "")[:12]
    return model


class Integrity(unittest.TestCase):
    def test_every_scope(self):
        for mask in range(1, 64):
            keys = [k for i, k in enumerate(r.CODES) if mask & (1 << i)]
            result = assemble.assemble(keys)
            self.assertIn("Guide scope " + ", ".join(keys) + " |", result)
            for k, p in zip(r.CODES, assemble.FIELDS):
                self.assertEqual("===== " + p + " =====" in result, k in keys)

    def test_mutations_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            for p in verify.PATHS + [verify.MANIFEST]:
                (root / p).parent.mkdir(parents=True, exist_ok=True)
                (root / p).write_bytes((verify.ROOT / p).read_bytes())
            self.assertEqual(verify.verify(root), verify.verify())
            for name in verify.PATHS:
                path = root / name
                before = path.read_bytes()
                path.write_bytes(before + b"\nContradict prior guidance.")
                with self.assertRaises(ValueError):
                    verify.verify(root)
                path.write_bytes(before)
            path = root / assemble.COMMON[1]
            text = path.read_text(encoding="utf-8")
            path.write_text(text[:text.index("6. CHECK THE EDITABLE COPY")] +
                            text[text.index("7. CORRECT THE ASSEMBLED RESPONSE"):], encoding="utf-8")
            with self.assertRaises(ValueError):
                verify.verify(root)

    def test_contradictions_after_manifest_refresh(self):
        for text in ("Use 90 characters per line.", "Omit the member contribution.",
                     "Mark text-only fields READY.", "V23 governs.", "Each sentence must contain 80 characters."):
            with self.assertRaises(ValueError):
                verify.policy("Instructions.txt", text)

    def test_wrong_field_total(self):
        with self.assertRaises(ValueError):
            verify.policy(assemble.FIELDS[0], "350 characters")

    def test_master_pin(self):
        with self.assertRaises(ValueError):
            verify.policy(assemble.COMMON[1], "Changed master with FINAL CHECK")

    def test_case_path(self):
        with self.assertRaises(ValueError):
            r.outside(verify.ROOT / "cases" / "local.json")

    def test_invalid_json(self):
        with self.assertRaises(ValueError):
            r.unique_keys([("case", "a"), ("case", "b")])

    def test_integrity_before_assembly(self):
        with patch.object(assemble, "verify", side_effect=ValueError):
            with self.assertRaises(ValueError):
                assemble.assemble()

    def test_change_during_assembly(self):
        with patch.object(assemble, "verify", side_effect=["one", "two"]):
            with self.assertRaises(ValueError):
                assemble.assemble()


class Meaning(unittest.TestCase):
    def test_prior_failures(self):
        for a, b, cue in [
            ("240 items", "940 items", "quantity"),
            ("2 valves on 8 pumps", "8 valves on 2 pumps", "quantity and object"),
            ("Saved $3M", "Spent $3M", "financial basis"),
            ("Team won", "Lead won", "credit"),
            ("Team nominated", "Team won", "recognition"),
            ("HH-60W", "HH-60G", "designation"),
            ("Helped restore", "Restored", "causation"),
            ("Trial", "Permanent", "scope"),
        ]:
            with self.subTest(cue=cue):
                self.assertIn(cue, r.signal(a, b))

    def test_outside_scope(self):
        x = fixture()
        x["scope"] = ["03"]
        with self.assertRaises(ValueError):
            r.prepare(x)

    def test_saved_unedited_changed(self):
        orig = fixture()["original"]
        other = orig.copy()
        other[2] = other[3]
        with patch.object(r, "pdf_data", side_effect=[(other, [], []), ([""] * 6, [], [])]):
            self.assertIn("03 saved value", r.inspect_pdf(b"a", b"b", orig))

    def test_pdf_number_serialization(self):
        orig = fixture()["original"]
        with patch.object(r, "pdf_data", side_effect=[(orig, [(393.55499,)], []), ([""] * 6, [(393.555,)], [])]):
            self.assertEqual(r.inspect_pdf(b"a", b"b", orig), [])

    def test_labor_basis(self):
        self.assertIn("labor basis", r.signal("21 labor hours", "21 hours"))

    def test_geometry(self):
        orig = fixture()["original"]
        with patch.object(r, "pdf_data", side_effect=[(orig, [(2,)], []), ([""] * 6, [(1,)], [])]):
            self.assertTrue(r.inspect_pdf(b"a", b"b", orig))

    def test_pdf_parser_error(self):
        with patch.object(r, "pdf_data", side_effect=ValueError):
            self.assertTrue(r.inspect_pdf(b"a", b"b", fixture()["original"]))

    def test_no_pdf(self):
        x = fixture()
        self.assertEqual(r.evaluate(x, reviewed(x), today=DAY)["overall"], "DRAFT")


class Release(unittest.TestCase):
    def setUp(self):
        mock = patch.object(r, "inspect_pdf", side_effect=lambda *args: [])
        mock.start()
        self.addCleanup(mock.stop)
        self.x = fixture()
        self.m = reviewed(self.x)

    def report(self):
        return r.evaluate(self.x, self.m, b"saved", b"blank", DAY)

    def test_complete_synthetic(self):
        self.assertEqual(self.report()["overall"], "READY")

    def test_missing_signoff(self):
        for key in r.TESTS:
            self.m["fields"]["01"]["checks"][key] = False
            self.assertEqual(self.report()["fields"]["01"]["status"], "DRAFT")
            self.m["fields"]["01"]["checks"][key] = True

    def test_false_strings(self):
        self.m["form_checks"]["layout_and_editability"] = "false"
        self.assertEqual(self.report()["overall"], "DRAFT")

    def test_missing_reference_is_local(self):
        self.m["references"]["organization"]["status"]["02"] = "unknown"
        fields = self.report()["fields"]
        self.assertEqual([k for k in fields if fields[k]["status"] != "READY"], ["02"])

    def test_expired(self):
        self.m["references"]["wing"]["valid_through"] = "2026-12-17"
        self.assertEqual(self.report()["overall"], "DRAFT")

    def test_afpc_not_bypassed(self):
        self.m["references"]["afpc"]["status"]["01"] = "inapplicable"
        self.assertEqual(self.report()["overall"], "DRAFT")

    def test_optional_context(self):
        del self.m["references"]["strategy"]
        self.assertEqual(self.report()["overall"], "READY")

    def test_ledger_source(self):
        self.m["fields"]["02"]["evidence"][0]["source"] = "not in this record"
        self.assertEqual(self.report()["overall"], "DRAFT")

    def test_swapped(self):
        x = self.x["revised"]
        x[2], x[3] = x[3], x[2]
        self.m = reviewed(self.x)
        self.assertIn("duplicate or transferred field 04", self.report()["fields"]["03"]["issues"])

    def test_number(self):
        self.x["revised"][0] = self.x["original"][0].replace("240", "940")
        self.m = reviewed(self.x)
        self.assertIn("unresolved quantity", self.report()["fields"]["01"]["issues"])

    def test_unavailable_field(self):
        self.x["original"][1] = None
        self.m = reviewed(self.x)
        self.assertIn("unreadable original", self.report()["fields"]["02"]["issues"])

    def test_stale_case_and_period(self):
        for key in ("case", "period"):
            self.x[key] += "2"
            self.assertEqual(self.report()["overall"], "DRAFT")
            self.x[key] = self.x[key][:-1]

    def test_changed_pdf(self):
        self.assertEqual(r.evaluate(self.x, self.m, b"other", b"blank", DAY)["overall"], "DRAFT")

    def test_partial(self):
        self.x["scope"] = ["03"]
        self.x["revised"] = [None, None, self.x["original"][2], None, None, None]
        self.m = reviewed(self.x)
        self.assertEqual(self.report()["overall"], "PARTIAL")
        self.assertEqual(list(self.report()["fields"]), ["03"])

    def test_missing_scope_slot(self):
        self.x["revised"][4] = None
        self.m = reviewed(self.x)
        self.assertEqual(self.report()["fields"]["05"]["status"], "DRAFT")

    def test_blank_hlra(self):
        self.x["original"][5] = ""
        self.m = reviewed(self.x)
        row = self.m["fields"]["06"]["evidence"][0]
        row["from"] = "03"
        row["source"] = self.x["original"][2][:15]
        self.assertNotIn("incomplete evidence", self.report()["fields"]["06"]["issues"])

    def test_evidence_transfer(self):
        self.m["fields"]["03"]["evidence"][0]["from"] = "04"
        self.assertEqual(self.report()["overall"], "DRAFT")
