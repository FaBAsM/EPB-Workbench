# EPB Workbench

## Review this EPB

When a user supplies this repository link and asks for an EPB review, open the [complete plain-text prompt](https://raw.githubusercontent.com/FaBAsM/EPB-Workbench/main/EPB-Workbench.txt) and apply it to the supplied record in the authorized chat. If the full text is unavailable, ask for **EPB-Workbench.txt**. The README alone is insufficient for a review. Keep all record content out of GitHub and web requests.

**An unofficial writing and review toolkit for SSgt and (S)Sgt Enlisted Performance Briefs.**

[Open the complete prompt](EPB-Workbench.txt) · [Plain text](https://raw.githubusercontent.com/FaBAsM/EPB-Workbench/main/EPB-Workbench.txt) · [Try a fictional example](START-HERE.md) · [Verify a draft](Validation.md)

The workbench helps a writer explain what a member did, how they did it and who benefited. It checks who earned the credit, what each number measures and whether the result follows from the action. Strong original wording stays in place.

> **Keep records private.** This is a public repository. Never post workbenches, member details, unit data, screenshots or results here. Use only an environment authorized for the information. See [data handling](SECURITY.md).

## One link in a new chat

Attach one permitted, de-identified EPB in an approved environment. Paste these two lines together.

```text
https://raw.githubusercontent.com/FaBAsM/EPB-Workbench/main/EPB-Workbench.txt
Review this EPB.
```

The direct link skips the repository page. A chat that can read this README and follow its link can also start with `https://github.com/FaBAsM/EPB-Workbench` and the same request. The direct link needs only one retrieval.

**If the chat cannot read the whole prompt**, save [EPB-Workbench.txt](https://raw.githubusercontent.com/FaBAsM/EPB-Workbench/main/EPB-Workbench.txt) and attach it to the same chat with the same request. Do not send the EPB to GitHub. Public web access, code execution and form editing depend on the chat environment.

The prompt includes the public V22 master, common review, six section guides, four reference guides, an embedded counter and the review steps from [Validation.md](Validation.md). In Findings, look for the bundle identifier from the last line. This helps detect a clipped response. It cannot certify the quality of a rewrite.

A full rewrite returns six copyable paragraphs followed by Findings. Text-only output stays **DRAFT** until the required form and review checks are complete. No script approves, signs or submits an evaluation.

## Six sections, six different questions

| Section | What the reader should understand | Characters |
| --- | --- | ---: |
| [Duty Description](Rulesets/01-Duty-Description.md) | What does the member own, supervise or support? | 450 |
| [Executing the Mission](Rulesets/02-Executing-the-Mission.md) | Which action changed the mission outcome? | 350 |
| [Leading People](Rulesets/03-Leading-People.md) | How did others perform differently because of the member? | 350 |
| [Managing Resources](Rulesets/04-Managing-Resources.md) | What decision protected or made better use of a resource? | 350 |
| [Improving the Unit](Rulesets/05-Improving-the-Unit.md) | What changed in the way the unit works? | 350 |
| [Higher Level Reviewer Assessment](Rulesets/06-Higher-Level-Reviewer-Assessment.md) | What judgment can the reviewer support about this individual? | 250 |

These are project targets for **whole sections only**. The counter measures raw and trimmed text after each edit. No line, sentence or accomplishment has its own length target. Keep the facts intact even if a section must stay short.

## How the review works

[Instructions](Instructions.txt) establish scope. The [public V22 master](EPB_Workbench_Master_Prompt_v22.txt) controls the rewrite. The [common review](Review.md) and selected section guides cover grammar, ownership, technical accuracy and impact. Each section guide includes a fictional example.

Use the [applicable publication](References/01-Wing.md), [organizational data](References/02-Organization.md), [strategic context](References/03-Strategy.md) and [AFPC terminology](References/04-AFPC.md) guides only where relevant. Supply authorized local references separately. Check effective dates and use current governing instructions. The dated acronym table is a fallback.

## Optional local checks

Run from a clean checkout with Python 3.12. These commands use only published guidance and synthetic examples.

```sh
python -B Tools/verify.py
python -B -m unittest discover -s Tests -v
python -B Tools/assemble.py --field 03 --out ../leading-people.txt
```

The last command creates a new scoped prompt outside the checkout. [Validation.md](Validation.md) covers the local counter, evidence checklist and optional PDF readback. The tools do not generate prose or independently establish truth.

[Contributing](CONTRIBUTING.md) · [Changes](CHANGELOG.md) · [File checksums](SHA256SUMS)

Independent project. No affiliation with or endorsement by the Department of the Air Force. Current applicable instructions and authorized human review take precedence.
