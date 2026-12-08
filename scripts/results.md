| ref | date | description | public |
|---|---|---|---|
| 58486624 | 2026-11-18 00:10 | E4B v12 replicate (autopilot 2026-11-18): challenger replicate run 2 (larger change) |  |
| 58449099 | 2026-11-17 00:10 | E4B v12 (autopilot 2026-11-17): challenger run 1 (larger change) | 0.06 |
| 58406836 | 2026-11-16 00:10 | E4B v6 replicate (autopilot 2026-11-16): ongoing v6 replicate (noise measurement) | 0.08 |
| 58360927 | 2026-11-15 00:10 | E4B v6 replicate (autopilot 2026-11-15): ongoing v6 replicate (noise measurement) | 0.05 |
| 58325382 | 2026-11-14 00:10 | E4B v6 replicate (unchanged, autopilot 2026-11-14): measure noise | 0.05 |
| 58288963 | 2026-11-13 00:10 | E4B v9: v6 without code_analyzer sub-agent (single change from v6) | 0.01 |
| 58254443 | 2026-11-12 00:10 | E4B v8: v6 with main-agent thinking_budget 2048 (single change from v6) | 0.03 |
| 58218601 | 2026-11-11 00:10 | E4B v6 replicate (unchanged) to measure run-to-run noise | 0.06 |
| 58194520 | 2026-11-10 09:01 | E4B v7: v6 plus external notes, prediction-error statement before retry, chunked reads (working-memory and moth-metamorphosis inspired) | 0.05 |
| 58145580 | 2026-11-09 00:30 | E4B v6: no array-arg tool (parser-loop risk), 6 min / 40 call caps, JSON-escape hint, v3 prompt, baseline output budget | 0.10 |
| 58109338 | 2026-11-08 00:30 | E4B v3: text search first, graph neighbors when a symbol is named, bounded outputs, submit_patch alone | 0.01 |
| 58087661 | 2026-11-07 09:42 | E4B baseline v2: prompt aligned to sample, top_p 0.95 | 0.05 |

| variant | scored runs | mean | 95% bootstrap CI | verdict |
|---|---|---|---|---|
| v3 | 1 | 0.010 | 0.010-0.010 | - |
| v6 | 5 | 0.068 | 0.052-0.086 | reference |
| v7 | 1 | 0.050 | 0.050-0.050 | - |
| v8 | 1 | 0.030 | 0.030-0.030 | - |
| v9 | 1 | 0.010 | 0.010-0.010 | - |
| v12 | 1 | 0.060 | 0.060-0.060 | running |

| v12 run 2 (ref 58486624) | 2026-11-18 | challenger replicate run 2 (larger change) | 0.03 |

## Kaggle GPU minieval run5 (2026-11-19)

Kernel kamolpeen/gemma4-minieval version 7. 6 tasks (fastapi_14786, fastapi_14791, rich_3278, rich_4077, requests_6589, requests_7205), 1 episode each per variant. Results in kaggle_eval/results_run5.

| variant | resolved | gold-file hit | submitted | mean tool calls | harness fallback events |
|---|---|---|---|---|---|
| v14 | 3/6 | 4/6 | 6/6 | 9.5 | 0 |
| v4 (v6 prompt) | 3/6 | 5/6 | 4/6 | 11.3 | 2 (timeout, no tool call) |

Resolution: no clear gain. Both variants resolved 3 of 6 tasks. The only per-task resolution difference was requests_6589 (v14 resolved, v4 produced an empty patch). The clear difference is submission reliability: v14 submitted on all 6 tasks and triggered no harness fallbacks, v4 did not submit on 2. Sample is 6 tasks, one episode each, so this is not statistically established.

## Kaggle GPU minieval run6 (2026-11-19, pending)

Kernel version 8 (v14 vs v15 prompt, same 6 tasks) was pushed with a v15 prompt that had three internal contradictions, found by adversarial review. Fixed prompt is in submission_v15 and upload_v15, and kernel version 9 has not been pushed. Treat version 8 results as a test of the flawed v15 prompt, not of the fixed one.

## Kaggle GPU minieval run6 result (2026-11-19, kernel version 9, fixed v15 vs v14)

| variant | resolved | gold-file hit | submitted | mean tool calls | harness events |
|---|---|---|---|---|---|
| v14 | 4/6 | 4/6 | 6/6 | 7.5 | none |
| v15 (fixed) | 3/6 | 5/6 | 5/6 | 13.0 | timeout and fallback patch on rich_3278 |

v15 did not beat v14. The difference is rich_3278 (v14 resolved, v15 timed out after 35 tool calls with a fallback patch) and fastapi_14786 (v15 used 11 calls vs 4). Decision: keep v14 for the 2026-11-20 scheduled submit. Sample is one episode per task, so this is a single-task difference, not an established result.

## Kaggle GPU minieval run7 result (2026-11-19, kernel version 10, v16 vs v14)

v16 = v15 plus C1 (per-file edit failure cap, bounded str.replace fallback), C3 (import-edit guard), C2 (first-edit test check, edited).

| variant | resolved | gold-file hit | submitted | mean tool calls | harness events |
|---|---|---|---|---|---|
| v14 | 3/6 | 5/6 | 6/6 | 11.0 | none |
| v16 | 3/6 | 5/6 | 4/6 | 14.7 | 2 timeouts, 2 fallback patches |

