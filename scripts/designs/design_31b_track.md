# 31B (Gemma 4 31B, official 6-minute per-task cap on 4x L4)

Author model: Fable (claude-fable-5-2), the one allowed Fable pass

## Idea
Deadline-anchored anytime repair controller ("31B v19-anytime"). The 31B v18 numbers (5/12 at 25 min, 3/12 at 6 min, 11 timeouts) say the model can solve tasks but the loop does not know the clock exists. The extension turns the agent into an anytime algorithm built from three coupled parts, none of which is a prompt tweak carried over from E4B:

1. Zero-LLM localisation prior, one 31B localisation call. Before the model speaks, a deterministic step (BM25 over the issue text plus identifier/traceback extraction plus one-hop import/call neighbours, scalar-argument tools only) builds a ranked shortlist of about 8 files with the top function spans. 31B is then used once, with a small thinking budget and a short capped output, only to pick up to 3 spans and state a one-line failure hypothesis. This replaces the open-ended exploration turns that consume most of the 6 minutes.

2. Verification-first gate. The second 31B call writes a minimal repro (a failing test or a short script) from the issue and the chosen spans, and the harness runs it. A red repro becomes the stopping oracle. If no red repro exists by a fixed time mark, the controller skips to a direct patch rather than keep trying.

3. Per-task adaptive budget with early stop and a patch floor. A controller outside the model tracks wall-clock time and measured tokens per second for this task and moves through phases with hard time marks (indicative: localise by 0:45, repro by 1:45, first patch submitted by 3:15, refine until 5:00, hard stop at 5:20 leaving a 40 s margin). Rules: (a) the first syntactically valid patch is submitted as soon as it exists, and later patches only replace it if the repro goes green and the previously passing nearby tests stay green; (b) the moment the repro passes, exploration stops and the task ends, returning unused time; (c) if a phase overruns, the controller shrinks the next phase's thinking budget and max output tokens rather than extending the deadline; (d) no-progress detection (same file re-read, same failing edit twice, repro output unchanged after a patch) triggers one fallback to the next-ranked span, then a stop. Every task therefore ends with a patch on file before the cap instead of a timeout with nothing.

## Mechanism
Why it should move the 6-minute score: with 11 of 12 runs timing out, the 6-minute result is dominated by tasks that were cut off before any patch was submitted, or cut off mid-refinement. A timeout scores 0 regardless of how close the work was. The controller converts time from an uncontrolled resource into a scheduled one.

- Time recovered from localisation: retrieval is deterministic and costs seconds, so 31B's slow tokens (it decodes far slower than E4B on the same 4x L4) are spent on one ranking decision over a pre-filtered shortlist, not on 10 to 20 search/read turns. The paper's own finding (lexical search is hard to beat) supports using lexical retrieval as the prior and the large model only as the re-ranker.
- Stopping oracle: a red-then-green repro gives a per-task, objective stop signal, so easy tasks end in 2 to 3 minutes and hard tasks get the remainder of their own 6 minutes. There is no cross-task borrowing, so the official per-task cap and the 12-hour total stay respected.
- Patch floor: submitting the first valid patch early and replacing it only on verified improvement means a timeout can no longer erase a correct or partly correct patch. This targets the 2 tasks that 31B v18 solved at 25 minutes but lost at 6.
- Dynamic budget shaping: thinking budget and max output tokens become functions of remaining time and measured decode speed (for example thinking 4096 before 1:45, 2048 until 3:15, 1024 after), which is a control law, not a fixed setting. The controller logs phase timestamps, tokens per second, repro status and the stop reason for every task, so the result is diagnosable even though Kaggle exposes no per-task logs.

Implementation surface: the eval_config caps stay at the official 6 minutes with a 40-call limit; the phase logic lives in the agent's instruction scaffolding plus a clock tool (scalar args only, to stay clear of the vLLM array-argument parser freeze) that returns elapsed time and the current phase, with hard marks enforced where the harness allows (max_tool_calls, per-call timeout) and prompted otherwise. Tool results are consumed with the JSON double-encoding in mind, since edit failures cost a full 31B turn each.

