# Experiment ledger (open; none closed by a single run)
Rule (owner, 2026-11-28): no method is closed from one run. Compare experiments with Holm correction and pooled estimates, then select promising candidates for each submission.

| experiment | design | pooled resolves vs v18 | Holm p | status |
|---|---|---|---|---|
| v25 | neighbour filter | 6 vs 10 of 24 | 0.625 | ongoing (negative point estimate) |
| v26 | per-call output budget 4096 | 7 vs 8 of 24 | 1.000 | ongoing |
| v27 | search budget and diff reread | 8 vs 8 of 24 | 1.000 | ongoing |
| v28 | three-stage localise, plan, edit | 9 vs 8 of 24 | 1.000 | ongoing (promising, not significant) |
| v30 | 40-call budget line | 8 vs 7 of 24 | 1.000 | ongoing (promising, not significant; queued for submission) |
| v29 | 31B phase-paced repair | 10 vs 5 of 24 (31B baseline) | 0.375 | ongoing (largest effect, not significant; only 31B candidate) |
| v24, v19 to v23 | earlier prompt and budget variants | earlier runs without repeats | - | ongoing, low priority |
| LoRA (13 records) | adapter pipeline test | not evaluated for effect | - | ongoing, gated at 100 verified records |

Pooled across the six paired experiments (E4B and 31B mixed, each against its own v18): mean difference +0.014 (bootstrap 95% CI -0.076 to +0.104). No experiment survives Holm correction. Pool 31B and E4B separately once v29 has a replicate.
Selected for submission (pooled, unconfirmed): v30, then v28. Both are provisional.
experiment | cand | n | cand | base | cand-base | discordant b/c | p (McNemar) | Holm p
results_rep | v25 | 24 | 6 | 10 | -0.167 | 0/4 | 0.125 | 0.625
results_v26 | v26 | 24 | 7 | 8 | -0.042 | 0/1 | 1.000 | 1.000
results_v27 | v27 | 24 | 8 | 8 | +0.000 | 0/0 | 1.000 | 1.000
results_v28 | v28 | 24 | 9 | 8 | +0.042 | 2/1 | 1.000 | 1.000
results_v30 | v30 | 24 | 8 | 7 | +0.042 | 1/0 | 1.000 | 1.000
pooled mean difference across 5 experiments: -0.025 (bootstrap 95% CI over experiments [-0.100, +0.033])