Resolve tie. v16 was less reliable: 2 timeouts and 4/6 submitted. It did not fix the rich_3278 loop (8 calls, but the test fails with 5 passed, so the edit was wrong rather than looping). rich_4077 timed out at 31 calls. Note v14's rich_3278 result differs across runs (0 in run5 and run7, 1 in run6), so single-episode resolves are noisy. Decision: do not adopt v16; keep v14 as the submission candidate.

## Run 8: v14 vs v10 (condensed), 12 tasks, 24 episodes (kernel v11)

| variant | resolved | gold-file hit | patch nonempty | submitted | mean calls | events |
|---|---|---|---|---|---|---|
| v14 | 4/12 | 8 | 11 | 10 | 10.0 | harness_fallback_patch 2, timeout 1, no_tool_call_stop 1 |
| v10 | 4/12 | 10 | 12 | 9 | 13.8 | harness_fallback_patch 3, timeout 1, no_tool_call_stop 2 |

Per repo: fastapi 2/4 both, requests 2/4 both, rich 0/4 both. Identical per-task resolve outcomes.

Decision: no clear advantage for v10 on resolve or reliability. Keep v14 for the Nov 20 submit. v10 is shorter but used more calls per task (13.8 vs 10.0).

## Run 9: v14 vs v17 (v14 + module-name test lookup in step 4), 12 tasks, 24 episodes (kernel v12)

| variant | resolved | gold-file hit | patch nonempty | submitted | mean calls | events |
|---|---|---|---|---|---|---|
| v14 | 4/12 | 9 | 12 | 10 | 12.8 | harness_fallback_patch 2, no_tool_call_stop 1, timeout 1 |
| v17 | 4/12 | 9 | 12 | 11 | 12.2 | harness_fallback_patch 1, timeout 1 |

Per repo: fastapi 1/4 both; rich v14 1/4, v17 0/4; requests v14 2/4, v17 3/4.
Task changes: v17 gained requests_7315 and lost rich_4077.
Rich verification: v17 used the module-name lookup on one rich episode only (rich_3278). The other three rich episodes still hit ModuleNotFoundError 'wrapt', so the locator change was not the bottleneck there. All rich episodes verified=false.

Decision: no clear advantage. Keep v14 for the Nov 20 submit. Next candidate: fix the wrapt environment failure in verification (for example, a PYTHONPATH retry rule), which the rich failures point to.

## Run 10: v14 vs v18 (v14 + PYTHONPATH retry on ModuleNotFoundError), 12 tasks, 24 episodes (kernel v13)

| variant | resolved | gold-file hit | patch nonempty | submitted | mean calls | events |
|---|---|---|---|---|---|---|
| v14 | 3/12 | 8 | 12 | 10 | 12.8 | harness_fallback_patch 2, timeout 2 |
| v18 | 5/12 | 9 | 11 | 11 | 16.7 | harness_fallback_patch 1, max_calls 1 |

Per repo: fastapi v14 1/4, v18 2/4; rich 0/4 both; requests v14 2/4, v18 3/4.
Task changes: v18 gained fastapi_9425 and requests_7315; no losses.
Rich: PYTHONPATH retry used on 2 of 4 rich episodes; wrapt errors still present in 3 of 4. rich_2943_v18 hit max_calls at 50.
Caveat: run9 v14 was 4/12 and run10 v14 was 3/12 on the same tasks, so run-to-run noise is about 1-2 tasks. The 5 vs 3 gap is not significant from one run.

Decision: promising, not proven. Replicate v14 vs v18 (run11) before any submit change.

## Run 11: replicate of run 10, v14 vs v18, 12 tasks, 24 episodes (kernel v14)

| variant | resolved | gold-file hit | patch nonempty | submitted | mean calls | events |
|---|---|---|---|---|---|---|
| v14 | 4/12 | 6 | 11 | 10 | 10.8 | harness_fallback_patch 2, no_tool_call_stop 2, truncated_output 1 |
| v18 | 6/12 | 10 | 11 | 9 | 15.9 | harness_fallback_patch 3, no_tool_call_stop 1, timeout 2 |

Pooled run10+run11: v18 11/24 vs v14 7/24 (+4 episodes, same direction in both runs; not significant, Fisher p about 0.2). v18 gains: fastapi_9425, requests_7315 in both runs; rich_4077 in run 11; lost rich_3278 in run 11. Cost: more calls (15.9 vs 10.8) and more timeouts.

Decision: Nov 20 07:10 submit already ran with v14 (ref 58585484). Nov 21 07:10 Bangkok submit changed to v18 (upload_v18, scripts/submit_auto_2026-11-21.ps1, task gemma4-submit-auto-2026-11-21).

## Run 12: v18 vs v19 (v18 + stop-on-green in step 6), 12 tasks, 24 episodes (kernel v15)

| variant | resolved | gold-file hit | submitted | mean calls | events |
|---|---|---|---|---|---|
| v18 | 4/12 | 7 | 11 | 8.8 | harness_fallback_patch 1, no_tool_call_stop 1 |
| v19 | 3/12 | 7 | 11 | 8.7 | harness_fallback_patch 1, no_tool_call_stop 1 |

No gain from stop-on-green: call counts equal, v19 one resolve lower. v18 pooled over runs 10 to 12: 15/36 (0.42); v14 pooled over runs 8 to 11: 15/48 (0.31).
Decision: keep v18 for the Nov 21 07:10 Bangkok submit. v19 dropped.

