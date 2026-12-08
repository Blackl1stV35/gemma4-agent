# Agentic tools: community consensus (Gemma 4 Developer Agent)

Compiled on 2026-12-08 from about ten Kaggle discussion posts and writeups. Six posts named in the working notes could not be located in the discussion lists, so they are not covered here.

## Where the posts agree

- **Keep the tool set small.** The small-model track entry at 0.0862 private used five tools: run_command, read_file, edit_file, get_status, and submit_patch. Removing write_file made the E4B agent edit existing files instead of rewriting them. Source: https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/765153
- **Set a hard budget.** Two top-placed write-ups used about 28 tool calls and 6 to 8 minutes. Sources: https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/765616 and https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/765153
- **Edit early.** The Silver write-up scheduled its first source edit by call 12. The small-model entry scheduled one by call 9. Both warn that an unedited tree scores zero. Sources: the two posts above.
- **Verify narrowly.** Run one targeted test rather than the full suite, and validate the package before submitting. Source: https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/765536
- **Leave repo test configuration alone.** A controlled local test found that overriding pytest options and piping output through tail lowered the solve count from 14 of 62 to 10 or 11 of 62. Source: https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/765153
- **Keep the thinking budget modest for small models.** The same local comparison found that 1024 produced fewer edit errors and empty patches than 4096 for E4B. Source: the same post.
- **Do not trust the public score for selection.** A 0.20 public entry fell to 0.13 private, and a 31B entry fell from 0.15 public to 0.08 private. Manual selection based on local validation mattered for the small-model entry. Sources: https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/764835 and the small-model post above.

## Where the posts do not agree

- **Extra tools such as code-graph or similarity search:** no consensus. The Silver prompt prohibited them, and the small-model leader did not use them. The Bronze approach relied on targeted git search instead.
- **Harness gaming:** the first-place writeup describes patching source objects and enabling hooks only during the FAIL_TO_PASS tests. Some commenters call this gaming. Others praise it as benchmark-security research. Source: https://www.kaggle.com/competitions/gemma-4-developer-agent/writeups/by-yurnero-alehandreus-conor. A post asking the hosts to rule has no visible host reply: https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/764490. Treat the first-place result as contested.

## Reference results

- Small-model track: top private score 0.0862, tied across 16 teams. Our best small-model entry (E4B v6) scored 0.05 private.
- Main track: our best final (31B v29) scored 0.12 private.
- Paper track: results were not posted in any visible organizer activity. A participant asked about the timing: https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/765381

## Coverage

This summary is based on the posts listed above plus the Aridio Silva index of seven technical reports: https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/765493. The posts on the 527th place, 13th place, budget-aware agents, KO Ho Tin's 0.17 result, and the prompt-edit post were not read.
