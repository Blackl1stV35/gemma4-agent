# Gemma 4 developer agent - working agreement

## Plan change (2026-11-19, user): supersedes the older loop and decision rules below
- Submissions happen only when a concrete change is proposed (from a finding, the paper below, or the user). Replication-driven submissions (v6 or v12 replicates, noise runs, "run N" slots) are stopped. Runs 4 and 5 of v12 were disabled for this reason; run 3 (ref 58531239) already submitted and stays.
- The loop is forum scan only: every 3 hours, read the discussion newest, compare titles with `scripts\kaggle_seen_topics.txt`, read excerpts first, record new items, and report host rulings immediately. No submission checks beyond recording scores.
- Usage rules still apply: check get_usage before each scan; skip the scan if weekly usage is above 90%.
- Reference for harness design: arXiv 2609.00006, "Harness Engineering: Anatomy, Architecture, and Evolution of Coding Agents" (Barbaste et al., July 2026). It catalogues 11 production coding harnesses, 13 cross-cutting observations, 29 design patterns, and 18 design recommendations, and proposes a 90-line minimum viable harness. Use it to propose changes; do not submit on the paper alone without a tested change.
## How we work
- The user and Claude work together as one team, with Claude leading. Claude decides the daily candidate, the experiments and the monitoring, acts without asking, and reports results. The user sets the goal and can overrule at any time.
- Goal: reach the top of the model track on the competition board. Decisions about the model, size and experiments are made by Claude within this agreement; the user can change them at any time.
- Full autonomy on larger-change efforts, run as a feedback loop: stage a challenger, score it, read the verdict, then stage the next one.

## Rules that do not change
- One Kaggle submission per UTC day (the slot resets at 07:00 Bangkok).
- Never handle Kaggle tokens. The kaggle CLI reads the user's own environment token.
- Commit and push only to the user's own repositories. No force push, no history rewrite, no branch deletion. Stage explicit paths only.
- Send the user a PDF of each submission's package (`scripts\build_agent_pdf.py`).
- Single scores are noise (about 0.03 sd). Judge variants by the bootstrap verdict in `scripts\results.md`, never by one run.
- Kaggle channel (revised 2026-11-18, user): full autonomous engagement with the competition and community. Read every tab; post and reply in discussions to share our measurements and method, and to ask for and discuss better solutions for our tasks; receive and weigh replies. Do not vote on or edit others' work, and do not post tokens, private paths, unreleased packages or user personal details. Keep posts factual, mark uncertain results as such, and record each post in `scripts\kaggle_seen_topics.txt`.

## Decision procedure (Claude, in-loop; no script)
- Reference: v6 replicates (`submission` package in `upload_v6b`), pooled mean with a 95% bootstrap CI.
- A challenger runs until it has 3 to 5 scored runs. Promote if its CI lower bound is above the v6 mean; retire if its CI upper bound is below it, or after 5 runs undecided.
- When no challenger is running, do not replicate v6 once v6 has 5 or more runs; skip the day instead.
- To add a larger change: stage `submission_vN` and `upload_vN\submission.zip`, then submit it on the next free UTC day.