## Run 13 (kernel v16): v18 vs v20 (py_compile after each edit), 12 tasks
v18 5/12 (mean calls 18.4), v20 4/12 (14.8). rich: v18 1/4, v20 0/4. v20 had more harness fallbacks (4 vs 2), timeouts (3 vs 2), plus bad_tool_args, truncated_output, no_tool_call_stop once each.
Decision: v20 dropped, no gain. Nov 21 submit stays v18. Pooled v18 20/48 (0.42) vs v14 15/48 (0.31) across runs 10 to 13.

## Run 14 (kernel v17): v18 vs v21 (concept grep + wrapper method + explicit-path test), 12 tasks
v18 4/12 (11.9 calls), v21 4/12 (13.4). Identical per task; rich 0/4 both. Gold-file hit 7 vs 8. Decision: v21 dropped, no gain. Nov 21 submit stays v18. Pooled v18 24/60 (0.40).

## Public scores
2026-11-20 v14 (ref 58585484): 0.03. 2026-11-21 v18 (ref 58641349): submitted 00:10 UTC, pending. Public score is noisy (2 to 3 tasks), so mini-eval pooled counts remain the main signal.

## Run 15 (kernel v18): v18 vs v22 (loop candidate, large step-1 and step-4 changes), 12 tasks
v18 4/12 (11.6 calls), v22 4/12 (12.4). rich 0/4 both. Gold-file hit 8 vs 7. Decision: v22 dropped, no gain. Nov 21 submit stays v18.

## Run 16 (kernel v19, E4B): v18 vs v23 (backslash-edit rule), 12 tasks
v18 4/12 (11.7 calls), v23 4/12 (8.1 calls). Gold-file hit 8 vs 8. Decision: no gain, v23 not kept; v18 stays the submission candidate.

## Run 17 (kernel gemma4-31b-minieval): 31B v18 baseline, 12 tasks x 1 episode
31B v18 5/12 resolved (fastapi 3/4, rich 1/4, requests 1/4). 13.9 mean calls. 9 timeouts and 9 harness fallback patches; only 3 submitted. The 12-minute cap is the main constraint at 31B speed; resolve counts are single-episode and noisy. Next: check whether timeouts are the cap, not the model, before raising it.

## Trace-gen kernel (gemma4-trace-gen) v1: failed on task ids
Kernel v1 ran 31 ids that did not match the kernel's task keys (KeyError), so no episodes ran. Fixed in v2 by using the instance ids directly (fastapi_14361 style). No eval tasks overlap. Re-run pending.

## Run 18 (trace-gen v2, E4B v18, 30 non-eval tasks, 1 episode each)
v18 11/30 resolved (fastapi 2/10, rich 2/10, requests 7/10 est). 14.3 mean calls. 4 harness fallback patches, 2 max_calls, 2 no_tool_call_stop. Verified episodes (11) written to lora/trace_sft.jsonl, no eval-task overlap. Eleven records is too few for a LoRA fit; it is a seed set only.

## Validation design check and corrected measurement (2026-11-21)
Design check, eval harness: sampling is temperature 0.2 (eval_template.py line 178), so repeat episodes of the same task are near-duplicates. Three episodes per task only add independent samples if temperature rises (about 0.7) or seeds vary. The harness currently runs one episode per task per variant, so the 3-episode design is not valid yet. Needs: a repeats setting and a temperature change applied to both variants.
Timeouts: pooled v18 timed out on 14 of 84 episodes (17%), v14 on 4 of 66 (6%). Timeouts are a cap effect, so raw resolve rates understate runs that hit the 12-minute cap.
Corrected measurement (non-timeout episodes only): v18 30/70 = 0.43 (95% CI 0.31 to 0.54); v14 25/62 = 0.40 (0.29 to 0.53); paired across the 12 eval tasks, v18 minus v14 = +0.09. Intervals overlap, so no clear winner.
GPU allowance: 36 episodes per track at up to 25 minutes is about 15 hours per track, which exceeds a single 12-hour Kaggle GPU session. It must be split into chunks, and the weekly GPU quota could not be checked from here.

## Run 19 (gemma4-31b-minieval, 25-minute cap): 31B v18, 12 eval tasks x 1 episode
31B v18 5/12 resolved (fastapi 2/4, rich 1/4, requests 2/4). 15.7 mean calls. 6 timeouts, 7 harness fallback patches, 1 chat error. Timeouts remain on 6 of 12 even at 25 minutes, so the cap still binds for 31B. Same-run E4B comparison not in this kernel. No candidate beats v18 on the same run, so no submission. No trace episodes outside the eval tasks, so lora/trace_sft.jsonl is unchanged.

## Decision 2026-11-22 (autonomous loop): fix the timeout cap, gate LoRA on data size
- Timeouts persisted at 25 minutes (6 of 12 for 31B), so the cap is still binding. Raised 31B per-task cap to 40 minutes (kernel gemma4-31b-minieval version 3). Run 12 episodes, up to about 8 hours, within one Kaggle session.
- LoRA: the seed set has 11 verified records, which is too few to train. Train only once lora/trace_sft.jsonl holds at least 100 verified records outside the 12 eval tasks; until then, grow it from trace-gen runs.

