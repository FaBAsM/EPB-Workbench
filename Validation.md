# Private release review

Use [Instructions.txt](Instructions.txt) to write. Use this procedure to verify an authorized rewrite. It does not activate a rewrite, change V22, impose line targets, or authorize signing. Findings-only work stays read-only. Keep the entire case outside this repository. Do not send case material to CI, GitHub, issue trackers or external searches.

## Before writing

1. Resolve the trusted repository and commit outside the checkout. Use one revision per repository for the entire review. Compare the release digest with the independently pinned project value when one is supplied. Run `python -B Tools/verify.py` before assembly. A mismatch means the installation is untrusted. Retrieve the pinned copy again or use the designated V22 fallback. Never fix drift by regenerating a manifest during a review.
2. Use one case key and one report period. Compare the identity and dates on the record, notes and corrections. Isolate mixed members. Capture all six literal original values before cleanup, even for a partial form edit. Mark the requested scope separately. Preserve locked wording and identify conflicts before writing.
3. Record actual publication access, effective dates and applicable sections. Check for updates at the report closeout. A recent retrieval cannot extend a snapshot. A missing optional strategic link carries no penalty. An unresolved material policy or data check keeps the affected field DRAFT. Do not label a snapshot as a live check.

## During drafting

Maintain one private evidence row per distinct effort. Keep the source cue and intended field together with the actual owner, method, object, quantity, unit, period, immediate consequence, beneficiary, qualification and recognition where available. Capture the governing cue for a validated correction. Preserve direct work, supervision and team results separately.

For each sentence identify the subject, finite verb, object, completion of the thought, referents and modifiers. Test the direction of causation. Compare what changed for the beneficiary. Re-read numbers with their nouns and units. Check financial categories, technical suffixes, relative dates, firsts, award recipients and nomination versus selection. Compare against the original after every substantive change. Retain a stronger original clause. Remove generic praise before sacrificing specific work. Never weaken the original merely to sound different.

Audit all requested fields for duplicated credit and shifted evidence. A repeated equipment name is not duplicate credit. Trace each outcome to its own intervention. For a confirmed blank HLRA, identify contributing fields under V22 and add judgment without duplicating output. Never equate unreadable text with an empty value. When a correction changes one fact, revisit its dependents and count that field again. Leave unaffected wording frozen.

## Local command sequence

Use Python 3.9 or later. The optional PDF reader requires pypdf in the authorized local environment. Without it, continue drafting and record the missing PDF check. Never install or upload a member record as a dependency.

Create a private UTF-8 JSON file with the five required keys below. Optional keys are `comparison` and `cuts`. Use a local opaque case key and report period. Supply each original as a literal string, an empty string for confirmed blank or null for unreadable. Use null in revised for untouched or unavailable fields. Scope is a list of two-digit strings. A full run names all six even if one is unavailable. This deliberately incomplete synthetic example illustrates a partial review.

```json
{
  "case": "fiction-A",
  "period": "example-period",
  "scope": ["03"],
  "original": ["duty", "mission", "people", "resources", "improvement", "assessment"],
  "revised": [null, null, "candidate", null, null, null]
}
```

At intake, inventory efforts before drafting. The local tool generates stable source IDs for passages separated by terminal punctuation and whitespace. Passage boundaries are coverage prompts only. A continuation or abbreviation may create multiple rows for one effort. Additional independent actions can share a sentence. Supply optional cuts such as `{"02":[61,124]}` as ordered zero-based Unicode offsets into that original field to separate additional efforts. Inspect the boundaries. The source text and cuts are bound to the case fingerprint. Use the same partition throughout that review.

When a previous revision is designated, add a comparison object with the same case and period and a fields array of six literal previous strings. Use null in an unavailable slot to compare against the original. Verify identity independently. A matching label alone cannot establish identity. The previous text supplies no evidence. It is included in the private record fingerprint.

1. Generate or maintain the evidence register as the review proceeds. Use the V22 counter for every changed string. The legacy counter accepts only original, revised and optional saved arrays. It never certifies readiness.
2. After fitting, populate the designated copy under V22. Prepare a checklist bound to the exact inputs and saved file. Replace the illustrative paths below with private paths. Omit both PDF options if unavailable.
3. Fill the generated checklist privately. Apply only checks actually performed. Run the second command with the same inputs. Never publish the files or shell output.

