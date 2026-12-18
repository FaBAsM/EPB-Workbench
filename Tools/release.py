"""Local release review. Never upload the case, decisions or PDFs to a repository."""
import argparse
from collections import Counter
from datetime import date
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import sys

if __package__:
    from .check import check
    from . import editorial, safeguards
    from .verify import ROOT, verify
else:
    from check import check
    import editorial, safeguards
    from verify import ROOT, verify

CODES = tuple(f"{i:02}" for i in range(1, 7))
TESTS = ("identity", "facts", "ownership", "causation", "grammar", "individualization",
         "terminology", "locks", "field_fit", "no_regression", "cross_field", "visible")
SOURCES = ("wing", "organization", "strategy", "afpc", "governing_policy")
MEASURE = re.compile(r"(?<!\w)[$]?\d+(?:[,.]\d+)*(?:[%]|[KMB]\b|st\b|nd\b|rd\b|th\b)?", re.I)
DESIGNATOR = re.compile(r"\b[A-Z]{1,6}[- ]?\d+[A-Z0-9-]*\b")
CONCEPTS = {
    "labor basis": r"\b(?:labor|labour|man|person|staff|volunteer|work)[ -]?(?:hours?|hrs?)\b",
    "financial basis": r"\b(sav\w*|avoid\w*|recover\w*|spent|spend\w*|cost\w*|valu\w*|worth)\b",
    "credit": r"\b(team|crew|squadron|wing|lead|led|he|she|supervis\w*|direct\w*|assist\w*|approv\w*)\b",
    "recognition": r"\b(nominat\w*|won|win\w*|earn\w*|award\w*|recogn\w*|select\w*)\b",
    "scope": r"\b(first|only|sole|all|pilot|trial|prototyp\w*|adopt\w*|deploy\w*|permanent\w*)\b",
    "causation": r"\b(support\w*|help\w*|enabl\w*|prevent\w*|contribut\w*|restor\w*|ensur\w*)\b",
}


def signal(source, candidate):
    """Review cues only. An unchanged pattern can still express a different fact."""
    if source is None:
        return ["unreadable source"]
    if source == candidate:
        return []
    cues = []
    for name, pattern in (("quantity", MEASURE), ("designation", DESIGNATOR)):
        if Counter(pattern.findall(source)) != Counter(pattern.findall(candidate)):
            cues.append(name)
    def pairs(s):
        return Counter((m.group(), tuple(re.findall(r"[\w-]+", s[m.end():].lower())[:2]))
                       for m in MEASURE.finditer(s))
    if pairs(source) != pairs(candidate):
        cues.append("quantity and object")
    cues.extend(safeguards.extra_cues(source, candidate))
    for label, expr in CONCEPTS.items():
        if Counter(re.findall(expr, source.lower())) != Counter(re.findall(expr, candidate.lower())):
            cues.append(label)
    return cues


def pdf_data(raw):
    """Read actual widgets and appearance operators on the designated one-page form."""
    from pypdf import PdfReader
    from pypdf.generic import ContentStream
    reader = PdfReader(BytesIO(raw), strict=True)
    if reader.is_encrypted or len(reader.pages) != 1:
        raise ValueError("Unexpected PDF structure")
    page = reader.pages[0]
    fields = reader.get_fields() or {}
    values, geometry, problems = [], [], []
    for i in range(1, 7):
        name = f"Text{i}"
        widgets = [a.get_object() for a in page.get("/Annots", [])
                   if a.get_object().get("/T") == name]
        if len(widgets) != 1 or name not in fields:
            raise ValueError("Missing or ambiguous field " + name)
        obj = widgets[0]
        value = str(obj.get("/V", ""))
        rect = tuple(float(n) for n in obj["/Rect"])
        if (obj.get("/Subtype") != "/Widget" or fields[name].get("/FT") != "/Tx"
                or int(obj.get("/Ff", 0)) & 1 or int(obj.get("/F", 0)) & 35
                or int(fields[name].get("/Ff", 0)) & 1
                or rect[0] >= rect[2] or rect[1] >= rect[3]
                or str(fields[name].get("/V", "")) != value):
            raise ValueError("Unusable field " + name)
        geometry.append(rect)
        values.append(value)
        appearance = obj["/AP"]["/N"] if "/AP" in obj and "/N" in obj["/AP"] else None
        runs = []
        if appearance is not None:
            for args, op in ContentStream(appearance, reader).operations:
                if op in (b"Tj", b"'", b'"'):
                    runs.append(str(args[-1]))
                elif op == b"TJ":
                    runs.extend(x for x in args[0] if isinstance(x, str))
        if "".join("".join(runs).split()) != "".join(value.split()):
            problems.append(name + " appearance")
    return values, geometry, problems