## Public score: v18 (ref 58641349, Nov 21): 0.08. Scored 2026-11-22 01:16 UTC.
Context: v14 0.03 (ref 58585484), v12 0.03 (ref 58531239), v6 0.10 best earlier (ref 58325382). Public score uses about 2 to 3 tasks, so 0.08 vs 0.10 is within noise. No candidate yet beats v18 on the same run, so the next slot stays unused until one does.

## Run 20 (gemma4-31b-minieval v3, 40-minute cap): 31B v18, 11 episodes (one task missing)
31B v18 7/11 resolved (fastapi 3/4, rich 1/3, requests 3/4). 22.7 mean calls. 1 timeout (down from 6 at 25 minutes), 1 harness fallback patch. No same-run E4B comparison, so no submission. Queued same-run E4B v18 at the 40-minute cap (kernel gemma4-e4b40-minieval, same 12 tasks) to test whether 31B beats E4B under equal conditions.

## Run 21 (same-run comparison at 40 minutes): E4B v18 2/12 vs 31B v18 7/11
E4B v18 resolved 2 of 12 (fastapi 1/4, rich 0/4, requests 1/4), 17.3 mean calls. The 31B v18 run resolved 7 of 11 on the same tasks. So 31B beats E4B under equal conditions at 40 minutes.
Caveat: the official harness (submission eval_config.yaml) caps each task at 6 minutes, not 40. The 40-minute result does not reflect the official cap, so no submission is made on it. Re-queued both models at the official 6-minute cap (kernels gemma4-31b-minieval and gemma4-e4b40-minieval, version latest) for a valid same-run comparison.
Also: agent.yaml fixes the model to gemma-4-e4b-it-qat-w4a16-ct, so a 31B entry would need the harness to accept a different model. Unverified.

## Harness check (2026-11-22, competition Data tab, HARNESS_README section 3)
- Permitted in competition submissions (ALLOWED_MODEL_NAMES): gemma-4-31b-it-qat-w4a16-ct, gemma-4-12b-it-qat-w4a16-ct, gemma-4-e4b-it-qat-w4a16-ct, gemma-4-e2b-it-qat-w4a16-ct. 31B is the starter-kit default.
- Rule: one base model per submission, declared in agent.yaml `model:`. A 31B submission means setting `model: gemma-4-31b-it-qat-w4a16-ct`. The rest of the zip stays the same.
- Official scoring runs on 4x L4 GPUs. 31B weights are about 16 to 18 GB, which fits. Official per-task cap is 6 minutes (eval_config.yaml). Our mini-eval runs on T4s, so 6-minute timings are approximate.
- Conclusion: the 31B submission is harness-valid. Remaining gate: same-run win at 6 minutes.

## Run 22 (official 6-minute cap, same 12 tasks): 31B v18 vs E4B v18
31B v18: 3/12 resolved, 11 of 12 timeouts, 10.1 mean calls. E4B v18: 4/12 resolved, 2 timeouts, 10.7 mean calls. 31B does not beat E4B at the official cap; the 31B model is too slow for 6 minutes on this harness. Decision: no 31B submission. E4B v18 stays the baseline; no queued candidate.

## Run 23 (6-minute cap, same 12 tasks): v18 vs v24 (time-budget rule)
v18 4/12 (6.8 mean calls, 0 timeouts). v24 4/12 (11.2 mean calls, 2 timeouts, 4 fallback patches). No gain, and v24 spends more calls. Decision: no-change, no submit queued. v18 stays baseline.
Next candidate: v25 = v18 plus a SpIDER-style neighbour filter (only neighbours whose own code must change), from literature memo.

## Run 24 (6-minute cap, same 12 tasks): v18 vs v25 (SpIDER-style neighbour filter)
v18 4/12 (11.3 mean calls, 2 timeouts). v25 4/12 (6.5 mean calls, 0 timeouts, gold-file hit 9 vs 8). Equal resolves, v25 is cheaper and faster per episode. Decision: no-change under the win rule (must beat v18 on resolves), no submit queued. Keep v25 as a cost-efficient candidate for later combination.
Plateau note: prompt-only candidates (v19 to v25) have held at 4/12 for the 6-minute and 40-minute runs. Rich stays 0/4 for all variants. Next lever needs something beyond prompt wording.

## Run 25 (repeat check, temperature 0.6, 2 repeats x 12 tasks, 6-minute cap): v18 vs v25
Per-repeat resolves: v18 6/12 and 4/12 (pooled 10/24 = 0.42). v25 3/12 and 3/12 (pooled 6/24 = 0.25). v18 is ahead, and the repeat spreads do not show v25 winning. Decision: no-change, no submit queued.
Note: analyze.py counts only the first episode per task (v18 4/12, v25 3/12), so use the pooled figures above.

## Lever beyond prompt wording (2026-11-22): grow verified trace data for LoRA
Queued gemma4-trace-gen v3: 40 new non-eval tasks (no overlap with the 12 eval tasks or the 30 earlier trace tasks), E4B v18, 6-minute cap. Verified episodes from it go to lora/trace_sft.jsonl. Gate stays at 100 verified records before any LoRA training. Current count: 11.

## Run 26 (trace-gen v3, 40 new non-eval tasks, E4B v18, 6-minute cap)
Resolved 2 of 40 (5%). 18.0 mean calls, 2 timeouts, 9 fallback patches, 5 max_calls. Appended 2 verified episodes (cap 2 per task) to lora/trace_sft.jsonl, now 13 records against the 100 gate.
At a 5% verified rate, reaching 100 needs about 1,500 more episodes (roughly 40 runs of 6 hours each). The LoRA route is not practical on this budget. Decision: stop growing trace data; LoRA training stays off unless the verified rate rises.

