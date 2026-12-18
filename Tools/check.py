"""Local v22 text checks. No submission, network access or PDF writes."""
import argparse
import json
from pathlib import Path

# Keep these two functions identical to the v22 reference implementation.
def measure(values):
    import re
    import unicodedata as ud
    limits = (450, 350, 350, 350, 350, 250)
    if len(values) != len(limits):
        raise ValueError("Supply six slots in field order")
    rows = []
    for s, target in zip(values, limits):
        if s is None:
            rows.append(None)
            continue
        raw, trimmed = len(s), len(s.strip())
        words = re.findall(r"\S+|\s+", s)
        w = sum(len(x) for x in words if not x.isspace())
        gaps = sum(len(x) for x in words if x.isspace())
        if w + gaps != raw or "".join(words) != s:
            raise ValueError("Recount the actual string")
        bad = [i for i, c in enumerate(s)
               if ord(c) in (59, 894, 65044, 65108, 65307)
               or ud.category(c) in ("Cc", "Cf")
               or (c.isspace() and c != " ")]
        rows.append(dict(raw=raw, trimmed=trimmed, nonspace=w, space=gaps,
                         delta=(raw-target, trimmed-target), flagged=bad,
                         exact=(raw == trimmed == target),
                         clean=(not bad and "  " not in s)))
    return rows

def compare_field(source, revised):
    import re
    from collections import Counter
    if source is None or revised is None:
        return None
    def figures(s):
        return Counter(re.findall(
            r"[$]?\b\d+(?:[,.]\d+)*(?:[KMB]|st|nd|rd|th)?%?", s, re.I))
    a, b = figures(source), figures(revised)
    return dict(unchanged=(source == revised), added=list((b-a).elements()),
                omitted=list((a-b).elements()))


NAMES = ("Duty Description", "Executing the Mission", "Leading People",
         "Managing Resources", "Improving the Unit", "HLRA")


def check(data):
    if not isinstance(data, dict) or "revised" not in data:
        raise ValueError("Expected an object with a revised list")
    if set(data) - {"original", "revised", "saved"}:
        raise ValueError("Unknown key. Use original, revised, saved")
    for values in data.values():
        if not isinstance(values, list) or len(values) != 6 or any(
                v is not None and not isinstance(v, str) for v in values):
            raise ValueError("Each supplied list needs six strings or nulls")
    if not any(v is not None for v in data["revised"]):
        raise ValueError("Supply at least one revised field")
    counts = {k: measure(v) for k, v in data.items()}
    fields = []
    passed = True
    for i, name in enumerate(NAMES):
        row = {k: v[i] for k, v in counts.items()}
        row["field"] = name
        revised = data["revised"][i]
        if revised is not None:
            m = row["revised"]
            row["target"] = m["raw"] - m["delta"][0]
            row["count_and_characters"] = m["exact"] and m["clean"]
            passed &= row["count_and_characters"]
            if "original" in data:
                row["figure_review"] = compare_field(data["original"][i], revised)
            if "saved" in data:
                saved = data["saved"][i]
                row["saved_match"] = None if saved is None else saved == revised
                passed &= row["saved_match"] is True
        fields.append(row)
    totals = {k: {"measured": sum(m is not None for m in rows),
                  "raw_subtotal": sum(m["raw"] for m in rows if m),
                  "trimmed_subtotal": sum(m["trimmed"] for m in rows if m)}
              for k, rows in counts.items()}
    return {"fields": fields, "totals": totals, "mechanical_checks_only": passed,
            "readiness": "NOT ASSESSED", "next": "Apply V22 and the release review"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path, help="UTF-8 JSON outside the repository")
    args = parser.parse_args()
    try:
        if Path(__file__).resolve().parents[1] in args.record.resolve().parents:
            raise ValueError("Store private inputs outside the checkout")
        result = check(json.loads(args.record.read_text(encoding="utf-8-sig")))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    return 0 if result["mechanical_checks_only"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
