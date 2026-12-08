# Literature memo for the Gemma 4 agent team

Date: 2026-11-21. Scope: six papers, each read in full or with stated gaps (see the coverage note). Local PDFs are in D:\gemma4-papers. Nothing here has been reproduced by us. Every number is the papers' own, and none was measured on a 4B model.

## Bottom line

1. For E4B with a fixed tool budget, the best-supported idea is deterministic, compact, capped graph retrieval (parsed with ast or tree-sitter, no LLM tokens), not LLM-built graphs.
2. Small models fail mostly on format, long context and empty output. CoSIL's short-context "reflect and reformat" call and rule-based fallbacks attack exactly that.
3. Learning from verified trajectories (SWE-Gym, AgenticQwen) is the training route, but only rejection-sampling SFT is plausible at our scale. The papers' own gains are at 7B to 32B and above, never at 4B.
4. The 31B model should be used as the strong judge, filter, teacher and task generator, which is the role Claude, Qwen3-235B and Gemini-2.5-Pro play in these papers.

## The six papers in one table

| Paper | What it gives us | Strongest evidence | Weakest point |
|---|---|---|---|
| CoSIL (2503.22424) | Training-free, index-free localizer: file reduction, iterative call-graph search (maxIter 10, 4 tools), pruning, reflective alignment | 7B cut empty-result rate to 1.0% (Lite) and 0.0% (Verified) vs 5-21% for baselines; ablation puts about 20% of function-level loss on removing iterative search, 6-10% on removing reflection | LLM-written call graphs, never measured for accuracy; 7B function Top-1 only 21.3% / 28.2% vs 43.3% / 44.6% at 32B; no 4B |
| RepoGraph (2410.14684) | One tool, search_repograph(term): k-hop ego-graph from a tree-sitter line-level graph | Raised all four host systems on SWE-bench Lite by about 2 to 3 points (Agentless 27.33 to 29.67) | Closed frontier models only; +2 to +3 points is about 6 to 7 issues on 300, single runs; 2-hop flatten (about 10.5k tokens) fell below no-graph baseline (26.00 vs 27.33). Tables were read from page images, so verify numbers against the PDF before quoting. Code repo not read |
| SpIDER (2512.16956) | Fixed-K exchange: seed on dense hits, expand by graph neighbours, swap into the bottom of the list | "contains" expansion at K=10 resolved more than dense retrieval at K=20 (0.681 vs 0.650) using 44% of the tokens (81.5K vs 185.3K) | Gains rely on a strong LLM filter; 7B and 14B filters gave smaller, less consistent gains; pages 16-23 (remaining proofs, filter prompt text) not read |
| SWE-Spot (2601.21649) | Repository-centric training: fix the repo, vary the task (design reports, agentic FIM, replayed PRs, reproduction tests) | 4B student (Qwen3-4B-Instruct-2507) reaches Exec Avg 17.12, with 23% fewer turns and 11.1% fewer tokens than the task-centric model | Needs a fixed target repo and full fine-tuning (LoRA rank 128 fell to 17.23 vs 24.29); about $2,500 teacher spend per repo; 7 Python repos plus a 17-instance JS pilot |
| SWE-Gym (2412.21139) | Rejection-sampling SFT on test-verified trajectories; outcome verifier for best-of-k; constrained scaffolds help small models most | 491 successful trajectories took Qwen2.5-Coder-32B from 3.0 to 15.3 (Lite) and 7.0 to 20.6 (Verified); best-of-16 verifier reached 32.0 on Verified | 7B reached only 10.0 on Lite and its verifier saturated at k=4; needs executable checkers; self-improvement from own rollouts was ineffective |
| AgenticQwen (2604.21590) | Behavior-tree task generation, branch-to-task inversion, adversarial mock user, failure-driven curriculum, consensus filtering | Averages on TAU-2 and BFCL-V4 multi-turn: 8B 47.4 vs vanilla 23.8; 235B teacher 52.0 | GRPO on 8B and above, 235B acts as data writer, simulator and judge; no ablation isolating each flywheel; nothing below 8B; no tool-call-budget study |

## Top 3 ideas to test on E4B (bonus track)

Each is cheap to try, bounded in tool calls, and has a pass/fail test we can run on a few dozen of our own tasks before believing any paper number.

### 1. Compact deterministic retrieval tool with a hard call cap

Sources: RepoGraph, SpIDER.

