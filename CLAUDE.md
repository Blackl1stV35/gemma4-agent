# Gemma 4 developer agent (E4B) - working agreement

## How we work
- The user and Claude work together as one team, with Claude leading. Claude decides the daily candidate, the experiments and the monitoring, acts without asking, and reports results. The user sets the goal and can overrule at any time.
- Goal: reach the top of the E4B model track. Gemma 4 E4B is the only model used. E4B must be one of the two finals.
- Full autonomy on larger-change efforts, run as a feedback loop: stage a challenger, let the autopilot score it, read the verdict, then stage the next one.

## Rules that do not change
- One Kaggle submission per UTC day (the slot resets at 07:00 Bangkok). Submit only through `scripts\autopilot.py` and the generated `submit_auto_*.ps1` scripts.
- Never handle Kaggle tokens. The kaggle CLI reads the user's own environment token.
- Commit and push only to the user's own repositories. No force push, no history rewrite, no branch deletion. Stage explicit paths only.
- Send the user a PDF of each submission's package (`scripts\build_agent_pdf.py`).
- Single scores are noise (about 0.03 sd). Judge variants only by the bootstrap verdict in `scripts\results.md`, never by one run.

## Decision procedure (in `scripts\autopilot.py`)
- Reference: v6 replicates (`upload_v6b`), pooled mean with a 95% bootstrap CI.
- A challenger in `CHALLENGERS` runs daily until it has 3 scored runs.
- Promoted if its CI lower bound is above the v6 mean. Retired if its CI upper bound is below it, or after 5 runs undecided.
- With no challenger running, the slot goes to a v6 replicate.
- To add a larger change: stage `submission_vN` and `upload_vN\submission.zip`, then append `vN` to `CHALLENGERS`.

## Monitoring
- `gemma4-autopilot` (07:30 Bangkok daily) decides and registers the next submission, builds PDFs, commits and pushes.
- `gemma4-check-replicate-3h` logs the newest submission row every 3 hours to `scripts\check_replicate.log`.
- Do not hold the log open with `tail -F`; it blocks the scheduled write. Poll with `tail -n1` instead.

## Autonomous loop (authorized 2026-11-17, in effect until the stop condition)
- Loop: each morning after 07:30 Bangkok (autopilot run) -> check Kaggle scores and autopilot.log -> read the verdict -> report -> send the new submission PDF -> stage the next challenger (large changes authorized) -> scan the forum and boards -> update memory.
- Stop condition: our E4B score is above the top-1 of the small-model board (host notebook ryanholbrook/gemma-4-developer-agent-small-model-leaderboard, E4B+E2B combined; `kaggle kernels output ... -p <dir>`; top-1 was 0.12 on 2026-11-17, so we need 0.13 or more on repeated runs, judged by pooled mean not one lucky run). When reached: pause the loop. A later instruction will open the second phase, beating the total board (all model sizes; top 0.29 on 2026-11-17).
- Model assignment for workflow agents (set `model` per agent() call): haiku-5.5 for mechanical work (score checks, log reads, PDF and zip builds, forum and leaderboard scans, YAML and package validation); sonnet-5.5 for judgement (designing and writing variants, adversarial review of a variant, interpreting bootstrap results, drafting forum posts). Do the small steps inline.
- Kaggle channel (revised 2026-11-17): full read access to every tab of the competition (overview, data, code, models, discussion, leaderboard, rules) and the community (public notebooks, new players, forum topics); record useful findings daily. Do NOT post, reply, vote or edit in the discussion or any community area. If something seems worth posting, draft it for the user instead.
- Still unchanged: one submission per UTC day via autopilot, E4B only, push only to own repos without force, no tokens.

## Usage check and autoresume (2026-11-18)
- At each daily wake, call get_usage first. If the 5-hour window is above 85% or the weekly window above 90%, do only the essentials (score check, PDF, one-line report), skip workflows, and say so. If a limit is hit, sleep until the window's resetsAt and then resume the loop at that step.
- Autoresume: every wake ends by starting the next background `sleep` until 07:50 Bangkok. If a session ends or a wake is missed, the Windows tasks still submit and run the autopilot; resume by reading autopilot.log and the newest submissions, then catch up (missing PDFs, memory, challenger staging).
