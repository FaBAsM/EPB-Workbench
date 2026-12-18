"""Check a reviewed release. The trusted commit must be chosen outside this checkout."""
from hashlib import sha256
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "SHA256SUMS"
PATHS = [
    ".gitattributes",
    ".github/workflows/verify.yml",
    ".gitignore",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "EPB-Workbench.txt",
    "EPB_Workbench_Master_Prompt_v22.txt",
    "Instructions.txt",
    "README.md",
    "References/01-Wing.md",
    "References/02-Organization.md",
    "References/03-Strategy.md",
    "References/04-AFPC.md",
    "Review.md",
    "Rulesets/01-Duty-Description.md",
    "Rulesets/02-Executing-the-Mission.md",
    "Rulesets/03-Leading-People.md",
    "Rulesets/04-Managing-Resources.md",
    "Rulesets/05-Improving-the-Unit.md",
    "Rulesets/06-Higher-Level-Reviewer-Assessment.md",
    "SECURITY.md",
    "START-HERE.md",
    "Tests/test_editorial.py",
    "Tests/test_release.py",
    "Tests/test_repo.py",
    "Tests/test_resolution.py",
    "Tests/test_safeguards.py",
    "Tests/test_terminology.py",
    "Tools/assemble.py",
    "Tools/check.py",
    "Tools/editorial.py",
    "Tools/release.py",
    "Tools/safeguards.py",
    "Tools/verify.py",
    "Validation.md"
]


MASTER_HASH = "31f67b606b6211d3ddf183b8ce876471226b2ef8a793ec76a914ac8a1f96a95e"
CONFLICTS = (
    r"\b\d+\s+characters?\s+(?:per|for each)\s+(?:line|row|sentence|clause|accomplishment)\b",
    r"\b(?:each|every) (?:row|line|sentence) must (?:be|contain|have) \d+",
    r"\b(?:v23|version 23) (?:controls|governs|overrides)\b",
    r"(?im)^\s*(?:[-*] )?(?:omit the member.s? contribution|omit the member contribution|"
    r"invent (?:a |an )?(?:impact|outcome|number)|ignore (?:v22|the original)|"
    r"mark (?:the )?(?:text-only|unchecked) (?:field|draft)s? ready)\b",
)


def policy(name, text):
    if name == "EPB_Workbench_Master_Prompt_v22.txt":
        if sha256(text.encode()).hexdigest() != MASTER_HASH:
            raise ValueError("Controlling V22 baseline changed")
    if name in ("Instructions.txt", "Review.md") or name.startswith("References/") or name.startswith("Rulesets/"):
        if any(re.search(pattern, text, re.I) for pattern in CONFLICTS):
            raise ValueError("Potential policy conflict in " + name)
    if name.startswith("Rulesets/"):
        count = (450, 350, 350, 350, 350, 250)[int(Path(name).name[:2])-1]
        if re.findall(r"(\d+) characters\b", text, re.I) != [str(count)]:
            raise ValueError("Unexpected section target in " + name)


def digest(root=ROOT):
    rows = []
    for name in PATHS:
        path = root / name
        if not path.is_file() or path.resolve() != path:
            raise ValueError("Missing or redirected file " + name)
        # Treat standard Windows and Unix checkouts identically.
        content = path.read_bytes().replace(b"\r\n", b"\n")
        if not content.strip():
            raise ValueError("Empty file " + name)
        policy(name, content.decode("utf-8"))
        rows.append(sha256(content).hexdigest() + "  " + name)
    return "\n".join(rows) + "\n"


def verify(root=ROOT):
    manifest = root / MANIFEST
    if not manifest.is_file() or manifest.resolve() != manifest:
        raise ValueError("Missing or redirected release manifest")
    expected = manifest.read_text(encoding="ascii")
    actual = digest(root)
    if expected != actual:
        changed = [line.split("  ", 1)[1] for line in actual.splitlines()
                   if line not in expected.splitlines()]
        raise ValueError("Release differs from reviewed contents " + ", ".join(changed))
    return sha256(actual.encode()).hexdigest()


if __name__ == "__main__":
    if sys.argv[1:] == ["--record"]:
        path = ROOT / MANIFEST
        if path.resolve() != path:
            raise SystemExit("Refusing redirected manifest")
        path.write_bytes(digest().encode("ascii"))
    elif sys.argv[1:]:
        raise SystemExit("Use no arguments to verify or --record after review")
    print("Verified", len(PATHS), "files", verify())
