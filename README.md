# EPB Workbench

**An unofficial writing and review toolkit for SSgt and (S)Sgt Enlisted Performance Briefs.**

[Open the complete prompt](EPB-Workbench.txt) · [Plain text](https://raw.githubusercontent.com/FaBAsM/EPB-Workbench/main/EPB-Workbench.txt) · [Try a fictional example](START-HERE.md) · [Verify a draft](Validation.md)

The workbench helps a writer explain what a member did, how they did it and who benefited. It checks who earned the credit, what each number measures and whether the result follows from the action. Strong original wording stays in place.

> **Keep records private.** This is a public repository. Never post workbenches, member details, unit data, screenshots or results here. Use only an environment authorized for the information. See [data handling](SECURITY.md).

## Start in three steps

1. Download [EPB-Workbench.txt](https://raw.githubusercontent.com/FaBAsM/EPB-Workbench/main/EPB-Workbench.txt). It contains the public V22 master, common checks, six section guides and four reference guides.
2. Load the complete file in an authorized writing environment. Start with the [fictional exercise](START-HERE.md). No Python installation is required to use the prompt.
3. Choose the scope. For a full rewrite use **Review this EPB**. For a single section use **Review Leading People**. To keep the original wording use **Findings only**.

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
