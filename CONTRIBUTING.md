# How changes get made

GitHub is the source of truth. If it is not in an Issue or on `main`, it is not decided or done.

1. **Issue first.** Every change starts as an Issue (feature/task or bug template). It states the
   goal and checkable acceptance checks. Open decisions go in the Issue, and work waits for them.
2. **One Issue, one branch, one PR.** Branch name `<issue-number>-short-slug` from `main`.
   Never commit to `main` directly.
3. **PR closes the Issue** (`Closes #N`). The PR template lists what the reviewer checks. CI
   (`.github/workflows/ci.yml`) must be green: scoring tests, offline pipeline test, dataset
   reproduces byte-identically, and no frozen file touched without the `freeze-lifted` label.
4. **Squash-merge.** `main` stays linear, one commit per Issue.
5. **Log it.** Each PR adds its dated entry to `docs/history.md`.

`docs/implementation-plan.md` keeps the background and rules for agents. Its task list lives in
Issues from now on; do not track status in both places.

## Labels
`feature`, `bug`, `freeze-lifted` (PR may touch frozen files), `blocked` (waiting on owner decision),
plus one per area: `area:analyzer`, `area:datagen`, `area:legal`, `area:eval`, `area:docs`, `area:repo`.
Milestones are the plan's phases (C, D, E, F, G).
