"""Review evidence for a wording choice. This is not a prose scoring model."""
import re

GAINS = ("ownership", "method", "causation", "clarity", "accuracy", "emphasis", "judgment")
FOCUS = {
    "01": ("responsibility", "scope_basis"),
    "02": ("intervention", "mission_effect"),
    "03": ("authority", "behavior", "team_result"),
    "04": ("resource_decision", "unit_basis"),
    "05": ("change_mechanism", "stage_reached"),
    "06": ("judgment", "evidence_order"),
}
AWARD = re.compile(r"\b(award|won|winner|honors?|of the (month|quarter|year))\b", re.I)


def supplied(value):
    return isinstance(value, str) and bool(value.strip())


def baseline(data, index):
    other = data.get("comparison")
    if other is None:
        return data["original"][index]
    if (not isinstance(other, dict) or set(other) != {"case", "period", "fields"}
            or any(other.get(k) != data[k] for k in ("case", "period"))):
        raise ValueError("Comparison must belong to the same case and period")
    values = other["fields"]
    if not isinstance(values, list) or len(values) != 6 or any(
            x is not None and not supplied(x) for x in values):
        raise ValueError("Use six prior text slots with null for unavailable values")
    return values[index] if values[index] is not None else data["original"][index]


def template(data, index):
    before = baseline(data, index)
    after = data["revised"][index]
    k = f"{index+1:02}"
    return dict(decision="retain" if before == after else "", reason="", before="", after="",
                strongest="", syntax="", measures="", focus=dict.fromkeys(FOCUS[k], ""))


def words(value, normalize=False):
    tokens = re.findall(r"\w+", value.casefold())
    if not normalize:
        return tokens
    aliases = {"aided": "helped", "assisted": "helped", "backed": "helped",
               "supported": "helped", "team": "crew", "fixed": "repaired"}
    return [aliases.get(t, t) for t in tokens]


def token_swap(a, b):
    """A one-word replacement may matter. Require the specific meaning or grammar change."""
    left, right = words(a), words(b)
    return len(left) == len(right) and sum(x != y for x, y in zip(left, right)) == 1


def issues(data, index, choice):
    if not isinstance(choice, dict):
        return ["missing editorial review"]
    k = f"{index+1:02}"
    a, b = baseline(data, index) or "", data["revised"][index] or ""
    decision = choice.get("decision")
    problems = []
    if a == b and decision != "retain":
        problems.append("unchanged text credited as an improvement")
    if a != b and decision not in GAINS + ("required", "mixed"):
        problems.append("missing substantive change or restore baseline")
    for key in ("reason", "syntax", "measures"):
        if not supplied(choice.get(key)):
            problems.append("missing " + key)
    for key, value in (("before", a), ("after", b), ("strongest", b)):
        if value and (not supplied(choice.get(key)) or choice[key] not in value):
            problems.append("unmatched " + key)
    if decision in GAINS:
        if (choice.get("before") == choice.get("after") or words(a) == words(b)
                or words(str(choice.get("before"))) == words(str(choice.get("after")))):
            problems.append("no demonstrated difference")
        if words(a, True) == words(b, True) and words(a) != words(b):
            problems.append("equivalent substitutions need a required repair or restoration")
        if token_swap(a, b) and not supplied(choice.get("meaning_change")):
            problems.append("single substitution requires meaning change")
    if decision == "mixed":
        problems.append("unresolved tradeoff")
    focus = choice.get("focus")
    for item in FOCUS[k]:
        if not isinstance(focus, dict) or not supplied(focus.get(item)):
            problems.append("missing assessment of " + item)
    if k == "06" and supplied(choice.get("strongest")) and choice["strongest"] in b:
        if AWARD.search(b[:b.index(choice["strongest"])]) and not supplied(choice.get("opening_reason")):
            problems.append("recognition precedes evidence without explanation")
    return problems