```sh
python -B Tools/release.py ../private/case.json --pdf ../private/output.pdf --template ../private/blank.pdf --prepare ../private/review.json
python -B Tools/release.py ../private/case.json --pdf ../private/output.pdf --template ../private/blank.pdf --review ../private/review.json
```

### Coverage and field decisions

Keep every generated ID and exact source span. Add a literal candidate excerpt, actor and recognition in credit, intervention in method and consequence in effect. Set disposition to preserved, strengthened, combined, corrected or withheld. For combined or corrected rows give the basis and account for each linked detail. Record the reason for withheld material and leave that section DRAFT. For a blank assessment add contributing source entries as described below. Check each distinct effort even if a generated span contains more than one. A prior revision never establishes a claim.

Under review choose mode retain, refine or rewrite against the comparison baseline. Record original_verdict as same, improved, required, mixed or weaker against the original. Describe the actual gain, repair or tradeoff in rationale. A mixed or weaker result remains DRAFT. If fit fails, describe a same-record alternative or its absence in alternative. Mark each check true only after the corresponding reading in Instructions and the field guide. Whole-record review applies only to full runs. For any claimed gain supply meaning_change in editorial, even when several words changed. Flagged phrases are prompts for judgment. A required correction may repair spelling or punctuation without claiming a substantive gain.

### Editorial decision for each requested field

Complete the generated editorial object while comparing the drafts. Use literal excerpts in before and after and quote the strongest supported phrase in strongest. For a confirmed empty baseline, leave before empty. In syntax, compare the grammar of those excerpts and explain the effect on meaning. In measures, map the figures to the correct work or state that none apply. Answer each field's focus questions with specific findings. State a factual limit if evidence is absent. Describe the gain or reason to keep the wording in reason.

Choose retain for identical text. For a demonstrable gain select ownership, method, causation, clarity, accuracy, emphasis or judgment. Record meaning_change for every claimed gain. Use required for a necessary correction without a separate editorial gain. Use mixed for an unresolved tradeoff, which keeps that field DRAFT. Restore a stronger supported version before final fit where possible. Explain any recognition before the main assessment evidence in opening_reason. The tool flags some common recognition terms. Review the actual language even if no warning appears.

These checks validate excerpts and required decisions. A reviewer must still weigh meaning, scope, credit and losses. Rebuild older private checklists for this release. Preserve the original evidence and complete only the new or affected checks.

### How to complete the generated checklist

- Leave release, record and form fingerprints unchanged. An edit invalidates the prior release decision. Generate a new checklist by a new filename. Reuse unchanged evidence only after comparison. Recheck affected facts, dependencies and the final PDF. Do not rerun the writing process solely to refresh validation.
- In references record the actual edition, basis and local check date in YYYY-MM-DD. Set valid_through only for a known expiry. Set each status to checked, unknown or inapplicable. Only wing and organization permit inapplicable with a documented reason. For AFPC, state whether the source was live or a dated fallback and what remained unknown. Mark checked only if the applicable terminology was established under V22. Strategy is optional. At each new review verify supersession independently.
- In each field, complete the generated coverage rows for every effort. Use literal excerpts for source and candidate. Describe the actor and recognition in credit, the actual decision in method, and the result, quantities, beneficiary and limits in effect. For an HLRA supported by another field, add a from key with its two-digit code. For claims based solely on supplemental material beyond the original strings, use V22 manual review and document the source privately. Do not fabricate matching text.
- Explain each resolve entry with the specific source and disposition. It is a review cue. A change from 240 to 940 requires a real correction or restoration. A dollar figure with an unchanged value can still shift from recovery to savings. Never clear an unsupported change by writing a justification for it.
- Set each check to true only after verifying it. Identity covers the member and period. Facts covers every effort and measure. Ownership includes awards. Causation includes mission effects. Grammar includes standalone statements where required. Individualization and no_regression require the original comparison. Terminology includes live or properly identified fallback checks. Locks includes withheld wording. Field_fit and cross_field cover assignment and duplication. Visible requires visual inspection of the final rendering.
- Inspect all six saved values including untouched fields, appearances, clipping, hidden overflow, editability, counters, unrelated entries and identity of the blank. Set the three form checks only after direct inspection. A failed file integrity check withholds that PDF. Continue delivering supported text. A partial run never produces an overall READY.

