# Research round 2

Second research pass: enforcement decisions from the primary texts, verification and updates of the
first report (`aml_eu_sweden_transaction_monitoring/report.md`), and options for a regulatory
knowledge base. Run by Sonnet subagents with deliberately narrow context; synthesis is done
afterwards by the orchestrating session.

## Files

| Path | Purpose |
|---|---|
| `brief.md` | The only shared context an agent receives, including the checkpoint protocol |
| `outline.yaml` | The 16 tasks: question, wave, dependencies, call budget |
| `state.json` | Orchestrator state: status of every task |
| `tasks/<id>/` | Per-agent `state.json`, `findings.jsonl` (append-only), `summary.md` |
| `corpus/` | Plain-text copies of primary documents, downloaded once by the orchestrator |

## Why agents see so little

Round 1 gave agents expected answers in the task descriptions and asked them to write "implications
for the prototype". Both push an agent towards confirming what it was told. Here an agent gets the
brief and one neutral question. It reports claims with quotes and locators, and never interprets.

## Run protocol (orchestrator)

1. Tasks launch in dependency order as usage allows; waves are only a default ordering.
   Plan usage is read from `~/.claude/state/usage-limits.json`, written by the `usage-bar` mod
   whenever the limits change (`limits[]` with `kind`, `percentUsed`, `resetsAt`).
   - Launch a task only if `five_hour.percentUsed` + (running agents + 1) x average percent per
     agent so far is at most 85. Until one agent has finished, assume 5 points per agent.
   - Concurrency: 3 below 60%, 1 from 60%, 0 once the rule above fails.
   - Paused: wait until `five_hour.resetsAt`, then continue with unfinished tasks.
   - `seven_day.percentUsed` at 85 or more: stop and ask the user.
   - If the usage file is missing or its `resetsAt` is in the past with no newer reading, run one
     agent at a time and say so.
2. Before launching a task, set its status to `running` in `state.json` and record the usage
   reading. On completion record the agent's final status (`done`, `budget_exhausted`,
   `paused_usage`, `blocked`), its token count, and the usage reading again.
3. Agent prompt = an instruction to read `brief.md` in full first (instead of pasting it) + task id + working directory + usage file path + the
   task's `question` (+ the wave-3 common constraint, + corpus paths if any). Nothing else.
4. Between tasks 01 and 02–04: download the decision PDFs found by task 01 and convert them with
   `pdftotext -layout` into `corpus/`. Agents then search the text instead of loading PDFs.
5. Before task 05: write `tasks/05/claims-to-verify.md` from the `[uncertain]` items in the round-1
   report, as bare claims without sources or confidence.
6. Before task 16: write `tasks/16/sample.jsonl`, a random 10% of findings from tasks 02–09.
7. Run as a self-paced loop: report briefly when a wave completes, and keep going without waiting
   for the user unless a stop condition above applies.

## Resuming after an interruption or a usage limit

All progress is on disk; nothing depends on a session surviving.

1. Read `state.json`. Any task marked `running` was interrupted.
2. For each interrupted, `paused_usage`, or `budget_exhausted` task, read `tasks/<id>/state.json` to see how far it
   got, then relaunch it with the same prompt. The agent reads its own state file first and
   continues from its queue, skipping finished sources.
3. Tasks marked `done` are never rerun.

To resume in a new session, say: "resume research round 2".

## After the agents

The orchestrator writes, from the findings files only:

- `enforcement.md`: corrected enforcement section with page-level citations
- `report-changes.md`: what in the round-1 report is confirmed, corrected, or outdated
- `knowledge-base-options.md`: options and a recommendation
