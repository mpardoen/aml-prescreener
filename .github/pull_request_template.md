Closes #

## What and why


## Acceptance checks
<!-- Copy the task list from the issue and tick what you verified. -->
- [ ] 

## Checklist
- [ ] One issue, one PR. Branch is not `main`.
- [ ] `docs/history.md` has a dated entry for this change.
- [ ] Tests pass (`analyzer/test_scoring.py`, `analyzer/test_offline.py`, `datagen/test_scoring.py`).
- [ ] No frozen file changed, or the freeze was lifted in the linked issue.
- [ ] A changed scorer or extractor has a new version string, a test, and old versus new figures in this PR.
- [ ] No API key, no `.env`, no raw run output outside `docs/results/`.
- [ ] The analyzer still never closes or decides an alert (rule 7).