def inspect_pdf(raw, template, expected):
    if not raw or not template:
        return ["missing saved PDF or designated blank"]
    try:
        saved, rects, issues = pdf_data(raw)
        blank, layout, _ = pdf_data(template)
        # Compare coordinates before rounding. PDF writers can serialize 393.555 as 393.55499.
        mismatch = len(rects) != len(layout) or any(
            len(a) != len(b) or any(abs(x-y) > 0.001 for x, y in zip(a, b))
            for a, b in zip(rects, layout))
        if any(blank) or mismatch:
            issues.append("template layout or blank values")
        for i, (actual, needed) in enumerate(zip(saved, expected)):
            if actual != needed:
                issues.append(CODES[i] + " saved value")
        return issues
    except Exception as exc:
        return ["PDF unavailable or unreadable " + type(exc).__name__]


def filled(x):
    return isinstance(x, str) and bool(x.strip())


def fingerprint(value):
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def prepare(data, raw=b"", template=b""):
    release = verify()
    if not isinstance(data, dict) or set(data) - {"comparison", "cuts", "redistribution", "research_terms"} != {"case", "period", "scope", "original", "revised"}:
        raise ValueError("Expected case, period, scope, original, revised")
    if not filled(data["case"]) or not filled(data["period"]):
        raise ValueError("Missing private case key or period")
    scope = data["scope"]
    if not isinstance(scope, list) or not scope or any(k not in CODES for k in scope) or len(set(scope)) != len(scope):
        raise ValueError("Specify each requested field once")
    if not isinstance(data.get("cuts", {}), dict) or set(data.get("cuts", {})) - set(scope):
        raise ValueError("Cuts must name in-scope fields")
    terms = data.get("research_terms", {})
    if not isinstance(terms, dict) or set(terms) - set(scope):
        raise ValueError("Research terms must refer to in-scope fields")
    src, dest = data["original"], data["revised"]
    counts = check({"original": src, "revised": dest})["fields"]
    expected = [b if b is not None else a for a, b in zip(src, dest)]
    if any(v is not None and k not in scope for k, v in zip(CODES, dest)):
        raise ValueError("Out-of-scope revision")
    pdf = inspect_pdf(raw, template, expected)
    form = sha256(raw).hexdigest() + ":" + sha256(template).hexdigest()
    audit = {"release": release, "record": fingerprint(data), "form": form,
             "form_checks": {"template_identity": False, "unrelated_content": False,
                             "layout_and_editability": False},
             "references": {}, "fields": {}}
    for name in SOURCES:
        audit["references"][name] = {"edition": "", "checked": "", "valid_through": "",
                                     "basis": "", "status": {k: "unknown" for k in scope}}
    hard = {}
    for i, k in enumerate(CODES):
        if k not in scope:
            continue
        a, b = src[i], dest[i]
        hard[k] = []
        if not filled(b) or not counts[i].get("count_and_characters"):
            hard[k].append("missing text or invalid whole-section count")
        if a is None:
            hard[k].append("unreadable original")
        if i != 5 and a == "":
            hard[k].append("blank source needs manual supplement review")
        if filled(b):
            for j in range(6):
                if j != i and b.strip() in [v.strip() for v in (src[j], dest[j]) if filled(v)]:
                    hard[k].append("duplicate or transferred field " + CODES[j])
        cues = signal(a, b or "")
        audit["fields"][k] = {"editorial": editorial.template(data, i),
                              "research": safeguards.research_template(data, i),
                              "checks": dict.fromkeys(TESTS, False),
                              "resolve": dict.fromkeys(cues, ""),
                              "review": safeguards.review_template(data, i),
                              "evidence": safeguards.ledger(data, i) or [
                                  {"source": "", "candidate": "", "credit": "", "method": "", "effect": ""}]}
    return audit, hard, pdf


def reference_ok(ref, name, k, today):
    if name == "strategy":
        return True  # context alone never gates readiness
    if not isinstance(ref, dict) or not isinstance(ref.get("status"), dict):
        return False
    state = ref["status"].get(k)
    if not filled(ref.get("basis")):
        return False
    if state == "inapplicable":
        return name in ("wing", "organization")
    if state != "checked" or not filled(ref.get("edition")):
        return False
    try:
        checked = date.fromisoformat(ref["checked"])
        expiry = date.fromisoformat(ref["valid_through"]) if ref.get("valid_through") else date.max
        return checked == today and expiry >= today
    except (ValueError, TypeError, KeyError):
        return False


