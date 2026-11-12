# Research round 3

Third research pass. Round 2 settled what the three large FI decisions say, corrected the first
report, and compared knowledge-base designs. It did not cover what the demo
(`docs/demo-proposal.md`, `docs/aml-triage-go-no-go-onepager.md`) needs in order to be built:
synthetic data, alert rules, what a case record must contain, and how ranking and narratives are
evaluated. It also left some of its own questions open. This round addresses both.

Method is the same as round 2 (`../round2/README.md`): Sonnet subagents with deliberately narrow
context, one neutral question each, quotes with locators, checkpoint files, synthesis afterwards by
the orchestrating session.

## Gaps this round addresses

| Gap | What is missing | Why the project needs it | Source of the gap | Tasks |
|---|---|---|---|---|
| G1 | What the 2027 EU rules require of alert handling: AMLR article by article, and the AMLA draft guideline on ongoing monitoring read in full | The "regulatory ground" in a narrative must be right for the alert's date; round 2 only located the alert-handling paragraphs (prioritisation, backlog, auto-closure, synthetic test data) | Round 2 tasks 06, 09 | 01, 02 |
| G2 | Whether closing an alert as "no suspicion" must be documented, and how | The persona's core claim ("mandatory even to close an alert") has no express rule behind it in the act or FFFS 2017:11 | Round 2 task 09 not-found | 03 |
| G3 | What supervisors say about machine scoring, prioritising, and closing of alerts | The tool ranks alerts; "must not auto-close" is asserted in the persona without a source | Persona doc; round 2 task 08 covered the AI Act only | 04 |
| G4 | Enforcement that actually concerns alert handling | None of the Swedbank, SEB, Klarna decisions has a finding on alert documentation or investigation quality, yet the persona rests on such findings | `../round2/enforcement.md`; task 01 did no per-year sweep | 05-09 |
| G5 | Measured alert volumes, false-positive share, time per alert | Persona figures (90-95%, 20-45 min, 70% of hours) are vendor-tier or unsourced; the PwC figure is still unverified | Round 2 task 05 claim 12 | 10 |
| G6 | Laundering methods seen in Sweden, with quantities | Typologies to inject into the synthetic bank; round 1's section 4 is secondary and unverified | One-pager section 2 | 11 |
| G7 | Monitoring scenarios in implementable detail | The rules layer that produces the alerts and their false positives | One-pager section 3 | 12 |
| G8 | Required content of a case record and of a report to the FIU | Defines the output format of the narrative and the faithfulness target | One-pager section 4; round 1 section 2.4 unverified | 13 |
| G9 | Synthetic data generators and open datasets | Build-or-reuse decision (AMLSim, PaySim, others) | One-pager section 2 spike question | 14 |
| G10 | How alert-ranking models are evaluated | "Compared against the inspector's decision" needs a defined ground truth and metric | Demo proposal; one-pager section 6 | 15 |
| G11 | Evidence on language models in alert investigation, and how narrative faithfulness is measured | LLM layer and two of the three headline evaluation numbers | One-pager sections 4 and 6; round 1 section 2.6 is preprint-level | 16, 17 |
| G12 | Dated versions of Swedish law; reuse terms for FATF and others | Open items blocking the knowledge-base recommendation (option A needs past versions) | `../round2/knowledge-base-options.md` "Open before deciding" | 18, 19 |
| G13 | Unverified statements still in the project documents, and status items that may have moved | Same purpose as round 2 task 05 | Persona, one-pager, round-1 report, round 2 open questions | 20 |

Left out on purpose: Karnov and Notisum pricing, and whether the Obsidian tools run without the
app. Round 2 recommended against both options, so the answers would not change a decision. Corpus
size in tokens is a measurement, not research; the orchestrator does it at synthesis.

## Files

| Path | Purpose |
|---|---|
| `brief.md` | The only shared context an agent receives, including the checkpoint protocol |
| `outline.yaml` | The 21 tasks: question, wave, dependencies, call budget, gap |
| `state.json` | Orchestrator state: status of every task |
| `tasks/<id>/` | Per-agent `state.json`, `findings.jsonl` (append-only), `summary.md` |
| `corpus/` | UTF-8 plain-text copies of primary documents, downloaded by the orchestrator |

## Changes from round 2

- `brief.md` adds four lines learned from round 2: use the Publications Office instead of the
  EUR-Lex website; a fetch that returns a summary does not count as opening a document; corpus
  files are UTF-8 with page markers; fall back to a shell heredoc if the Write tool is refused.
- Corpus files were converted with `pdftotext -layout -enc UTF-8`, so diacritics are intact.
- Corpus prepared before launch: AMLR (Cellar XHTML), AI Act (Cellar XHTML, for task 20), AMLA
  draft guideline Art. 26(5), AMLA draft ITS Art. 69(3), government bill 2016/17:173 parts 1-2
  (Riksdagen open data, with `=== PDF page N ===` markers).

## Run protocol (orchestrator)

As round 2, with these specifics:

1. Usage gate, read from `~/.claude/state/usage-limits.json`: launch only if
   `five_hour.percentUsed` + (running agents + 1) x average percent per agent is at most 85
   (average from round 2: 3.5). Concurrency 3 below 60%, 1 from 60%. When the gate fails, wait
   until `five_hour.resetsAt`. `seven_day.percentUsed` at 85 or more: stop and ask the user.
2. Before launching a task, set it to `running` in `state.json` with the usage reading; on
   completion record final status and the usage reading.
3. Agent prompt = instruction to read `brief.md` in full first + task id + working directory +
   usage file path + the task's `question` (+ corpus paths if any). Nothing else.
4. After task 05: download every decision PDF it lists into `corpus/raw/`, convert to text, count
   the terms named in `outline.yaml` per page, and assign the three densest decisions (other than
   the three read in round 2) to tasks 06-08. Record the counts in `state.json`.
5. Before task 20: `tasks/20/claims-to-verify.md` holds bare claims without sources (written
   before launch).
6. Before task 21: write `tasks/21/sample.jsonl`, a random 10% of findings from tasks 01-19.
7. Self-paced loop; no waiting for the user unless a stop condition applies.

## Resuming

All progress is on disk. Read `state.json`; relaunch any task marked `running`, `paused_usage`, or
`budget_exhausted` whose queue is not empty, with the same prompt. Tasks marked `done` are never
rerun. To resume in a new session, say: "resume research round 3".

## After the agents

Written by the orchestrator from the findings files only:

- `alert-handling-requirements.md`: G1-G4, what the law and supervisors require, per date
- `analyst-world.md`: G5-G8, measured figures, Swedish typologies, scenarios, record content
- `build-inputs.md`: G9-G11, data, ranking evaluation, LLM evidence, faithfulness measurement
- `open-items-closed.md`: G12-G13, plus corrections to the persona and one-pager
