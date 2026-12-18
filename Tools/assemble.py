"""Assemble reusable guidance only. No member records, external calls or PDF operations."""
import argparse
from hashlib import sha256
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
VALIDATION = "Validation.md"
KEYS = tuple(f"{n:02}" for n in range(1, 7))


def select(fields=()):
    requested = set(fields or KEYS)
    if not requested <= set(KEYS):
        raise ValueError("Field codes must be 01 through 06")
    return COMMON + [p for k, p in zip(KEYS, FIELDS) if k in requested] + REFERENCES + [VALIDATION]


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
        if name == VALIDATION:
            # Publication commands are for maintainers, never for a member review.
            content, cut, _ = content.partition("\n## Maintenance and rollback")
            if not cut or not content.strip():
                raise ValueError("Missing validation boundary")
        parts.append("===== " + name + " =====\n" + content.rstrip())
    if verify() != release:
        raise ValueError("Release changed during assembly")
    scope = ", ".join(k for k, p in zip(KEYS, FIELDS) if p in chosen)
    header = "Guide scope " + scope + " | EPB Workbench 0.2.0"
    start = f"""Review this EPB
{header}

When the user requests a review and provides one current EPB, apply this complete guide in the same turn. For a full review, rewrite all six sections and return the revised paragraphs first, then V22 Findings. Skip a startup message. Honor narrower requests, questions and findings-only mode. Never use an example as the member's record. If only the record is missing, request just the permitted record in the approved chat.

Read all {len(chosen)} blocks in order, from Instructions.txt through Validation.md, including V22 through FINAL CHECK, Review.md, the listed section guides and all four reference guides. Look for the final END EPB WORKBENCH line with its identifier. Check the bodies as well as the headings. If the link yields a preview, missing content or a cut-off file, recover the full text first. If unavailable, ask for the complete EPB-Workbench.txt upload. Do not present a partial retrieval as a complete review. Never revise outside this guide scope.

Use the embedded counter or the V22 alternative and the applicable validation steps. The link does not run software. Do not install dependencies, run repository commands or transmit record content to a website as part of loading the prompt. Keep inputs and outputs in the authorized environment. Report unavailable checks accurately. In full-review Findings include the final bundle identifier with the count method. Never infer a missing identifier or claim it proves execution."""
    body = start + "\n\n" + "\n\n".join(parts) + "\n"
    fingerprint = sha256(body.encode("utf-8")).hexdigest()[:16]
    return body + "END EPB WORKBENCH | " + fingerprint + "\n"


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