## Candidate v26 (non-prompt lever): per-call output budget 4096 tokens (was 16384), same v18 prompt
The eval harness does not expose thinking settings, so the agent.yaml thinking_budget cannot be tested here. The per-call max_tokens is testable, and a smaller budget should cut slow generations under the 6-minute cap.
Queued gemma4-v26-minieval: v18 vs v26, temperature 0.6, two repeats per task, 6-minute cap. Queue a submission only if v26 beats v18 with a non-overlapping repeat spread.

## Run 27 (repeat test, temperature 0.6, 2 repeats x 12 tasks, 6-minute cap): v18 vs v26 (output budget 4096)
v18 pooled 8/24 (repeat1 4/12, repeat2 4/12), 10.8 mean calls. v26 pooled 7/24 (repeat1 3/12, repeat2 4/12), 10.1 mean calls. v26 is marginally cheaper but not better, and the spreads overlap. Decision: no-change, no submit queued.

## Decision (2026-11-23): candidate generation paused at plateau
Tested levers, all tied or worse than v18 at the 6-minute cap: prompt variants v19 to v25, per-call output budget (v26), neighbour filter (v25), time-budget rule (v24), 40-minute and 25-minute caps for 31B and E4B. Trace data (LoRA) is at 13 of 100 records and not reachable at a 5% verified rate.
Remaining untested levers either cannot be measured in this harness (thinking budget) or need the official hardware (31B timing). Paused: no new candidate until a new lever exists. Daily watch continues; any qualifying candidate still goes through the same win rule.

## Expansion (2026-11-23): testing research-paper harness ideas
Paper ideas in the memo split into two groups. Prompt-level ideas can be tested here. Tool-level ideas (RepoGraph ego-graph tool, SpIDER graph tool) need harness changes that the competition does not allow, so they are not testable here.
Testing now: v27 = v18 plus a fixed search budget with a stop rule (CoSIL-style budgeted loop) and a pre-submit diff reread (reflect step). Repeat test vs v18, temperature 0.6, two repeats, 6-minute cap (gemma4-v27-minieval).

## Scrutiny gate added (2026-11-23): scripts/scrutiny.py
Every queued submission must pass the scrutiny gate first: same task set, eval tasks only, equal repeats, candidate pooled above baseline, and non-overlapping 95% bootstrap intervals. Check on the v26 run: validity checks pass, win checks fail (7/24 vs 8/24), so v26 is correctly blocked. Heartbeats run this gate before writing any submit queue.

## Run 28 (repeat test, temperature 0.6, 2 repeats x 12 tasks, 6-minute cap): v18 vs v27 (search budget and diff reread)
v18 pooled 8/24 (0.33), 9.7 mean calls. v27 pooled 8/24 (0.33), 10.4 mean calls. Identical resolves, overlapping intervals. Scrutiny gate: FAIL (win checks). Decision: no-change, no submit queued.

## LoRA pipeline test (2026-11-23): train and save verified, adapter effect not yet verified
Kaggle kernel gemma4-lora-train (version 6, COMPLETE): PEFT LoRA r=8 on language-model q_proj and v_proj of google/gemma-4-E4B-it, gradient checkpointing, 13 verified records, 2 epochs. Mean loss 2.82 to 2.17. Adapter saved (adapter_model.safetensors, adapter_config.json).
Not yet verified: the adapter's effect on resolves. The harness serves GGUF through llama-server, so the adapter must be converted and evaluated on the 12 eval tasks against v18 at the same cap before any claim. 13 records cannot produce a meaningful gain; this run only proves the pipeline.
Earlier failures fixed in order: missing model mount (switched to HF snapshot), ClippableLinear targets (restricted to language-model attention), torchao incompatibility (uninstalled in kernel), CUDA OOM (gradient checkpointing, 512 tokens).

## Run 29 (LoRA adapter, 13-record pipeline test, E4B, 6-minute cap, 12 eval tasks, temperature 0.2): adapter vs v18 baseline
Adapter converted to GGUF with convert_lora_to_gguf.py and served with llama-server --lora. Result: 4/12 resolved, 10.5 mean calls, 2 timeouts. Baseline E4B v18 at the same cap was 4/12 (run 22), so no change. 13 training records cannot produce a gain; this confirms the path runs end to end. Decision: adapter not kept; no submission.

## Official 31B test submission (2026-11-24 01:08 UTC): ref 58803805, PENDING
Package: submission_v18 prompt with agent.yaml model gemma-4-31b-it-qat-w4a16-ct (upload_v31b.zip). Submitted directly to today's slot after the owner approved the test. Note: the submit message text was a draft ("E4B? no: ..."); the public description is unclear, so do not rely on it for ranking. Score pending; compare with v18 (0.08) when it posts.

## Independent design, two tracks (2026-11-24)
Specs saved in scripts/designs/: design_e4b_track.md (Haiku, fixed two-pass localise then plan-then-edit) and design_31b_track.md (Fable, the one allowed Fable pass; anytime controller). Each track is judged against its own baseline (E4B v18 for E4B, 31B v18 for 31B). No code built, nothing run, nothing submitted. Next step per track is a harness check of the enforcement assumption (31B) and a same-run test (E4B).