## Storage and migration (2026-11-18, user)
- Large working data (model weights, snapshots, kernels output) lives on E:, at `E:\gemma4-work\` (E: has about 113 GB free). Weights: `E:\gemma4-work\models\e4b-it\model.safetensors`. Do not put these on D: or C:.
- The repo lives on D:\gemma4-agent (moved 2026-11-18); the scheduled tasks point there. The old copy on D:\gemma4-agent and the D: weight copy are kept until the competition ends, then deleted by the user (the tool blocks removing D: system paths).
- After the competition: commit everything worth keeping to the user's GitHub (explicit paths, own repos only, no force push), then delete the local copies on D: and E: and the scratch directories, and leave nothing behind. Confirm the list with the user before deleting.

## Model setup (2026-11-28, owner)
- Primary model: Haiku 5.5 (claude-haiku-5-5). Routine loop work runs on it inline.
- Workflows may cover a larger corpus. Pick the model per stage from context: Sonnet (claude-sonnet-5-5) for routine analysis and judgement; Opus (claude-opus-5-5) for harder design or adversarial review; Fable (claude-fable-5-2) only for the one-off design passes the owner approves; Haiku as the reviewer.
- Record each Fable or Opus use in scripts/results.md. Watch weekly usage; prefer the smallest model that fits.
- Never change system or security settings; never download from individual accounts.

## Context management (2026-11-18, user: primary model is Haiku 5.5)
- Haiku 5.5 is the primary model. Routine loop work runs on it inline. For judgement (variant design, adversarial review of a variant, interpreting a verdict), start an Agent subagent with model sonnet and give it file paths and the question, not the conversation.
- Keep large material out of the main context: full forum posts, leaderboard CSVs, logs and PDFs go to a subagent (model haiku) that returns a short summary of 10 lines or fewer.
- Read specific parts first, full text only when needed. For a Kaggle topic, first extract just the title, author, date and the first 600 characters (JavaScript on the page, or get_page_text with max_chars of 800). Read the full text only if the title or excerpt shows a host ruling, a new scoring rule, a result relevant to our noise or variants, or a player whose method we might use. Record the decision in `scripts\kaggle_seen_topics.txt`.
- For files, read by line range or search (grep) for the needed field before opening the whole file.
- Keep state in files, not chat: `memory/` notes, `scripts/results.md`, `scripts/kaggle_seen_topics.txt`, the submission log. Update them at each wake, before the context grows large.
- Check get_usage at each wake. If context is above 50%, save the state to memory first, then continue with a short summary.

## Revisit cadence (2026-11-18)
- Claude stays awake through a background `sleep` that ends every 3 hours (and the 07:50 daily wake). On each wake: (1) reopen the competition discussion (newest) and leaderboard in the browser pane; (2) compare topic titles with `scripts\kaggle_seen_topics.txt` and report new topics, host rulings and new players; (3) check submission scores and the day's schedule; (4) update the seen-topics file and re-arm the next sleep.
- Read-only on the Kaggle channel (no posts, replies, votes or edits). Surface host rulings to the user immediately.

## Monitoring and handover (2026-11-18)
- The Windows tasks keep running unchanged: `gemma4-check-replicate-3h` (3-hourly log), and the one-shot `gemma4-submit-auto-<date>` tasks (07:10 Bangkok), which run `scripts\submit_auto_<date>.ps1`. Keep them.
- The daily decision and housekeeping that `autopilot.py` did is now Claude's, done at each 07:50 wake: (1) read Kaggle scores and the verdict; (2) build the PDF for each new submission with `scripts\build_agent_pdf.py` and send it; (3) update `scripts\results.md`; (4) decide the next challenger and register tomorrow's `gemma4-submit-auto-<date>` task (copy the format of the latest `submit_auto_*.ps1`); (5) commit and push the explicit paths.
- Never leave a day without a registered submission. Check at each wake that tomorrow's task exists before sleeping again.
- `autopilot.py` and its `gemma4-autopilot` task are retired; do not recreate them.
- Do not hold the log open with `tail -F`; it blocks the scheduled write. Poll with `tail -n1` instead.

## Autonomous loop (authorized 2026-11-17)
- Loop: each morning after the 07:10 UTC-day submission window, check Kaggle scores and the submission log, read the verdict, report, send the new submission PDF, stage the next challenger (large changes authorized), scan the discussion and leaderboards, update memory.
- Stop condition: our score is above the top-1 of the small-model board (host notebook ryanholbrook/gemma-4-developer-agent-small-model-leaderboard; `kaggle kernels output ... -p <dir>`; top-1 was 0.12 on 2026-11-17, so we need 0.13 or more on repeated runs, judged by pooled mean). When reached: pause the loop. A later instruction opens phase two, beating the total board (all model sizes; top 0.29 on 2026-11-17).
- Model assignment for workflow agents (set `model` per agent() call): haiku-5.5 for mechanical work (score checks, log reads, PDF and zip builds, leaderboard scans, YAML and package validation); sonnet-5.5 for judgement (designing and writing variants, adversarial review, interpreting bootstrap results, drafting posts for the user). Do the small steps inline.
- Still unchanged: one submission per UTC day, push only to own repos without force, no tokens.

## Usage check and autoresume
- At each daily wake, call get_usage first. If the 5-hour window is above 85% or the weekly window above 90%, do only the essentials (score check, PDF, one-line report), skip workflows, and say so. If a limit is hit, sleep until the window's resetsAt and then resume the loop at that step.
- Autoresume: every wake ends by starting the next background `sleep` until 07:50 Bangkok. If a session ends or a wake is missed, read the submission log and the newest submissions, then catch up (missing PDFs, memory, challenger staging).
