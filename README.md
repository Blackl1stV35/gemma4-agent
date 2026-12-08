# Gemma 4 Developer Agent Competition: close-out log

Closed 2026-12-02 23:59 UTC. This log records the final state of the work, what this repository holds, and the close-out actions taken on 2026-12-08.

## Final results

| Track | Submission | Public | Private | Notes |
|---|---|---|---|---|
| Main | 31B v29 (ref 59121814) | 0.15 | 0.12 | Selected final |
| Main | 31B v18 (ref 58999099) | 0.10 | 0.12 | Not selected |
| Main | E4B v6 (ref 58145580) | 0.10 | 0.05 | Selected final, small-model eligible |
| Small model | E4B v28 (ref 59185243) | 0.01 | 0.03 | Not selected |
| Small model | Top private score | | 0.0862 | Tied across 16 teams |

Paper track: results not posted as of the last visible organizer activity. Follow-up is handled directly by the owner.

## What this repository holds

- `scripts/`: experiment and submission scripts, logs, `results.md` (chronological results and decisions), `experiments_ledger.md`, `multiplicity_report.md`, `approvals_log.csv`, `cleanup_log.csv`.
- `submission_v*/` and `upload_*/`: agent packages as folders, plus the zip files uploaded to Kaggle (force-added despite the `submission.zip` ignore rule).
- `kaggle_eval/`: evaluation harness, kernel sources (`run_*`), and raw Kaggle outputs (`results_*`).
- `docs/agentic_tools_consensus.md`: community consensus on agentic tools, with links to the posts.
- `CLAUDE.md`: project working rules.

## Close-out actions (2026-12-08)

| Action | Detail |
|---|---|
| Consensus summary committed | `docs/agentic_tools_consensus.md` |
| Submission packages committed | 21 zip files uploaded to Kaggle |
| Merge | Seven remote commits (Nov 18 to 19) merged into `main`; five conflicts resolved by keeping the local side |
| Remote branch deleted | `closeout-2026-12-08` (fully contained in `main`) |
| Downloads | `archive.zip` moved to the Recycle Bin |
| Local copies deleted | Project folder (including `.git` and `paper/`), papers folder, LoRA test outputs, leftover task folders, temporary files |
| Repository visibility | Changed from private to public |

Earlier cleanup entries (2026-11-28) are in `scripts/cleanup_log.csv`.

## Local state

After this close-out, `main` in this repository is the only copy of the project. Model weights and `paper/` data are not stored here; the model weights come from the official Hugging Face release, and `paper/` data was local research material.
