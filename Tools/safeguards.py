"""Local review controls. No scoring, inference of credit, or case storage."""
from collections import Counter
import re

TERMS = {
    "qualification": r"\b(?:cut[- ]?train\w*|cross[- ]?train\w*|certif\w*|qualifi\w*|licens\w*|authoriz\w*)\b",
    "technical work": r"\b(?:phase|isochronal|non[- ]?destructive|inspection\w*|overhaul\w*|repair\w*|rebuild\w*|fabricat\w*|technical orders?|directive\w*|deploy\w*|mobiliz\w*)\b",
    "endorsement": r"\b(?:excell\w*|trusted|exceptional\w*|outstanding|hand[- ]?selected|chosen|selected|distinguish\w*|superior)\b",
    "finance distinction": r"\b(?:profit\w*|revenue|program value|preserv\w*|protect\w*|valu\w*|avoid\w*|sav\w*|recover\w*|expend\w*|earn\w*)\b",
    "authority": r"\b(?:led|directed|backed|supervised|supported|helped|assisted|commanded|coordinated|approved|participated|managed)\b",
    "stage": r"\b(?:planned|proposed|tested|trialed|designed|built|fielded|adopted|implemented|sustained|standardized)\b",
    "time type": r"\b(?:(?:man|labor|volunteer|person|elapsed|processing|flight|alert)[ -])?(?:hours?|hrs?|days?|months?)\b",
}
LOCAL = ("fit", "protected_terms", "clause_credit", "direct_effect",
         "reverse_read", "pacing", "fit_after_count", "original_meaning")
SPECIAL = {
    "01": ("independent_scope",), "02": ("mission_boundary",),
    "03": ("people_action",), "04": ("time_and_money",),
    "05": ("documented_change",), "06": ("judgment_preserved", "member_distinct"),
}


def extra_cues(a, b):
    for name, regex in TERMS.items():
        if Counter(re.findall(regex, a.lower())) != Counter(re.findall(regex, b.lower())):
            yield name
    if len(b) > len(a):
        yield "expansion purpose"


def units(data, i):
    """Source spans are a coverage floor. Split further for independent efforts."""
    original = data["original"][i] or ""
    k = f"{i+1:02}"
    parts = re.split(r"(?<=[.!?;])\s+", original.strip()) if original.strip() else []
    cuts = data.get("cuts", {}).get(k, [])
    if (not isinstance(cuts, list) or any(type(n) is not int or not 0 < n < len(original)
                                         for n in cuts) or cuts != sorted(set(cuts))):
        raise ValueError("Use unique ordered offsets inside the original field")
    spans, offset = [], 0
    for part in parts:
        start = original.index(part, offset)
        offset = start + len(part)
        points = [start] + [n for n in cuts if start < n < offset] + [offset]
        spans.extend(original[l:r].strip() for l, r in zip(points, points[1:]))
    if any(not s for s in spans):
        raise ValueError("Empty source span")
    return {f"{k}.{n}": s for n, s in enumerate(spans, 1)}


def transfers(data):
    """An explicit full-record instruction can reassign effort IDs, never the source."""
    if 'redistribution' not in data:
        return {}
    plan = data['redistribution']
    if (not isinstance(plan, dict) or not substantive(plan.get('authority'))
            or plan.get('authorized') is not True or plan.get('case') != data['case']
            or plan.get('period') != data['period']
            or sorted(data['scope']) != ['01','02','03','04','05','06']
            or not all(isinstance(t, str) and t.strip() for t in data['original'] + data['revised'])):
        raise ValueError('Redistribution requires explicit authority for this full record')
    moves = plan.get('moves')
    if not isinstance(moves, list) or not moves:
        raise ValueError('Missing redistribution plan')
    mpas = ('02','03','04','05')
    spans = {k: units(data, int(k)-1) for k in mpas}
    mapped = {}
    for move in moves:
        if not isinstance(move, dict):
            raise ValueError('Invalid move')
        key, dest = move.get('id'), move.get('to')
        src = str(key).split('.')[0]
        if (src not in mpas or dest not in mpas or src == dest
                or key not in spans[src] or key in mapped
                or move.get('source') != spans[src][key]
                or not substantive(move.get('reason'))):
            raise ValueError('Invalid, duplicate or stale transfer')
        mapped[key] = dest
    for k, group in spans.items():
        if any(key in mapped for key in group) and not any(key not in mapped for key in group):
            raise ValueError('Cannot empty or replace an entire field')
    return mapped


