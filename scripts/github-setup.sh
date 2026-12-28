#!/usr/bin/env bash
# One-time GitHub setup: labels, milestones, and protection of `main`. Needs `gh auth login` with
# admin rights on the repo. Safe to re-run (existing labels/milestones are skipped or updated).
set -euo pipefail
repo=$(gh repo view --json nameWithOwner -q .nameWithOwner)

label() { gh label create "$1" --color "$2" --description "$3" --force >/dev/null; }
label feature        0e8a16 "New capability or task"
label bug            d73a4a "Something is broken or a result is wrong"
label freeze-lifted  fbca04 "PR may touch frozen files (plan rule 6)"
label blocked        b60205 "Waiting on an owner decision"
for a in analyzer datagen legal eval docs repo; do label "area:$a" 1d76db "Area: $a"; done

for m in "C: faithfulness" "D: demo" "E: local model" "F: held-out and human labels" "G: drafter improvements"; do
  gh api "repos/$repo/milestones" -f title="$m" >/dev/null 2>&1 || true
done

# Squash-merge only, delete branches after merge, issues on.
gh api -X PATCH "repos/$repo" -F has_issues=true -F allow_squash_merge=true -F allow_merge_commit=false \
  -F allow_rebase_merge=false -F delete_branch_on_merge=true >/dev/null

# Ruleset: PRs required on main, CI must pass, no force-push or deletion.
# No approving review is required (single maintainer); add it if a second person joins.
gh api "repos/$repo/rulesets" --input - >/dev/null <<JSON
{
  "name": "main",
  "target": "branch",
  "enforcement": "active",
  "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
  "rules": [
    {"type": "pull_request", "parameters": {"required_approving_review_count": 0,
      "dismiss_stale_reviews_on_push": false, "require_code_owner_review": false,
      "require_last_push_approval": false, "required_review_thread_resolution": false}},
    {"type": "required_status_checks", "parameters": {"strict_required_status_checks_policy": true,
      "required_status_checks": [{"context": "tests"}, {"context": "dataset-repro"}, {"context": "frozen-files"}]}},
    {"type": "non_fast_forward"},
    {"type": "deletion"}
  ]
}
JSON
echo "done: labels, milestones, merge settings, ruleset for $repo"