The program checks the designated six Text widgets, rectangles, stored strings and common appearance text operators. It cannot prove absence of clipping, detect every changed fact, validate a source on its own or make a human review truthful. Unsupported PDF encodings require direct inspection. If tools are unavailable, complete equivalent V22 checks privately and document the actual method. Never override a failed or missing required check with a mechanical pass. Text-only work stays DRAFT.

## Resolution and paired validation

Default validation is unchanged. Before an authorized move use the original generated IDs and literal spans. Add only to the private record an optional redistribution object with authorized set to true, authority containing the actual instruction, matching case and period, and a nonempty moves array. Each move requires id, source (the entire original span), to (another two-digit MPA code) and reason. Check authority manually. A flag cannot grant permission. Use all six populated sections. Keep at least one effort in each original MPA. Map all parts of an effort. No whole-field substitutions.

Prepare again. Complete each generated row at its assigned destination with its original ID, source and generated from code intact. Supply a distinctive literal candidate and substantive basis for each move. Check paired_fit against both versions, no_double_credit across all six, quantity_owner by number, object and beneficiary, and effort_intact including linked continuations. A missing or duplicated ID, mismatched source, reused moved excerpt in the source, changed numeric inventory or failed partner holds the transaction. Equivalent numeric formats may need normalization in prose or manual V22 review. The program cannot infer semantic equality. Reject a weaker pairing. Do not relabel transferred work as an HLRA citation.

For each open issue log privately the recovery locations, mandatory or optional nature, retained and missing facts, and the smallest clarification still needed. A functional description requires an exact source cue for its function and a documented technical-equivalence decision. A title alone cannot supply function. The original term remains in Findings. Trace reviewer judgments to the member's observable conduct, preserve the original assessment evidence and document distinct source fields. Recheck the final six against original IDs and any previous READY fields. Regression tests must include a permitted transfer, failed partners and unchanged no-transfer behavior.

## Contextual terminology check

For every unresolved term flagged at intake, add its literal source cue to the optional private record map research_terms, keyed by in-scope two-digit field. Each value is a list of distinct source excerpts. Use the destination field for approved transfers. If no terms require research, omit the map. The release tool binds the list to this record and generates a research entry per cue.

Complete the research step in References/04-AFPC.md. For each entry document the exact final wording in candidate, contextual evidence in context, most plausible meaning in meaning, alternatives considered in alternatives, the specific source or correction and access limitations in basis, and the separate abbreviation decision in eligibility. Set decision to confirmed, equivalent, likely or unresolved. Use equivalent only when a documented description preserves all material details. Verify role_preserved manually. Only confirmed or equivalent can clear this check. Preserve other checks, including AFPC status, source coverage and the final literal counts.

The local checker does not browse, infer confidence or verify the truth of the notes. The reviewer must identify uncertain terms, consult sources where permitted and assess semantic fit. Never place private notes in the repository.

## Maintenance and rollback

Use a separate branch and inspect the diff, source editions, semantic changes and count rules before accepting any new baseline. Check that no case material is present. Keep the embedded V22 functions identical. Update the explicit file list only for reviewed additions. Regenerate the published prompt as described in [CONTRIBUTING.md](CONTRIBUTING.md), then run the following commands.

```sh
python -B Tools/verify.py
python -B -m unittest discover -s Tests -v
```

The verifier separately pins V22 and checks the section totals and selected conflicting instructions. It cannot identify every natural-language contradiction. Review all semantic changes manually. The manifest covers the listed files including tools, tests and workflow. It is not a signature. Use a trusted commit and independently reviewed digest. The tests use synthetic records and simulated approvals. Review all published files and run the test suite in a clean checkout before tagging a release. Keep case materials outside version control. Follow CONTRIBUTING.md for prompt regeneration.