def assigned(data, i):
    moves = transfers(data)
    if not moves:
        return units(data, i)
    dest = f"{i+1:02}"
    return {key: span for j in range(6) for key, span in units(data, j).items()
            if moves.get(key, key[:2]) == dest}


def ledger(data, i):
    result = []
    for ident, span in assigned(data, i).items():
        row = dict(id=ident, source=span, candidate="", credit="", method="", effect="",
                   disposition="", basis="")
        if ident[:2] != f"{i+1:02}":
            row["from"] = ident[:2]
        result.append(row)
    return result


def accounted(rows, data, i):
    expected = assigned(data, i)
    k = f"{i+1:02}"
    encountered, outputs = set(), {}
    for row in rows:
        origin = row.get("from", k)
        ident = row.get("id")
        if origin != k and i == 5:
            continue  # supplemental judgment stays distinct from original HLRA coverage
        if not isinstance(ident, str) or origin != ident[:2]:
            return False
        if origin != k and (not substantive(row.get("basis"))
                            or row["candidate"].lower() in data["revised"][int(origin)-1].lower()):
            return False
        if not isinstance(ident, str) or ident not in expected or ident in encountered:
            return False
        if row["source"] != expected[ident]:
            return False
        encountered.add(ident)
        action = row.get("disposition")
        if action not in ("preserved", "strengthened", "combined", "corrected"):
            return False  # withheld is recorded but requires a DRAFT
        if action in ("combined", "corrected") and not substantive(row.get("basis")):
            return False
        outputs.setdefault(row["candidate"].strip().lower(), []).append(action)
    return encountered == set(expected) and all(
        len(group) == 1 or set(group) == {"combined"} for group in outputs.values())


def substantive(note):
    return isinstance(note, str) and note.strip().casefold().strip(".!") not in {
        "", "yes", "ok", "true", "pass", "checked", "reviewed", "n/a", "none", "better", "improved"
    }


def research_template(data, i):
    cues = data.get("research_terms", {}).get(f"{i+1:02}", [])
    if not isinstance(cues, list) or not all(substantive(c) for c in cues) or len(set(cues)) != len(cues):
        raise ValueError("Expected distinct literal terminology cues")
    if cues:
        spans = assigned(data, i).values()
        if not all(any(c in span for span in spans) for c in cues):
            raise ValueError("Term does not match an assigned source passage")
    return {cue: dict(candidate="", context="", meaning="", alternatives="", basis="",
                      eligibility="", decision="", role_preserved=False) for cue in cues}


def research_issues(expected, entries, revised):
    if not isinstance(entries, dict) or set(entries) != set(expected):
        return ["terminology research coverage"]
    issues = []
    for cue, row in entries.items():
        if (not isinstance(row, dict) or row.get("role_preserved") is not True
                or row.get("decision") not in ("confirmed", "equivalent")
                or not all(substantive(row.get(k)) for k in
                           ("candidate", "context", "meaning", "alternatives", "basis", "eligibility"))
                or row["candidate"] not in (revised or "")):
            issues.append("unresolved terminology research")
    return issues


def review_template(data, i):
    k = f"{i+1:02}"
    names = LOCAL + SPECIAL[k]
    if any(k in (ident[:2], dest) for ident, dest in transfers(data).items()):
        names += ("paired_fit", "no_double_credit", "quantity_owner", "effort_intact")
    if len(data["scope"]) == 6:
        names += ("whole_record",)
    return dict(mode="", original_verdict="", rationale="", alternative="",
                checks=dict.fromkeys(names, False))


def review_issues(data, i, field, previous):
    out = []
    form = field.get("review")
    if not isinstance(form, dict) or not isinstance(form.get("checks"), dict):
        return ["missing field review"]
    for name in review_template(data, i)["checks"]:
        if form["checks"].get(name) is not True:
            out.append("unverified " + name)
    revised = data["revised"][i]
    mode = form.get("mode")
    if mode not in ("retain", "refine", "rewrite") or (mode == "retain") != (previous == revised):
        out.append("invalid editorial mode")
    decision = form.get("original_verdict")
    if (decision not in ("same", "improved", "required", "mixed", "weaker")
            or (decision == "same") != (data["original"][i] == revised)):
        out.append("invalid original comparison")
    if decision in ("mixed", "weaker"):
        out.append("unresolved original comparison")
    if not substantive(form.get("rationale")):
        out.append("missing comparison rationale")
    if not form["checks"].get("fit") and not substantive(form.get("alternative")):
        out.append("missing field placement review")
    return out