## Two-track build and review (2026-11-24)
Built prompt-only candidates: submission_v28 (E4B, three-stage localise-plan-edit with hard budgets) and submission_v29 (31B, phase-paced repair; agent.yaml model set to gemma-4-31b-it-qat-w4a16-ct). Review found structure and submit-before-edit issues; v28 fixed (submit only after an edit). v29's six-step check was a reviewer artefact (its procedure has five phases); accepted after the model field fix.
Eval kernels generated (E4B v18 vs v28; 31B v18 vs v29; two repeats, temperature 0.6, 6-minute cap) but NOT pushed: Kaggle weekly GPU quota of 30 hours is reached. Resume when the quota resets. Do not bypass the quota.

## 31B official test (ref 58803805): status COMPLETE, public score not shown (2026-11-25)
Row shows SubmissionStatus.COMPLETE with no publicScore value. The v18 and v14 rows show numeric scores in the same field, so this one is unscored or not yet published. No comparison with v18 (0.08) is possible yet. Next heartbeat re-reads the score field and logs it when it appears.

## Community revisit and deadlines (2026-11-25)
Deadlines: agent track 2026-12-02 23:59 UTC; paper track closed 2026-11-12 23:59 UTC.
Community: discussion topic 761004 reports byte-identical resubmissions scoring 0.00 with status COMPLETE and no error (a 31B zip whose stored archive shrank from about 91 KB to 3 KB, suggesting empty patches). Topic 760830 reports a vLLM gemma4 tool-parser stall. Relevance: the 31B test (ref 58803805) shows COMPLETE with a blank score, which may be the same silent failure. Verify before reading any result as a 31B score. The pinned queue-delay and "Kaggle Error" threads are also open.
Action: none posted. Read-only revisit.

## TPU environment check (kernel gemma4-tpu-check, COMPLETE, 2026-11-26)
Image: torch 2.8.0 with torch_xla 2.8.0 (8 XLA devices: xla:0 to xla:7), jax 0.11.0 with TPU devices, transformers 5.12.1. No llama.cpp. vLLM not found in the image listing.
Implication: the current llama-server eval cannot run on TPU. A TPU eval would need a transformers plus torch_xla generation server or a JAX port, which is a new build with unverified speed.

## Leaderboard status (2026-11-27, read from the Kaggle leaderboard page)
Top score on the board: 0.24 (rank 1 Yike Xu; ranks 1 to 8 all 0.24). Our team (kamolpeen) rank 5498 of about 6300, best score 0.10 (v6).
The 31B official test (ref 58803805) is marked "Your latest submission failed to score" on the leaderboard. The blank publicScore was a failure, not a pending score. v18 (0.08) remains our best recent scored entry, and the 31B result is not valid. Silent-failure threads in the community match this case.

## Root cause of the 31B failure (2026-11-27): single-model rule violated
The 31B package (upload_v31b) declared two base models: agent.yaml gemma-4-31b-it-qat-w4a16-ct, but sub_agents/code_analyzer.yaml still gemma-4-e4b-it-qat-w4a16-ct. validate_submission.py reports "model rule violated: {e4b, 31b}". Ref 58803805 failed to score for this reason. Fixed: sub-agent model set to 31B; validator now OK (single model gemma-4-31b-it-qat-w4a16-ct).
Re-submitted as ref 58999099 (2026-11-27, PENDING), message "31B v18 official test, fixed single-model rule". This is the official 31B test the owner approved. Judge it against the 31B baseline on the official score, and log the result when it posts.
Also: validate_submission.py on submission_v18 returns OK (single E4B model). The validator must run on the folder, not the zip.

## Discussion revisit (2026-11-27, read only)
Pinned "Update on Kaggle Error Submissions & Queue Delays" (topic 747519): long queues on L4s; submissions that waited over 15 hours were marked "Kaggle Error" even when they ran. Fix: longer queue allowance; affected submissions are being rescored automatically. Relevant to our blank 31B scores (ref 58803805 was a validator failure, not queue).
Open threads: submissions stuck in Scoring or Notebook Running for over 24 hours; repeated Notebook Timeout errors. Relevant to the 31B 6-minute cap. Nothing posted.

## GPU quota reset (2026-11-28 01:48 UTC): v28 and v29 evals pushed
The Kaggle quota page shows GPU 30h available of 30h. Pushed kaggle_eval/run_e4b_v28 (kernel gemma4-e4b-v28: E4B v18 vs v28, two repeats, temperature 0.6, 6-minute cap) and kaggle_eval/run_31b_v29 (kernel gemma4-31b-v29: 31B v18 vs v29, same settings). Both run on GPU. Scrutiny gate applies to each before any queue: python scripts/scrutiny.py <results> <candidate> <baseline>.

## Top leaderboard and writeups survey (2026-11-28, read only, nothing downloaded or run)
Leaderboard: about 20 teams tie at 0.24 (rank 1 Yike Xu; MUHAMMED IDRIS BIN YACOOB at 0.24, rank 2); 0.22 for the next group. We are at 0.10 best, 0.08 latest.
Public notebooks at 0.22: "LB 0.22 | 3 tweaks, 40 tool calls, no training" (Mikkel Chávez Petersen) and "Gemma 4 | Budget-Aware Coding Agent v2" (Igor Zharov, 853 votes). Both are prompt and budget changes with no training, at the official 40-call cap.
Our mini-eval used max_calls 50 (make_eval.py), while the official eval_config sets max_tool_calls 40. Our measurements overstate the budget, so the 0.08 vs 0.22 gap may partly come from that. Candidate v30 (40-call budget line in the v18 prompt) is queued as gemma4-v30-40 once a GPU session slot frees (Kaggle allows 2 concurrent GPU sessions; v28 and v29 currently hold both).
Dataset "Gemma 4 agent runs" (MUHAMMED IDRIS BIN YACOOB): practice runs, LoRA logs on TPU, and a notebook on git-history practice tasks. Not downloaded; needs a yes naming the file, source and size.

