# Maintaining the public edition

Use only fictional examples and public guidance. Read [data handling](SECURITY.md) first. Keep real cases outside Git, including local branches. Review each proposed change for its effect on the strongest supported wording, attribution, grammar, reference scope and whole-section targets.

1. Verify the starting revision with `python -B Tools/verify.py`. Work on a separate branch. Make changes in the individual source guides or tools. Add a synthetic test for any new behavior.
2. Inspect the diff. For a deliberate file addition update both the exact paths in `.gitignore` and `PATHS` in [verify.py](Tools/verify.py). A change to the controlling master requires separate review of its normalized SHA-256 pin and the embedded counter.
3. Only after review, regenerate the prompt and manifest from the repository root. Use a fresh external output path.

```sh
python -B Tools/verify.py --record
python -B Tools/assemble.py --out ../reviewed-prompt.txt
python -B -c "from pathlib import Path as P; P('EPB-Workbench.txt').write_bytes(P('../reviewed-prompt.txt').read_bytes())"
python -B Tools/verify.py --record
python -B Tools/verify.py
python -B -m unittest discover -s Tests -v
```

4. Check the generated diff and the complete staged file list. Confirm the scope, count, terminology and no-regression checks still pass. Verify the published commit in a clean checkout.

During an ordinary review, a mismatch calls for retrieving a trusted revision. Regenerating checksums would hide the change. A matching manifest alone cannot authenticate a publisher.
