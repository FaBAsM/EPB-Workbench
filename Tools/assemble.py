"""Assemble reusable guidance only. No member records, external calls or PDF operations."""
import argparse
from pathlib import Path
import sys

if __package__:
    from .verify import verify
else:
    from verify import verify

ROOT = Path(__file__).resolve().parents[1]
COMMON = ["Instructions.txt","EPB_Workbench_Master_Prompt_v22.txt","Review.md"]
FIELDS = [
    "Rulesets/01-Duty-Description.md",
    "Rulesets/02-Executing-the-Mission.md",
    "Rulesets/03-Leading-People.md",
    "Rulesets/04-Managing-Resources.md",
    "Rulesets/05-Improving-the-Unit.md",
    "Rulesets/06-Higher-Level-Reviewer-Assessment.md"
]
REFERENCES = [
    "References/01-Wing.md",
    "References/02-Organization.md",
    "References/03-Strategy.md",
    "References/04-AFPC.md"
]
KEYS = tuple(f"{n:02}" for n in range(1, 7))


def select(fields=()):
    requested = set(fields or KEYS)
    if not requested <= set(KEYS):
        raise ValueError("Field codes must be 01 through 06")
    return COMMON + [p for k, p in zip(KEYS, FIELDS) if k in requested] + REFERENCES


def assemble(fields=()):
    release = verify()
    chosen = select(fields)
    parts = []
    for name in chosen:
        path = ROOT / name
        if path.resolve() != path or not path.is_file():
            raise ValueError("Missing or redirected guidance file " + name)
        content = path.read_text(encoding="utf-8")
        if not content.strip() or (name == COMMON[1] and "\nFINAL CHECK\n" not in content):
            raise ValueError("Incomplete guidance file " + name)
        parts.append("===== " + name + " =====\n" + content.rstrip())
    if verify() != release:
        raise ValueError("Release changed during assembly")
    scope = ", ".join(k for k, p in zip(KEYS, FIELDS) if p in chosen)
    header = "Guide scope " + scope + " | EPB Workbench 0.1.0"
    return header + "\nRespect the requested mode. Never revise outside this guide scope.\n\n" + "\n\n".join(parts) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--field", choices=KEYS, action="append", help="Repeat to select multiple guides")
    parser.add_argument("--out", type=Path, help="New UTF-8 text file outside the repository")
    args = parser.parse_args()
    try:
        result = assemble(args.field)
        if args.out:
            path = args.out.resolve()
            if ROOT in path.parents or path == ROOT or path.suffix.lower() != ".txt":
                raise ValueError("Choose a new .txt file outside this repository")
            with path.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(result)
        else:
            sys.stdout.buffer.write(result.encode("utf-8"))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
