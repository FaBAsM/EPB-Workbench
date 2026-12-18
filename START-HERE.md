# Start a review from a link

Attach one permitted record privately in an approved chat and paste the following together.

```text
https://raw.githubusercontent.com/FaBAsM/EPB-Workbench/main/EPB-Workbench.txt
Review this EPB.
```

For the shorter repository link, try the following when the chat can follow links from a README.

```text
https://github.com/FaBAsM/EPB-Workbench
Review this EPB.
```

Look for the six revised paragraphs followed by Findings with the bundle identifier and the checks actually performed. If the response only explains the repository, asks you to activate it or cannot read all the instructions, attach the [plain-text prompt](https://raw.githubusercontent.com/FaBAsM/EPB-Workbench/main/EPB-Workbench.txt) to the same chat and repeat the request. Use the text in full. Search excerpts may skip rules, and a cached copy can be older than the current release.

For a retrieval test without a record, supply the link and ask “Which guides are present? Quote the final bundle line.” Compare the reply with the end of the file. This tests access to the final line only.

## Try a section review

Load [EPB-Workbench.txt](EPB-Workbench.txt) in your approved writing environment. Use the following fictional exercise to check the workflow before working with any real material.

### Try this request

```text
Review Leading People only. Use the supplied fictional text as the entire record.
Preserve the difference between the trainer's actions and the team's results.
Report the actual raw and trimmed character counts and any missing checks.

Original
The trainer led 3 trainees through practice calls. They qualified on the desk.
The trainer created a checklist for the calls and observed each trainee.
All 3 qualified without assistance and the team reopened the afternoon desk.
```

### What to look for

- The trainer created the checklist and observed the practice calls. Each trainee earned the qualification. The team reopened the desk.
- The revision should repair the ambiguous subject in “They qualified” and remove the repeated qualification claim.
- Three trainees appear once as a group. No time savings, pass rate, staffing shortage or award can be inferred.
- Only Leading People gets rewritten. A shorter, accurate DRAFT is preferable to invented details. The missing PDF check stays UNKNOWN.

A possible sentence for the first part is “The trainer created a practice call checklist and observed 3 trainees as they worked toward independent desk qualification.” This illustrates attribution. It is only part of a paragraph. See the [section guide](Rulesets/03-Leading-People.md) for a complete example.

## Choose another mode

| Request | Expected behavior |
| --- | --- |
| Review this EPB | Rewrite all six fields and return Findings. |
| Review Managing Resources | Rewrite just that field. Preserve the rest. |
| Findings only | Identify specific issues and preserve all original wording. |
| Statements only | Return the requested paragraphs and keep checks internal. |
| Compare this revision with the original | Explain gains, losses and unchanged language. A previous draft supplies no new facts. |

For a full private review, provide one current record, its report period, any corrections and authorized references in the approved environment. Identify wording that must stay unchanged. A blank form is optional for drafting. For form verification use an authorized editable copy and inspect the result. Keep the entire case outside GitHub.

[Back to the overview](README.md)