## Archive analysis (2026-11-28): owner-downloaded gemma4-agent-runs, diagnosed before use
Diagnosis: zip test OK, 129 entries, only md, yaml, json and jsonl files, no executables. Extracted to D:\Temp\claude\archive_check\gemma4-agent-runs (outside the project). SHA-256 e3b392440f516d82e128c02924de59555a828fba4bd3bc95b54aeb335ce61cc9. Logged in scripts/approvals_log.csv.
Findings (their numbers, not ours): leaderboard v24 0.24 (top), v19 0.18, v17 0.17, v30 0.17, v35 0.17, v18 0.15.
On their dev2 set (23 public tasks): v17 13/23, v19 11/23, v18 10/23 (28 calls, 235 s mean), v20 half-budget 10/23 with 20 calls, 184 s and zero empty patches.
Takeaway: fewer calls and no empty patches give the same resolves faster. Empty patches cost resolves (v25 gen1b: 13 empty of 172). Candidate v30 already uses a 40-call budget; add a patch-by-call-N rule next if v30 does not beat v18.

## Run 30 (v28 vs v18, E4B, two repeats x 12 tasks, temperature 0.6, 6-minute cap), 2026-11-28
v18 pooled 8/24 (repeat1 4/12, repeat2 4/12). v28 pooled 9/24 (repeat1 4/12, repeat2 5/12). Scrutiny: PASS on validity and pooled-above, FAIL on non-overlapping 95% intervals (v28 CI [0.17,0.62], v18 [0.08,0.58]). Decision: no queue. v28 is a small, not significant gain.

## Run 31 (v30 vs v18, E4B, two repeats x 12 tasks, temperature 0.6, 40 tool calls, 6-minute cap), 2026-11-28
v18 pooled 7/24 (repeat1 3/12, repeat2 4/12), 13.5 mean calls, 4 timeouts. v30 pooled 8/24 (repeat1 4/12, repeat2 4/12), 8.9 mean calls, 1 timeout. Scrutiny: FAIL on non-overlapping intervals (v30 [0.08,0.58], v18 [0.08,0.54]). Decision: no queue. v30 uses fewer calls and times out less, the resolve gain is not significant.
- 2026-11-28: project CLAUDE.md model setup updated: Haiku 5.5 primary; Sonnet/Opus/Fable per stage; Haiku reviewer (backup: scripts/CLAUDE.md.bak-2026-11-28).
- 2026-11-28: multiplicity analysis (scripts/multiplicity.py) and ledger (scripts/experiments_ledger.md) written; v30 queued in scripts/submit_queue.json, blocked because 58999099 is still pending.

## Run 32 (v29 vs v18, 31B, two repeats x 12 tasks, 6-minute cap), 2026-11-28
v18 (31B) pooled 5/24 (0.21), 10.4 mean calls, 10 timeouts. v29 pooled 10/24 (0.42), 7.8 mean calls, 7 timeouts. Paired McNemar p = 0.062 (5 discordant pairs favouring v29, 0 the other way); Holm across six experiments p = 0.375. Scrutiny: FAIL on overlapping intervals (v29 [0.17,0.67], v18 [0.00,0.42]). Not closed: largest effect in the ledger, not significant. v29 is the only 31B candidate.
Submission state: 58999099 (31B v18 corrected) still PENDING, so v30 (queued) and v29 cannot be submitted yet.
- 2026-11-28: v29 analysed (promising, not significant, Holm 0.375); ledger and multiplicity report updated.

## Deadline note (2026-11-28 07:29 UTC): pending submission blocks new entries
Owner suggested submitting immediately when the PENDING clears, estimating from experiment results. Current state: 58999099 (31B corrected) still PENDING. A direct submit of v30 returns 400 Bad Request while it is pending (retried twice). Kaggle CLI has no cancel. Action: keep v30 queued (scripts/submit_queue.json), submit as soon as 58999099 posts a score or the queue is free. Estimates from experiment runs are not reported as scores; the public score is the only score.

## Kaggle result and v30 submission (2026-11-28, 19:07 UTC)
58999099 (31B v18 official test, sub-agent set to 31B) is COMPLETE with public score 0.10, against 0.08 for E4B v18 (ref 58641349). That is one submission each, so it is not a significance test and no method is closed. 31B v18 is now our best public score.
v30 submitted as ref 59066333 (E4B, 40-call budget, message "E4B v30: pooled-selected candidate, 40-call budget (unconfirmed)"), PENDING at 19:07 UTC. Checks before sending: the zip matches the submission_v30 folder file for file, the only model is gemma-4-e4b-it-qat-w4a16-ct, and validate_submission.py returns OK. Kaggle reports 0 submissions remaining today.
scripts/submit_queue.json deleted. The validator also wrote a stray submission_v30.zip in the project root; it was unused and has been deleted.
v29 (31B) is not considered yet. The routine considers it only when nothing is pending, and 59066333 is pending.