## Risk
1. Enforcement gap. If the harness gives the agent no reliable wall clock or no hook to force a phase change, the controller degrades to prompted self-pacing, which a model can ignore. Mitigation: verify in the minieval kernel that the clock tool returns real elapsed time and that call and timeout caps cut phases off; if not, encode the marks as call-count budgets (calls are countable even when time is not).
2. Repro cost exceeds its value. Writing and running a repro may cost 60 to 90 s of 31B time, and on tasks with missing test dependencies (about 43% of public tasks fail gold patches locally for that reason) the repro can be red for the wrong reason or never run. A false green stops the task early with a wrong patch. Mitigation: the repro mark is a hard skip, a repro that errors on import is treated as absent, and green only counts if it was red first.
3. Narrow localisation. Committing to 3 spans from one call can miss multi-file fixes that 31B's free exploration found at 25 minutes. The single fallback to the next-ranked span is the only recovery. This would show up as tasks solved by v18 at 25 min but not by v19 at 6 min.
4. Early patch floor can lock in a bad patch if the replacement rule is too strict, or thrash if too loose.
5. Minieval optimism. The Kaggle minieval harness returns raw text while the real scorer double-encodes tool results, so local resolve rates overstate the real ones; only the direction of the v18 versus v19 difference transfers, not the level.
6. Noise. On 12 tasks one task is 8.3 points, and E4B replicates of the same submission have ranged 0.03 to 0.10 on the public board. A single-run gain of one task is not evidence.
7. Cost. Each 12-task 31B run at a 6-minute cap is up to 72 minutes of 4x L4 time per arm; the plan below needs four arms plus repeats, so the GPU quota is the practical limit.
Unverified assumptions in this plan: the phase time marks are estimates, not measurements; 31B tokens per second on the scorer hardware is taken from the v18 timeout pattern rather than measured directly; I did not open the 31B v18 config or logs in this step, so the description of where v18 spends its time is inferred from the 5/12, 3/12 and 11-timeout figures.

## Test plan
Same-run design, 31B only, official 6-minute cap, same kernel session, same llama.cpp/vLLM build, same seed and sampling settings, tasks interleaved (A, B, A, B per task) so GPU warm-up and thermal drift hit both arms equally.

Arms (all 31B):
- A: 31B v18 unchanged (baseline).
- B: v19-anytime full (retrieval prior + repro gate + adaptive budget + patch floor).
- C: v18 + patch floor and deadline marks only (isolates the controller from retrieval).
- D: v18 + retrieval prior and single localisation call only (isolates localisation).
C and D exist so a gain can be attributed, which the bundled E4B v6 change could not be.

Set 1 (development): the existing 12 tasks. Set 2 (repeat): 12 different tasks with no task ID and no repository shared with Set 1, drawn before any v19 result is seen and frozen in a file committed with the run. Phase marks and thresholds are tuned on Set 1 only and then frozen for Set 2.

Metrics per arm: resolved at 6 min (primary), timeouts, tasks ending with a patch on file, median time to first patch, median time to stop, share of tasks with a red-then-green repro, false-green count (repro green but task unresolved), localisation hit rate (gold-patch file in the 3 chosen spans), and the stop reason histogram.

Pre-registered keep criterion (written to the build log before the run):
1. Set 1: B resolves at least 5 of 12 at 6 min (v18's own 25-minute level, a gain of at least 2 tasks over A's same-run result) and timeouts fall from 11 to 4 or fewer.
2. Set 2 (non-overlapping repeat): B beats A by at least 2 resolved tasks again, with frozen settings. A gain on Set 1 that does not repeat on Set 2 is recorded as not kept.
3. No regression guard: B loses at most 1 task that A resolved, across both sets combined.
4. Pooled check over the 24 tasks: paired per-task comparison (McNemar exact, discordant pairs reported); with n=24 this is reported as supporting evidence, not as the decision rule.
Kill criteria: false-green count above 2 of 12, or localisation hit rate below A's implicit rate (files A edited that match gold), or B's median time to first patch above 3:30.

Secondary check for the model-comparison question in the user's request: record the plan text and arm outcomes so the Fable-designed plan can be compared against the Haiku-designed one on the same four metrics (resolved, timeouts, patch-on-file rate, attribution clarity from arms C and D).

Before/after numbers for each arm go in the repository build log (D:\gemma4-agent, scripts/results.md), each change as its own commit. Nothing is submitted to Kaggle from this step; a daily slot is used only if criteria 1 to 3 hold, and the existing per-task caps and the 12-hour total are left as they are.
