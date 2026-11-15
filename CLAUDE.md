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