## Kaggle result and 31B v29 submission (2026-11-29, 20:43 UTC)
v30 (ref 59066333) is COMPLETE with public score 0.03, below E4B v18 at 0.08 (ref 58641349). That is one submission, so it does not close v30 or any method. The pooled selection did not transfer to the public board for this candidate, which is worth tracking.
v29 (31B) submitted as ref 59121814, PENDING at 20:43 UTC. The routine's condition held: 58999099 completed, nothing was pending, and the pooled evidence still favours v29 (pooled +0.208, Holm 0.375, scrutiny FAIL, the largest effect in the ledger). Package: upload_v29_31b_pkg/submission.zip, built from submission_v29_31b (a copy of submission_v29 with the sub-agent code_analyzer set to gemma-4-31b-it-qat-w4a16-ct). Validator OK, one model, zip matches the folder.
Caveat: the mini-eval harness uses a 50-call cap (make_eval.py) while the official cap is 40, so v29's mini-eval effect may not carry over exactly. Kaggle reports 0 submissions remaining today.

## 31B v29 public result (2026-12-01, 00:17 UTC)
31B v29 (ref 59121814) is COMPLETE with public score 0.15, the best public score so far. Comparison: 31B v18 (ref 58999099) 0.10, E4B v18 (ref 58641349) 0.08, E4B v30 (ref 59066333) 0.03. Each is a single public submission, so no method is closed and no significance is claimed. Nothing is pending and nothing is queued (scripts/submit_queue.json was deleted on 2026-11-28). Open decision for the Dec 1 slot: replicate v29 on the public board, or hold. Deadline: Dec 2 23:59 UTC.

## Final submissions selected (2026-12-01, via Chrome on the Kaggle Submissions page)
The owner asked to close now. Two final submissions are selected on the Kaggle Submissions page, and the selection was confirmed after a page reload: 31B v29 (ref 59121814, public 0.15) and 31B v18 official test (ref 58999099, public 0.10). This matches the Kaggle default of the best two public scores, and it fixes the choice explicitly. No new file was uploaded and no daily submission was used. The routine is closed: no further submissions are planned unless the owner asks.

## Discussion check and Dec 1 slot (2026-12-01)
One submission slot is left today ("1 submissions remaining today. This resets in a day."). Scoring takes 24 to 30+ hours and only one submission can be pending at a time, so a submission made today will likely score after the Dec 2 23:59 UTC deadline. Kaggle has not answered whether a late-scored submission can be selected as a final entry (topics 763529 and 762916). Pinned staff comment in topic 761004: a faulty GPU since Oct 12 affected about 125 submissions, which were quarantined and will be rerun. Reports of byte-identical resubmissions scoring 0.00 or 0.17 point to silent partial runs (about 3 KB of output). Our two final picks (v29 0.15, 31B v18 0.10) are already scored and do not match that pattern. Other posts: new Gemma 4 models (12B, E4B, E2B) announced, and a $10,000 Small Model Development bonus prize. Recommendation: hold today's slot.

## Small-model prize (2026-12-01)
The $10,000 bonus (topic 751104) goes to the highest-ranking submission that uses Gemma E2B or E4B as the base model. It must be one of the team's two selected final submissions. 12B is not eligible. Models page: gemma-4-12b-it-qat-w4a16-ct has best public 0.03 among 23 users.
Submitted E4B v28 (ref 59185243): pooled-best E4B candidate, package upload_v28_pkg/submission.zip, validator OK, one E4B model, zip matches the folder. PENDING at 02:13 UTC on Dec 1, expected to score in about 24 to 30 hours.
Current final selection is still 31B v29 (ref 59121814, public 0.15) and 31B v18 (ref 58999099, public 0.10), so no E4B or E2B submission is eligible yet. Needed: replace 31B v18 with an E4B entry, either E4B v6 (public 0.10, the best scored E4B) or E4B v28 once it scores. The browser selection change was blocked by the permission system and was not retried. Swapping only removes the second 31B hedge; 31B v29 stays selected.
Deadline risk: E4B v28 may score after Dec 2 23:59 UTC, so the swap decision should be made before the deadline.

## Final selection changed for small-model eligibility (2026-12-01, approved by the owner in chat)
Finals are now 31B v29 (ref 59121814, public 0.15) and E4B v6 (public 0.10, 22 days old). 31B v18 (ref 58999099, public 0.10) was unselected. Verified after a page reload: 31B v29 and E4B v6 checked, 31B v18 unchecked. E4B v28 (ref 59185243) is still pending; if it scores higher publicly before the deadline, it can replace E4B v6 as the E4B final.
Scheduled task gemma4-v28-check runs every 2 hours. It swaps E4B v6 for E4B v28 only if v28's public score is above 0.10, then notifies and disables itself. If a browser action is blocked, it notifies with the manual steps instead. The announcement watch (gemma4-announcement-watch) runs daily at 09:12.

## E4B v28 result (2026-12-02 01:11 UTC)
E4B v28 (ref 59185243) is COMPLETE with public score 0.01, below E4B v6 (0.10). The E4B final stays E4B v6, and the finals are 31B v29 (0.15) and E4B v6 (0.10). The hourly check was stopped. Deadline: 2026-12-02 23:59 UTC, confirmed by the Kaggle listing. The competition has not ended yet.