- Build the structure map in plain code (ast or tree-sitter) at session start. No LLM tokens, no index.
- Expose one tool, for example search_repo(term). Return only 1-hop neighbours as signature plus caller file:line. Do not flatten code bodies. The paper's 1-hop variant is about 2.3k tokens; the 2-hop flatten is about 10.5k and did worse than no graph.
- Neighbours should come from "contains" (same class or file) and 1-hop callers or callees only. SpIDER's "invokes" edges gain more recall but cost about 10x the tokens, so leave them out unless the budget allows.
- Use SpIDER's exchange rule for the result list: keep the fixed top-K, protect the seeds, and swap neighbours in at the bottom. The list never grows.
- Rank neighbours by a rule (same class first, then name overlap with the query), not by an LLM. SpIDER's own analysis says the LLM filter is the bottleneck and suggests issue-aware neighbour ranking.
- Cap calls (suggest 3 to 4 per task). RepoGraph notes the tool is mostly used in the first 15 turns, and repeated calls inflated agent cost.
- Pass test: compare against no-tool on the same tasks, with at least 3 runs each. The published deltas are about 2 to 3 points, so anything smaller than that is noise on a few dozen tasks.

### 2. Fixed-budget search loop with a reflect-and-reformat final call

Source: CoSIL, adapted for a small model.

- Keep CoSIL's shape: a budget of about 10 steps, greedy decoding, a small tool set (class, class member function, file function, exit), a boolean prune check on each snippet, then one fresh short-context call that reranks and reformats the final answer.
- The reflect call is the best fit for E4B. The paper blames long-context format failures for baselines' high empty rates, and removing reflection cost roughly 6-10%.
- Replace every LLM-as-judge or LLM-as-graph-builder step with a rule. CoSIL asks the model to write import and call graphs as text; at 4B that will be unreliable. Use a static parse instead. For pre-selection and start-point choice, add a rule-based fallback and a re-prompt on invalid names (the paper already re-prompts on invalid node names).
- Do not cut the budget below 10 without measuring. CoSIL's own Table V shows Top-1 0.383 at 1 iteration and 0.430 at 10, with a dip in between.
- Pass test: empty-result rate and format-failure rate first (the cheap, large effect), then accuracy.

### 3. Verified-trajectory rejection sampling with state-based checks

Sources: SWE-Gym, AgenticQwen, SWE-Spot (fallback).

- Generate tasks with AgenticQwen's recipe: a happy-path workflow, expanded into state-dependent branches, inverted into (environment state, user request, policy). Add an adversarial user turn and policy-gated refusals. Keep 3 to 5 tools with at most 3 parameters, as the paper's prompts do. The Appendix D prompts are reusable.
- Score by checking final state or which state-changing tools were called, never by judging text. This is cheap and fits a fixed budget.
- Keep a task only if a strong model solves it on the intended branch consistently (consensus filtering). Keep only successful teacher trajectories, and cap easy tasks per instance at 2 (SWE-Gym: 9.7 vs 9.3 at 7B).
- Train E4B with SFT on those trajectories, using a tight scaffold with short context. SWE-Gym found 7B scored 1.0% in a general long-horizon loop vs 7.0% in a constrained workflow (stuck-in-loop was 31-47% for general prompting).
- Do not run GRPO and do not self-play. Self-improvement from the policy's own rollouts did not help in SWE-Gym, and AgenticQwen's RL needs rollout infrastructure and a 235B simulator.
- If the target domain is fixed and known, SWE-Spot's repository-centric mix (design reports, agentic fill-in-the-middle, replayed bugs, test writing) is the matching recipe. It needs full fine-tuning, because LoRA did not reproduce the gain. Check VRAM before promising this.
- Pass test: held-out tasks from different branches than training, run with 3 seeds, compared to the untuned E4B under the same tool budget. All paper gains here are at 7B or larger, so a 4B result is our own experiment.

## What to try on the 31B model (main-prize track)

The 31B is the strong model in this stack. Use it where the papers use Claude Sonnet 4, Gemini-2.5-Pro or Qwen3-235B.

1. Judge and filter. SpIDER's stage-2 filter and CoSIL's pruner and selector steps. SpIDER found an open 30B-A3B model within 0.01 to 0.05 Recall@20 of Claude Sonnet 4, so a 31B is in the range where this works. Test it against the break-even rule: promote a neighbour only if its chance of being edited exceeds that of the item it displaces.
2. Teacher and task generator. Run behavior-tree task generation, branch inversion, adversarial users and consensus filtering with the 31B, and use the output to train or evaluate E4B.
3. Verifier. Train or prompt a YES/NO outcome verifier for best-of-k reranking. Expect log-linear gains but a gap to Pass@k (SWE-Gym: 32.0 vs 42.8 at k=16). Count the extra rollouts against the tool and token budget before using it.
4. LLM-written structure only here. CoSIL's text-built import and call graphs are more plausible at 31B than at 4B, but still unmeasured. Compare against the static parse and keep whichever wins.
5. Short-context final pass. Keep the reflective reformat step. It is cheap at any size.
6. Failure-driven curriculum. After each round, collect the model's failures, have the 31B rewrite them into harder variants, filter by consensus. AgenticQwen's gains flattened after 3 rounds, so plan for about 3.

## What to avoid