def evidence_ok(rows, data, i):
    if not isinstance(rows, list) or not rows:
        return False
    for row in rows:
        if not isinstance(row, dict) or not all(filled(row.get(t)) for t in
                                               ("source", "candidate", "credit", "method", "effect")):
            return False
        j = row.get("from", CODES[i])
        if j not in CODES:
            return False
        if j != CODES[i] and i != 5 and safeguards.transfers(data).get(row.get("id")) != CODES[i]:
            return False
        original = data["original"][CODES.index(j)]
        if row["source"] not in (original or "") or row["candidate"] not in (data["revised"][i] or ""):
            return False
    return safeguards.accounted(rows, data, i)


def evaluate(data, decisions, raw=b"", template=b"", today=None):
    expected, hard, pdf = prepare(data, raw, template)
    today = today or date.today()
    if not isinstance(decisions, dict):
        raise ValueError("Expected a private review object")
    bound = all(decisions.get(k) == expected[k] for k in ("release", "record", "form"))
    form_checks = decisions.get("form_checks", {})
    if not isinstance(form_checks, dict) or not all(form_checks.get(k) is True for k in expected["form_checks"]):
        pdf.append("form verification incomplete")
    result = {"pdf_issues": pdf, "fields": {}}
    refs = decisions.get("references", {})
    for k, model in expected["fields"].items():
        issues = hard[k]
        if not bound:
            issues.append("review missing or stale")
        if pdf:
            issues.append("form not verified")
        field = decisions.get("fields", {}).get(k, {})
        if not isinstance(field, dict):
            field = {}
        idx = int(k) - 1
        issues.extend(safeguards.review_issues(data, idx, field, editorial.baseline(data, idx)))
        issues.extend(safeguards.research_issues(model["research"], field.get("research", {}), data["revised"][idx]))
        edit = field.get("editorial")
        if isinstance(edit, dict) and edit.get("decision") in editorial.GAINS:
            if not safeguards.substantive(edit.get("meaning_change")):
                issues.append("missing specific gain")
        issues.extend(editorial.issues(data, int(k)-1, field.get("editorial")))
        for key in TESTS:
            if field.get("checks", {}).get(key) is not True:
                issues.append(key)
        for cue in model["resolve"]:
            if not safeguards.substantive(field.get("resolve", {}).get(cue)):
                issues.append("unresolved " + cue)
        if not evidence_ok(field.get("evidence"), data, int(k) - 1):
            issues.append("incomplete evidence")
        for name in SOURCES:
            if not reference_ok(refs.get(name), name, k, today):
                issues.append("unverified " + name)
        result["fields"][k] = {"status": "DRAFT" if issues else "READY", "issues": issues}
    moved = safeguards.transfers(data)
    paired = {key[:2] for key in moved} | set(moved.values())
    for k in paired:
        idx = int(k)-1
        planned = " ".join(safeguards.assigned(data, idx).values())
        # A reassignment cannot create or drop a quantity. Check objects manually too.
        def measures(t):
            return Counter(x.casefold() for x in MEASURE.findall(t))
        if measures(planned) != measures(data["revised"][idx]):
            result['fields'][k]['issues'].append('transferred measures differ')
    if any(result['fields'][k]['issues'] for k in paired):
        for k in paired:
            result['fields'][k]['status'] = 'DRAFT'
            result['fields'][k]['issues'].append('redistribution pending paired review')
    ready = all(v["status"] == "READY" for v in result["fields"].values())
    result["overall"] = ("READY" if ready else "DRAFT") if len(hard) == 6 else "PARTIAL"
    return result


def outside(path):
    resolved = Path(path).resolve()
    if ROOT == resolved or ROOT in resolved.parents:
        raise ValueError("Keep all case data outside this checkout")
    return resolved


def unique_keys(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return dict(pairs)


def load_json(path):
    return json.loads(outside(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--prepare")
    group.add_argument("--review")
    parser.add_argument("--pdf")
    parser.add_argument("--template")
    args = parser.parse_args()
    try:
        data = load_json(args.record)
        raw = outside(args.pdf).read_bytes() if args.pdf else b""
        blank = outside(args.template).read_bytes() if args.template else b""
        if args.prepare:
            model, hard, pdf = prepare(data, raw, blank)
            with outside(args.prepare).open("x", encoding="utf-8") as out:
                json.dump(model, out, indent=2)
            print(json.dumps({"status": "DRAFT", "field_issues": hard, "pdf_issues": pdf}))
            return 0
        report = evaluate(data, load_json(args.review), raw, blank)
        print(json.dumps(report, indent=2))
        return int(any(v["status"] != "READY" for v in report["fields"].values()))
    except (OSError, ValueError, AttributeError, KeyError, TypeError) as error:
        print("DRAFT. Invalid or unavailable review input.", type(error).__name__, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
