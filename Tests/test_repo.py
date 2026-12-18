"""Offline checks with synthetic data only."""
from pathlib import Path
import re
from hashlib import sha256
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from Tools import assemble as a, check as c, verify as v


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


class Guidance(unittest.TestCase):
    def test_portable_edition(self):
        self.assertEqual(read("EPB-Workbench.txt"), a.assemble())

    def test_full_order(self):
        names = re.findall(r"^===== (.+) =====$", a.assemble(), re.M)
        self.assertEqual(names, a.COMMON + a.FIELDS + a.REFERENCES + [a.VALIDATION])
        self.assertEqual(len(names[:-1]), 13)
        self.assertEqual(names[-1], "Validation.md")

    def test_direct_route(self):
        url = "https://raw.githubusercontent.com/FaBAsM/EPB-Workbench/main/EPB-Workbench.txt"
        for path in ("README.md", "START-HERE.md"):
            self.assertIn(url + "\nReview this EPB.", read(path))
        bundle = read("EPB-Workbench.txt")
        self.assertTrue(bundle.startswith("Review this EPB\n"))
        self.assertIn("Read all 14 blocks in order", bundle)
        self.assertIn("ask for the complete EPB-Workbench.txt upload", bundle)
        self.assertIn("Honor narrower requests", bundle)

    def test_bundle_identity(self):
        def intact(text):
            body, marker, token = text.rpartition("END EPB WORKBENCH | ")
            return bool(marker) and token == sha256(body.encode()).hexdigest()[:16] + "\n"

        for fields in ([], ["03"], ["01", "06"]):
            guide = a.assemble(fields)
            self.assertTrue(intact(guide))
            self.assertFalse(intact(guide[:-40]))
            self.assertFalse(intact(guide.replace("FINAL CHECK", "", 1)))
            self.assertFalse(intact(guide.replace(read(a.REFERENCES[0]).strip(), "", 1)))

    def test_validation_is_for_review(self):
        guide = a.assemble()
        self.assertIn(read(a.VALIDATION).split("\n## Maintenance and rollback")[0].strip(), guide)
        self.assertNotIn("## Maintenance and rollback", guide)
        self.assertNotIn("Tools/verify.py --record", guide)
        self.assertIn("Read all 9 blocks in order", a.assemble(["03"]))

    def test_single_routes(self):
        for i, key in enumerate(a.KEYS):
            with self.subTest(field=key):
                self.assertEqual(a.select([key]), a.COMMON + [a.FIELDS[i]] + a.REFERENCES + [a.VALIDATION])
                self.assertEqual(a.assemble([key]).count("## Fictional example"), 1)

    def test_mixed_routes(self):
        self.assertEqual(a.select(["06", "02", "02"])[3:5], [a.FIELDS[1], a.FIELDS[5]])
        self.assertEqual(len(a.select(["06", "02", "02"])), 10)

    def test_reject_invalid(self):
        with self.assertRaises(ValueError):
            a.assemble(["../private"])

    def test_master(self):
        full = a.assemble()
        self.assertEqual(full.count("EPB WORKBENCH MASTER PROMPT | VERSION 22"), 1)
        self.assertIn(read(a.COMMON[1]).rstrip(), full)
        self.assertIn("\nFINAL CHECK\n", full)
        self.assertNotIn("V23", full.upper())
        self.assertNotIn("MASTER PROMPT | BUILD AND MAINTAIN", full)

    def test_embedded_counter(self):
        code = read(a.COMMON[1]).split("BEGIN PYTHON")[1].split("END PYTHON")[0]
        self.assertIn(code.strip(), read("Tools/check.py"))

    def test_reference_table(self):
        guide = read(a.REFERENCES[-1])
        rows = re.findall(r"^\| ([^|]+) \| ([^|]+) \|$", guide, re.M)[2:]
        self.assertEqual(len(rows), 148)
        self.assertEqual(len(set(key for key, value in rows)), 148)
        self.assertEqual(len(re.findall("^### C[1-5] ", guide, re.M)), 5)

    def test_guide_targets(self):
        for name, size in zip(a.FIELDS, (450, 350, 350, 350, 350, 250)):
            guide = read(name)
            self.assertIn(f"{size} characters for the complete revised section", guide)
            self.assertEqual(len(re.findall(r"^## [1-6]\.", guide, re.M)), 6)

    def test_examples(self):
        samples = [read(p).split("## Fictional example\n\n")[1].split("\n")[0] for p in a.FIELDS]
        self.assertTrue(c.check({"revised": samples})["mechanical_checks_only"])

    def test_allowed_paths(self):
        permitted = set(v.PATHS + [v.MANIFEST])
        files = {p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file()
                 and not {".git", "__pycache__"}.intersection(p.relative_to(ROOT).parts)}
        self.assertEqual(files, permitted)
        for path in files:
            self.assertNotRegex(read(path), r"libfile_[a-f0-9]{16,}|C:\\Users\\|github_pat_[a-zA-Z0-9]{20,}")

    def test_links(self):
        for path in ROOT.rglob("*.md"):
            for dest in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                if not dest.startswith("https://"):
                    self.assertTrue((path.parent / dest).is_file(), dest)


class Mechanics(unittest.TestCase):
    def test_trim(self):
        m = c.measure([" " + "x" * 449] + [None] * 5)[0]
        self.assertEqual((m["raw"], m["trimmed"], m["exact"]), (450, 449, False))

    def test_whitespace_and_punctuation(self):
        for x in ("  ", "\u200b", "\n", "\u00a0", chr(59)):
            value = "a" + x + "b" * (449 - len(x))
            self.assertFalse(c.measure([value] + [None] * 5)[0]["clean"])

    def test_recount(self):
        for size in (349, 350, 351):
            m = c.measure([None, "x" * size] + [None] * 4)[1]
            self.assertEqual(m["exact"], size == 350)

    def test_equal_length_saved_mismatch(self):
        data = {"revised": ["x" * 450] + [None] * 5, "saved": ["y" * 450] + [None] * 5}
        self.assertFalse(c.check(data)["mechanical_checks_only"])

    def test_missing_saved(self):
        self.assertFalse(c.check({"revised": [None] * 5 + ["x" * 250],
                                  "saved": [None] * 6})["mechanical_checks_only"])

    def test_missing_inputs(self):
        for values in ([], [None] * 6, ["x"] * 7):
            with self.assertRaises(ValueError):
                c.check({"revised": values})

    def test_lost_figure(self):
        self.assertEqual(c.compare_field("Led 3 teams", "Led teams")["omitted"], ["3"])


if __name__ == "__main__":
    unittest.main()