- Do not let a 4B model build call graphs or act as the stage-2 filter without first testing it on a few dozen cases. SpIDER's 7B and 14B filters were weaker and less consistent.
- Do not use 2-hop flattened graph context, and do not enable "invokes" expansion by default.
- Do not use SpIDER without a filter or ranker. Promoting every neighbour abandons the fixed K, so the paper's no-filter recall is only an upper bound, not a usable setting.
- Do not rely on LoRA to carry repository or domain knowledge (SWE-Spot: 17.23 vs 24.29 full fine-tuning).
- Do not run GRPO at 4B, and do not expect self-play on its own rollouts to help.
- Do not let tool calls run unbounded. RepoGraph agent costs rose from repeated calls, and best-of-k multiplies cost.
- Do not quote paper numbers as our expected results. None is at 4B. All gains are on Python SWE-style tasks with single runs and small deltas; some have wide intervals (SWE-Gym 10.0 +/- 2.4).
- Do not use LLM judges as the only reward without checking them. AgenticQwen reports no judge-reliability check and its 235B plays writer, simulator and judge. Prefer state checks.
- Do not treat adversarial-user training as proof of prompt-injection resistance. It was only evaluated in simulation.
- Do not assume file-level wins. CoSIL's edge is function-level, Top-5 file level and empty rate. LocAgent had higher file-level Top-1 at 32B.

## Constraints that apply under standing rules

- Training the E4B or running trajectory synthesis may need new packages (tree-sitter and similar). Adding a package is a download and needs a yes that names the file, source and size.
- Teacher API spend (SWE-Spot estimates about $2,500 per repo expert) is money movement and needs a named figure and recipient. Prefer the local 31B as teacher.
- Nothing from this memo has been committed or posted.

## Coverage and caveats

- CoSIL, SWE-Gym, AgenticQwen, SWE-Spot: read in full per the notes (SWE-Gym reference pages 10 and 12 only glanced at).
- RepoGraph: pages 1-12 and 15-23 read; pages 13-14 are references; tables read from images. Verify numbers against the PDF before quoting.
- SpIDER: pages 1-15 and 24-28 read; pages 16-23 (proofs, algorithm listing, filter prompt, class-level extension) not read. The filter prompt text is unchecked.
- In the AgenticQwen notes, some comparison sentences (BFCL Base 56.0 vs 58.5, web search 37.5 vs 34.5) were ambiguous. They are left out of this memo on purpose. Use the averages above and re-check specifics in the PDF.
- CoSIL's baseline numbers come from the authors' own re-runs (3 retries, 15-minute cap), so the comparison is partly against their re-runs.

## PDFs

- D:\gemma4-papers\cosil_2503.22424.pdf
- D:\gemma4-papers\repograph_2410.14684.pdf
- D:\gemma4-papers\2512.16956.pdf
- D:\gemma4-papers\2601.21649.pdf
- D:\gemma4-papers\swe-gym-2412.21139.pdf
- D:\gemma4-papers\agenticqwen_2604.21590.pdf

## Verification pass (2026-11-21, text extracted from the PDFs)

**RepoGraph (2410.14684), numbers checked against the PDF text.**
- Table 2 (SWE-bench Lite, resolve counts): RAG/GPT-4 2.67 to 5.33 (+2.66); Agentless/GPT-4o 27.33 to 29.67 (+2.34); AutoCodeRover/GPT-4 19.00 to 21.33 (+2.33); SWE-agent/GPT-4o 18.33 to 20.33 (+2.00). The memo's "27.33 to 29.67" and "+2 to +3 points" are correct.
- Table 3 (localization, file/function/line): Agentless/GPT-4o file 68.7 to 74.3, function 51.0 to 54.0, line 34.3 to 36.7. The memo's broader claim about localization gains holds.
- Not yet checked: the tree-sitter and 2-hop variant claims (Table 4 and the method section), which are not in this pass.

**SpIDER (2512.16956), Stage-2 LLM filter prompt (Appendix A.5, pages 19 to 20).**
- Zero-shot, no examples. The model gets the GitHub issue, the centre function and the neighbours (code truncated to 1500 characters each).
- Instruction: keep only neighbours whose own code must change; ignore neighbours that are merely related, called by, or similar. Select only functions it is highly confident must be modified.
- Output is a JSON object `{"selected": [ids]}`, and an empty list when unsure.
- The paper says the prompt is deliberately simple and prompt-sensitive, and it notes the filter can be over-restrictive (returns empty when in doubt).
- SpIDER reports a +0.46 pp gain at K=5 and +2.74 pp at K=10 with an agent, and calls the K=5 margin within run-to-run noise.

**Use for E4B:** the filter idea is cheap to try as a prompt-only change: list the one-hop neighbours of the localized function and keep only those that must change. It can't run as a tool inside the fixed harness, so it has to be written into the prompt.
