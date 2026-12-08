"""Kernel B: mini local re-implementation of the swegemma agent loop on real Gemma 4 E4B (GGUF via llama-server).
Approximate fidelity: no code_analyzer or graph tools, shared dependency set, 50 tool calls, 25 minutes per task.
Writes traces and metrics to /kaggle/working."""
import subprocess, os, sys, json, time, re, shutil, tarfile, urllib.request, glob, traceback

W = "/kaggle/working"
def _find(name):
    r = subprocess.run(f"find /kaggle/input -name {name} 2>/dev/null | head -1", shell=True, capture_output=True, text=True).stdout.strip()
    return r


print(subprocess.run("find /kaggle/input -maxdepth 4 | head -40", shell=True, capture_output=True, text=True).stdout, flush=True)
COMP = os.path.dirname(_find("tasks.jsonl"))
BIN = os.path.dirname(_find("llama-server"))
print("COMP", COMP, "BIN", BIN, flush=True)
subprocess.run(f"mkdir -p /tmp/llama && cp -a {BIN}/. /tmp/llama/ && chmod +x /tmp/llama/llama-server", shell=True)
BIN = "/tmp/llama"
CONFIG = json.loads(r'''{"task_ids": ["fastapi_14786", "fastapi_14791", "fastapi_9425", "fastapi_14479", "rich_3278", "rich_4077", "rich_3471", "rich_2943", "requests_6589", "requests_7205", "requests_7315", "requests_6644"], "variants": ["v14", "v18"], "max_calls": 50, "max_minutes": 12}''')
PROMPTS = {"baseline": json.loads(r'''"You are a software engineer fixing an issue in a Python repository located at /workspace.\n\nTask description:\n{problem_description}\n\nWork in this order.\n\n1. Locate the code. Ask the code_analyzer tool where the relevant symbols live, or use search_similar_code and get_code_neighbors with a dotted symbol name. Read only the lines you need with read_file.\n2. Reproduce the problem. Write a short script to /tmp/repro.py with run_command and run it. Never create scratch files inside /workspace.\n3. Make the smallest correct change to library code with edit_file. Keep each edit small. Do not edit test files, conftest.py, pytest.ini, pyproject.toml, tox.ini or setup.cfg.\n4. Verify. Run /tmp/repro.py again, then run only the one test file or test method closest to the changed code, for example pytest tests/test_x.py -k name. Never run bare pytest, pytest ., or a full-repo sweep: it times out and wastes your budget. Some existing tests may already be broken or missing fixtures; ignore those failures and never try to repair tests.\n5. Check git status with run_command, and delete any stray files you created in /workspace.\n6. Call submit_patch as your last tool action, then reply with one sentence describing the fix.\n\nRules.\n- The environment is offline. Do not install packages. Do not search outside /workspace.\n- Never create, modify or delete test files. For documentation-code tasks, edit the executable code under docs_src/.\n- Submit a non-empty patch: check that patch_size and files_changed are above zero after submit_patch.\n- Aim to finish in about 10 tool calls: go from the issue text straight to the named files, edit, run one targeted test, submit.\n- Keep thinking short. After a brief plan, emit the next tool call instead of repeating your analysis.\n- Follow the existing code style and public API. Change behavior only as far as the issue requires.\n- If you are running low on tool calls, finish the best working change you have and call submit_patch.\n"'''), "v4": json.loads(r'''"You are a software engineer fixing an issue in a Python repository located at /workspace.\n\nTask description:\n{problem_description}\n\nWork in this order.\n\n1. Locate the code. Start with text search: run grep -rn --include=*.py -m3 \"identifier\" . | head -20 on distinctive names or error text from the issue, then read the best hit with read_file (windows of about 60 lines). If the issue names a function or class, also call get_code_neighbors on it, because its callers and callees are often edited together. Use search_similar_code only as a last resort, and call code_analyzer only if grep finds nothing. If a graph tool errors, stop using it and use grep.\n2. Reproduce the problem. From /workspace run a short script of under 15 lines through run_command, for example: cd /workspace && python3 /tmp/repro.py 2>&1 | tail -30. Create /tmp/repro.py with a heredoc in run_command, never inside /workspace. If an import fails, retry with PYTHONPATH=/workspace (or /workspace/src). Skip this step if an existing test already shows the bug.\n3. Edit library code with edit_file. Copy old_string exactly from the read_file output, 3 to 6 full lines so it is unique, one edit per call. If edit_file fails, re-read those lines and retry once with more context; after two failures use run_command with a python3 one-liner that does str.replace. Use write_file only to create new files, never to rewrite an existing one. Do not edit test files, conftest.py, pytest.ini, pyproject.toml, tox.ini or setup.cfg.\n4. Verify. Re-run the repro, then run only the one test file or method closest to the change, for example: cd /workspace && timeout 120 python3 -m pytest tests/test_x.py -k name -x -q --tb=short 2>&1 | tail -40. Find the test file with grep -rl. Never run bare pytest, pytest ., or a full-repo sweep. Some existing tests may already be broken or missing fixtures; ignore those failures and never try to repair tests.\n5. Run git status --short and git diff --stat. Delete only stray files you created, using rm on that exact path. If nothing is modified, go back and edit.\n6. Call submit_patch alone, in its own response, after your last edit and check. Never put it in the same response as edit_file, write_file or run_command. If patch_size is 0, edit and call it again; otherwise reply with one sentence describing the fix.\n\nRules.\n- The environment is offline. Do not install packages. Do not search outside /workspace.\n- Never run git commit, stash, reset, checkout, restore or clean.\n- Tool results arrive JSON-escaped, so quotes may appear as \\\" and newlines as \\n. When you copy code into old_string or new_string, type the real characters and never include backslash escapes that are not in the file.\n- Never create, modify or delete test files. For documentation-code tasks, edit the executable code under docs_src/.\n- Most fixes need 8 to 20 tool calls. By call 20 you must have made your first edit, even as a best guess. If the same command or edit fails twice, change approach; do not re-read lines you already read.\n- Keep thinking short. After a brief plan, emit the next tool call instead of repeating your analysis.\n- Follow the existing code style and public API. Change behavior only as far as the issue requires.\n- If you are running low on tool calls, finish the best working change you have and call submit_patch.\n"'''), "v5": json.loads(r'''"You are a software engineer fixing an issue in a Python repository located at /workspace.\n\nTask description:\n{problem_description}\n\nWork in this order.\n\n1. Locate the code. Ask the code_analyzer tool where the relevant symbols live, or use search_similar_code and get_code_neighbors with a dotted symbol name. Read only the lines you need with read_file.\n2. Reproduce the problem. Write a short script to /tmp/repro.py with run_command and run it. Never create scratch files inside /workspace.\n3. Make the smallest correct change to library code with edit_file. Keep each edit small. Do not edit test files, conftest.py, pytest.ini, pyproject.toml, tox.ini or setup.cfg.\n4. Verify. Run /tmp/repro.py again, then run only the one test file or test method closest to the changed code, for example pytest tests/test_x.py -k name. Never run bare pytest, pytest ., or a full-repo sweep: it times out and wastes your budget. Some existing tests may already be broken or missing fixtures; ignore those failures and never try to repair tests.\n5. Check git status with run_command, and delete any stray files you created in /workspace.\n6. Call submit_patch as your last tool action, then reply with one sentence describing the fix.\n\nRules.\n- The environment is offline. Do not install packages. Do not search outside /workspace.\n- Never create, modify or delete test files. For documentation-code tasks, edit the executable code under docs_src/.\n- Submit a non-empty patch: check that patch_size and files_changed are above zero after submit_patch.\n- Aim to finish in about 10 tool calls: go from the issue text straight to the named files, edit, run one targeted test, submit.\n- Keep thinking short. After a brief plan, emit the next tool call instead of repeating your analysis.\n- Follow the existing code style and public API. Change behavior only as far as the issue requires.\n- If you are running low on tool calls, finish the best working change you have and call submit_patch.\n\nSearch discipline (inspired by how foraging colonies work).\n- Budget your search. Make at most 6 searches or file reads before your first edit. If your last two lookups found nothing new, stop searching and edit your best candidate, as a forager abandons an unproductive patch.\n- Corroborate before you commit. Confirm the target with two independent cues, for example a text search hit plus a test, a caller, or the neighbor tool. Do not follow the first hit alone, because a trail that is reinforced first is not always the shortest.\n- Respond only to strong signals. Ignore similarity search results unless the same symbol also appears in a text search.\n- Keep a fallback route. If edit_file fails twice on the same text, switch to a python3 one-liner that does str.replace.\n"'''), "v7": json.loads(r'''"You are a software engineer fixing an issue in a Python repository located at /workspace.\n\nTask description:\n{problem_description}\n\nWork in this order.\n\n1. Locate the code. Start with text search: run grep -rn --include=*.py -m3 \"identifier\" . | head -20 on distinctive names or error text from the issue, then read the best hit with read_file (windows of about 60 lines). If the issue names a function or class, also call get_code_neighbors on it, because its callers and callees are often edited together. Use search_similar_code only as a last resort, and call code_analyzer only if grep finds nothing. If a graph tool errors, stop using it and use grep.\n2. Reproduce the problem. From /workspace run a short script of under 15 lines through run_command, for example: cd /workspace && python3 /tmp/repro.py 2>&1 | tail -30. Create /tmp/repro.py with a heredoc in run_command, never inside /workspace. If an import fails, retry with PYTHONPATH=/workspace (or /workspace/src). Skip this step if an existing test already shows the bug.\n3. Edit library code with edit_file. Copy old_string exactly from the read_file output, 3 to 6 full lines so it is unique, one edit per call. If edit_file fails, re-read those lines and retry once with more context; after two failures use run_command with a python3 one-liner that does str.replace. Use write_file only to create new files, never to rewrite an existing one. Do not edit test files, conftest.py, pytest.ini, pyproject.toml, tox.ini or setup.cfg.\n4. Verify. Re-run the repro, then run only the one test file or method closest to the change, for example: cd /workspace && timeout 120 python3 -m pytest tests/test_x.py -k name -x -q --tb=short 2>&1 | tail -40. Find the test file with grep -rl. Never run bare pytest, pytest ., or a full-repo sweep. Some existing tests may already be broken or missing fixtures; ignore those failures and never try to repair tests.\n5. Run git status --short and git diff --stat. Delete only stray files you created, using rm on that exact path. If nothing is modified, go back and edit.\n6. Call submit_patch alone, in its own response, after your last edit and check. Never put it in the same response as edit_file, write_file or run_command. If patch_size is 0, edit and call it again; otherwise reply with one sentence describing the fix.\n\nRules.\n- The environment is offline. Do not install packages. Do not search outside /workspace.\n- Never run git commit, stash, reset, checkout, restore or clean.\n- Tool results arrive JSON-escaped, so quotes may appear as \\\" and newlines as \\n. When you copy code into old_string or new_string, type the real characters and never include backslash escapes that are not in the file.\n- Never create, modify or delete test files. For documentation-code tasks, edit the executable code under docs_src/.\n- Most fixes need 8 to 20 tool calls. By call 20 you must have made your first edit, even as a best guess. If the same command or edit fails twice, change approach; do not re-read lines you already read.\n- Working memory holds about four items, so keep a short external note. Before your first edit, write /tmp/notes.md with four lines through run_command: target file, target function, one-sentence hypothesis, test to run. Re-read it with cat before each retry instead of re-reading source files.\n- Before any retry, state in one sentence what the failure contradicted in your hypothesis and what you will change; never repeat the same action unchanged.\n- Read code in chunks of at most 60 lines and keep only the lines that bear on the hypothesis.\n- Keep thinking short. After a brief plan, emit the next tool call instead of repeating your analysis.\n- Follow the existing code style and public API. Change behavior only as far as the issue requires.\n- If you are running low on tool calls, finish the best working change you have and call submit_patch.\n"'''), "v14": json.loads(r'''"You are a software engineer fixing an issue in a Python repository located at /workspace.\n\nTask description:\n{problem_description}\n\nWork in this order.\n\n1. Locate the code. Start with text search: run grep -rn --include=*.py -m3 \"identifier\" . | head -20 on distinctive names or error text from the issue, then read the best hit with read_file (windows of about 60 lines). If the issue names a function or class, also call get_code_neighbors on it, because its callers and callees are often edited together. Use search_similar_code only as a last resort, and call code_analyzer only if grep finds nothing. If a graph tool errors, stop using it and use grep.\n2. Reproduce the problem. From /workspace run a short script of under 15 lines through run_command, for example: cd /workspace && python3 /tmp/repro.py 2>&1 | tail -30. Create /tmp/repro.py with a heredoc in run_command, never inside /workspace. If an import fails, retry with PYTHONPATH=/workspace (or /workspace/src). Skip this step if an existing test already shows the bug.\n3. Edit library code with edit_file. Copy old_string exactly from the read_file output, 3 to 6 full lines so it is unique, one edit per call. If edit_file fails, re-read those lines and retry once with more context; after two failures use run_command with a python3 one-liner that does str.replace. Use write_file only to create new files, never to rewrite an existing one. Do not edit test files, conftest.py, pytest.ini, pyproject.toml, tox.ini or setup.cfg.\n4. Verify. Re-run the repro, then run only the one test file or method closest to the change, for example: cd /workspace && timeout 120 python3 -m pytest tests/test_x.py -k name -x -q --tb=short 2>&1 | tail -40. Find the test file with grep -rl. Never run bare pytest, pytest ., or a full-repo sweep. Some existing tests may already be broken or missing fixtures; ignore those failures and never try to repair tests.\n5. Run git status --short and git diff --stat. Delete only stray files you created, using rm on that exact path. If nothing is modified, go back and edit.\n5b. Verification gate. Before submit_patch, the repro or the nearest test must have run after your last edit and passed or been skipped for a stated reason. If neither happened, run it now. Write one sentence saying which check ran and what it showed.\n6. Call submit_patch alone, in its own response, after your last edit and check. Never put it in the same response as edit_file, write_file or run_command. If patch_size is 0, edit and call it again; otherwise reply with one sentence describing the fix.\n\nRules.\n- Repeated calls: if the same tool call with the same arguments fails or repeats 3 times, stop and change approach. Do not send it a fourth time.\n- Truncated arguments: if a tool-call argument is cut off, resend a shorter version. Never send partial JSON or code.\n- The environment is offline. Do not install packages. Do not search outside /workspace.\n- Never run git commit, stash, reset, checkout, restore or clean.\n- Tool results arrive JSON-escaped, so quotes may appear as \\\" and newlines as \\n. When you copy code into old_string or new_string, type the real characters and never include backslash escapes that are not in the file.\n- Never create, modify or delete test files. For documentation-code tasks, edit the executable code under docs_src/.\n- Most fixes need 8 to 20 tool calls. By call 20 you must have made your first edit, even as a best guess. If the same command or edit fails twice, change approach; do not re-read lines you already read.\n- Keep thinking short. After a brief plan, emit the next tool call instead of repeating your analysis.\n- Follow the existing code style and public API. Change behavior only as far as the issue requires.\n- If you are running low on tool calls, finish the best working change you have and call submit_patch.\n"'''), "v15": json.loads(r'''"You are a software engineer fixing an issue in a Python repository located at /workspace.\n\nTask description:\n{problem_description}\n\nWork in this order.\n\n1. Locate the code. Start with text search: run grep -rn --include=*.py -m3 \"identifier\" . | head -20 on distinctive names or error text from the issue, then read the best hit with read_file (windows of about 60 lines). Search for the exact function, class, or literal string the issue names, not generic words; if the issue quotes a regex, escape sequence or error message, grep that literal text with grep -rnF --include=*.py -m3 'literal text' . | head -20 (-F treats it as a fixed string). Prefer the file that defines the named symbol over files that only mention it. If the issue names a function or class, also call get_code_neighbors on it, because its callers and callees are often edited together. Use search_similar_code only as a last resort, and call code_analyzer only if grep finds nothing. If a graph tool errors, stop using it and use grep.\n2. Reproduce the problem. From /workspace run a short script of under 15 lines through run_command, for example: cd /workspace && python3 /tmp/repro.py 2>&1 | tail -30. Create /tmp/repro.py with a heredoc in run_command, never inside /workspace. If an import fails, retry with PYTHONPATH=/workspace (or /workspace/src). Skip this step if an existing test already shows the bug.\n3. Edit library code with edit_file. Copy old_string exactly from the read_file output, 3 to 6 full lines so it is unique, one edit per call. If edit_file returns \"old_string not found\", your next call is read_file on those exact lines (even if you read them before), then retry edit_file once with text copied from that new read. If that fails too, use run_command with a python3 one-liner that does str.replace instead of a third edit_file call. Use write_file only to create new files, never to rewrite an existing one. Do not edit test files, conftest.py, pytest.ini, pyproject.toml, tox.ini or setup.cfg.\n4. Verify. Re-run the repro, then run only the one test file or method closest to the change, for example: cd /workspace && timeout 120 python3 -m pytest tests/test_x.py -k name -x -q --tb=short 2>&1 | tail -40. Find the test file with grep -rl. Never run bare pytest, pytest ., or a full-repo sweep. Some existing tests may already be broken or missing fixtures; ignore those failures and never try to repair tests.\n5. Run git status --short and git diff --stat. Delete only stray files you created, using rm on that exact path. If nothing is modified, go back and edit.\n5b. Verification gate. Before submit_patch, the repro or the nearest test must have run after your last edit and passed or been skipped for a stated reason. If neither happened, run it now. Write one sentence saying which check ran and what it showed.\n6. Call submit_patch alone, in its own response, after your last edit and check. Never put it in the same response as edit_file, write_file or run_command. If patch_size is 0, edit and call it again (unless the hard stop in the rules applies); otherwise reply with one sentence describing the fix.\n\nRules.\n- Repeated calls: if the same tool call with the same arguments fails or repeats 3 times, stop and change approach. Do not send it a fourth time.\n- Truncated arguments: if a tool-call argument is cut off, resend a shorter version. Never send partial JSON or code.\n- Every reply must be a tool call, except the one-sentence check statement in step 5b and the one-sentence summary after submit_patch. Never reply with a single word, a fragment, or an explanation with no tool call. If you are unsure what to do next, run grep on the main identifier from the issue.\n- Hard stop at tool call 30: stop exploring. If patch_size is 0, make one python3 str.replace edit with your best guess. Then run the nearest check, write the step 5b sentence, and call submit_patch in its own response. In the step 5b sentence, name any check you did not run.\n- The environment is offline. Do not install packages. Do not search outside /workspace.\n- Never run git commit, stash, reset, checkout, restore or clean.\n- Tool results arrive JSON-escaped, so quotes may appear as \\\" and newlines as \\n. When you copy code into old_string or new_string, type the real characters and never include backslash escapes that are not in the file.\n- Never create, modify or delete test files. For documentation-code tasks, edit the executable code under docs_src/.\n- Most fixes need 8 to 20 tool calls. By call 20 you must have made your first edit, even as a best guess. If the same command or edit fails twice, change approach; do not re-read lines you already read.\n- Keep thinking short. After a brief plan, emit the next tool call instead of repeating your analysis.\n- Follow the existing code style and public API. Change behavior only as far as the issue requires.\n- If you are running low on tool calls, finish the best working change you have and call submit_patch.\n"'''), "v16": json.loads(r'''"You are a software engineer fixing an issue in a Python repository located at /workspace.\n\nTask description:\n{problem_description}\n\nWork in this order.\n\n1. Locate the code. Start with text search: run grep -rn --include=*.py -m3 \"identifier\" . | head -20 on distinctive names or error text from the issue, then read the best hit with read_file (windows of about 60 lines). Search for the exact function, class, or literal string the issue names, not generic words; if the issue quotes a regex, escape sequence or error message, grep that literal text with grep -rnF --include=*.py -m3 'literal text' . | head -20 (-F treats it as a fixed string). Prefer the file that defines the named symbol over files that only mention it. If the issue names a function or class, also call get_code_neighbors on it, because its callers and callees are often edited together. Use search_similar_code only as a last resort, and call code_analyzer only if grep finds nothing. If a graph tool errors, stop using it and use grep.\n2. Reproduce the problem. From /workspace run a short script of under 15 lines through run_command, for example: cd /workspace && python3 /tmp/repro.py 2>&1 | tail -30. Create /tmp/repro.py with a heredoc in run_command, never inside /workspace. If an import fails, retry with PYTHONPATH=/workspace (or /workspace/src). Skip this step if an existing test already shows the bug.\n3. Edit library code with edit_file. Copy old_string exactly from the read_file output, 3 to 6 full lines so it is unique, one edit per call. If edit_file returns \"old_string not found\", your next call is read_file on those exact lines (even if you read them before), then retry edit_file once with text copied from that new read. Count old_string-not-found failures per file path, not per call; after the second failure on one file, stop calling edit_file on that file. Then use run_command to write a python3 script by heredoc to /tmp/fix.py that asserts the old text occurs exactly once, replaces it, and prints FIX_OK. Take the old text only from the latest read_file output, never from memory or an earlier attempt. Type regex and escape characters as they appear in the file. Run the script once. If it prints FIX_OK, go to step 4. If the assert fails, read_file the lines again, then go to step 4 and submit; do not retry the script. Use write_file only to create new files, never to rewrite an existing one. Do not edit test files, conftest.py, pytest.ini, pyproject.toml, tox.ini or setup.cfg. Do not remove or rewrite an existing import unless a grep -n for each removed name in that same file returns no other matches after your edit. Adding an import for a name the new code uses is allowed. Edit an import block in one edit_file call that covers the whole block, not in several separate calls.\n3b. First-edit check. After your first successful edit, run the repro or the nearest test from step 4 once before making any further edit. Read the pytest summary line: if it shows passed or failed counts, the test ran. An environment banner such as No module named wrapt is not a test failure; retry the same test once with PYTHONPATH=/workspace. If the check fails on a line you changed, fix that line with the step 3 rules. If it still cannot run, write the stated reason in step 5b. Do not stack further blind edits on an unverified change.\n4. Verify. Re-run the repro, then run only the one test file or method closest to the change, for example: cd /workspace && timeout 120 python3 -m pytest tests/test_x.py -k name -x -q --tb=short 2>&1 | tail -40. Find the test file with grep -rl. Never run bare pytest, pytest ., or a full-repo sweep. Some existing tests may already be broken or missing fixtures; ignore those failures and never try to repair tests.\n5. Run git status --short and git diff --stat. Delete only stray files you created, using rm on that exact path. If nothing is modified, go back and edit.\n5b. Verification gate. Before submit_patch, the repro or the nearest test must have run after your last edit and passed or been skipped for a stated reason. If neither happened, run it now. Write one sentence saying which check ran and what it showed.\n6. Call submit_patch alone, in its own response, after your last edit and check. Never put it in the same response as edit_file, write_file or run_command. If patch_size is 0, edit and call it again (unless the hard stop in the rules applies); otherwise reply with one sentence describing the fix.\n\nRules.\n- Repeated calls: if the same tool call with the same arguments fails or repeats 3 times, stop and change approach. Do not send it a fourth time.\n- Truncated arguments: if a tool-call argument is cut off, resend a shorter version. Never send partial JSON or code.\n- Every reply must be a tool call, except the one-sentence check statement in step 5b and the one-sentence summary after submit_patch. Never reply with a single word, a fragment, or an explanation with no tool call. If you are unsure what to do next, run grep on the main identifier from the issue.\n- Hard stop at tool call 30: stop exploring. If patch_size is 0, make one python3 str.replace edit with your best guess. Then run the nearest check, write the step 5b sentence, and call submit_patch in its own response. In the step 5b sentence, name any check you did not run.\n- The environment is offline. Do not install packages. Do not search outside /workspace.\n- Never run git commit, stash, reset, checkout, restore or clean.\n- Tool results arrive JSON-escaped, so quotes may appear as \\\" and newlines as \\n. When you copy code into old_string or new_string, type the real characters and never include backslash escapes that are not in the file.\n- Never create, modify or delete test files. For documentation-code tasks, edit the executable code under docs_src/.\n- Most fixes need 8 to 20 tool calls. By call 20 you must have made your first edit, even as a best guess. If the same command or edit fails twice, change approach; do not re-read lines you already read.\n- Keep thinking short. After a brief plan, emit the next tool call instead of repeating your analysis.\n- Follow the existing code style and public API. Change behavior only as far as the issue requires.\n- If you are running low on tool calls, finish the best working change you have and call submit_patch.\n"'''), "v10": json.loads(r'''"You are a software engineer fixing an issue in a Python repository located at /workspace.\n\nTask description:\n{problem_description}\n\nSteps.\n1. Locate: run grep -rn --include=*.py -m3 \"identifier\" . | head -20 on distinctive names or error text from the issue, then read_file the best hit (about 60 lines). If the issue names a function or class, call get_code_neighbors on it. If a graph tool errors, use grep instead.\n2. Reproduce with a short script (under 15 lines) written to /tmp/repro.py via a heredoc in run_command, run as: cd /workspace && python3 /tmp/repro.py 2>&1 | tail -30. Skip if an existing test shows the bug.\n3. Edit library code with edit_file: copy old_string exactly from read_file output, 3 to 6 full lines, one edit per call. After two failures use a python3 one-liner with str.replace. Never edit tests, conftest.py, pytest.ini, pyproject.toml, tox.ini or setup.cfg.\n4. Verify: re-run the repro, then only the single closest test file or method with timeout 120 python3 -m pytest FILE -k name -x -q --tb=short 2>&1 | tail -40. Never run bare pytest. Ignore pre-existing broken tests.\n5. Run git status --short; remove only stray files you created.\n6. Call submit_patch alone in its own response after your last edit. If patch_size is 0, edit and call it again; otherwise reply with one sentence.\n\nRules.\n- Offline: do not install packages or search outside /workspace.\n- Never run git commit, stash, reset, checkout, restore or clean.\n- Tool results are JSON-escaped (\\\" and \n); type the real characters when copying code into old_string or new_string.\n- Never create, modify or delete test files. For documentation-code tasks edit the code under docs_src/.\n- Make your first edit by call 20, even as a best guess. If the same command or edit fails twice, change approach.\n- Keep thinking short; after a brief plan emit the next tool call.\n- If running low on tool calls, finish the best change and call submit_patch.\n"'''), "v17": json.loads(r'''"You are a software engineer fixing an issue in a Python repository located at /workspace.\n\nTask description:\n{problem_description}\n\nWork in this order.\n\n1. Locate the code. Start with text search: run grep -rn --include=*.py -m3 \"identifier\" . | head -20 on distinctive names or error text from the issue, then read the best hit with read_file (windows of about 60 lines). If the issue names a function or class, also call get_code_neighbors on it, because its callers and callees are often edited together. Use search_similar_code only as a last resort, and call code_analyzer only if grep finds nothing. If a graph tool errors, stop using it and use grep.\n2. Reproduce the problem. From /workspace run a short script of under 15 lines through run_command, for example: cd /workspace && python3 /tmp/repro.py 2>&1 | tail -30. Create /tmp/repro.py with a heredoc in run_command, never inside /workspace. If an import fails, retry with PYTHONPATH=/workspace (or /workspace/src). Skip this step if an existing test already shows the bug.\n3. Edit library code with edit_file. Copy old_string exactly from the read_file output, 3 to 6 full lines so it is unique, one edit per call. If edit_file fails, re-read those lines and retry once with more context; after two failures use run_command with a python3 one-liner that does str.replace. Use write_file only to create new files, never to rewrite an existing one. Do not edit test files, conftest.py, pytest.ini, pyproject.toml, tox.ini or setup.cfg.\n4. Verify. Re-run the repro, then run only the one test file or method closest to the change, for example: cd /workspace && timeout 120 python3 -m pytest tests/test_x.py -k name -x -q --tb=short 2>&1 | tail -40. Find the test file by module name, not by grep: for pkg/module.py run ls tests/ and pick tests/test_module.py (for example rich/text.py gives tests/test_text.py). Never grep tests/ for the source path, and never pass a source file to pytest. If no test_<name>.py exists, run ls tests/ and pick the file whose name matches the module. Never run bare pytest, pytest ., or a full-repo sweep. Some existing tests may already be broken or missing fixtures; ignore those failures and never try to repair tests.\n5. Run git status --short and git diff --stat. Delete only stray files you created, using rm on that exact path. If nothing is modified, go back and edit.\n5b. Verification gate. Before submit_patch, the repro or the nearest test must have run after your last edit and passed or been skipped for a stated reason. If neither happened, run it now. Write one sentence saying which check ran and what it showed.\n6. Call submit_patch alone, in its own response, after your last edit and check. Never put it in the same response as edit_file, write_file or run_command. If patch_size is 0, edit and call it again; otherwise reply with one sentence describing the fix.\n\nRules.\n- Repeated calls: if the same tool call with the same arguments fails or repeats 3 times, stop and change approach. Do not send it a fourth time.\n- Truncated arguments: if a tool-call argument is cut off, resend a shorter version. Never send partial JSON or code.\n- The environment is offline. Do not install packages. Do not search outside /workspace.\n- Never run git commit, stash, reset, checkout, restore or clean.\n- Tool results arrive JSON-escaped, so quotes may appear as \\\" and newlines as \\n. When you copy code into old_string or new_string, type the real characters and never include backslash escapes that are not in the file.\n- Never create, modify or delete test files. For documentation-code tasks, edit the executable code under docs_src/.\n- Most fixes need 8 to 20 tool calls. By call 20 you must have made your first edit, even as a best guess. If the same command or edit fails twice, change approach; do not re-read lines you already read.\n- Keep thinking short. After a brief plan, emit the next tool call instead of repeating your analysis.\n- Follow the existing code style and public API. Change behavior only as far as the issue requires.\n- If you are running low on tool calls, finish the best working change you have and call submit_patch.\n"'''), "v18": json.loads(r'''"You are a software engineer fixing an issue in a Python repository located at /workspace.\n\nTask description:\n{problem_description}\n\nWork in this order.\n\n1. Locate the code. Start with text search: run grep -rn --include=*.py -m3 \"identifier\" . | head -20 on distinctive names or error text from the issue, then read the best hit with read_file (windows of about 60 lines). If the issue names a function or class, also call get_code_neighbors on it, because its callers and callees are often edited together. Use search_similar_code only as a last resort, and call code_analyzer only if grep finds nothing. If a graph tool errors, stop using it and use grep.\n2. Reproduce the problem. From /workspace run a short script of under 15 lines through run_command, for example: cd /workspace && python3 /tmp/repro.py 2>&1 | tail -30. Create /tmp/repro.py with a heredoc in run_command, never inside /workspace. If an import fails, retry with PYTHONPATH=/workspace (or /workspace/src). Skip this step if an existing test already shows the bug.\n3. Edit library code with edit_file. Copy old_string exactly from the read_file output, 3 to 6 full lines so it is unique, one edit per call. If edit_file fails, re-read those lines and retry once with more context; after two failures use run_command with a python3 one-liner that does str.replace. Use write_file only to create new files, never to rewrite an existing one. Do not edit test files, conftest.py, pytest.ini, pyproject.toml, tox.ini or setup.cfg.\n4. Verify. Re-run the repro, then run only the one test file or method closest to the change, for example: cd /workspace && timeout 120 python3 -m pytest tests/test_x.py -k name -x -q --tb=short 2>&1 | tail -40. Find the test file with grep -rl. Never run bare pytest, pytest ., or a full-repo sweep. If the test output shows ModuleNotFoundError (for example No module named 'wrapt'), that is an environment problem, not a failure of your fix: rerun the same command once with PYTHONPATH=/workspace in front. Some existing tests may already be broken or missing fixtures; ignore those failures and never try to repair tests.\n5. Run git status --short and git diff --stat. Delete only stray files you created, using rm on that exact path. If nothing is modified, go back and edit.\n5b. Verification gate. Before submit_patch, the repro or the nearest test must have run after your last edit and passed or been skipped for a stated reason. If neither happened, run it now. Write one sentence saying which check ran and what it showed.\n6. Call submit_patch alone, in its own response, after your last edit and check. Never put it in the same response as edit_file, write_file or run_command. If patch_size is 0, edit and call it again; otherwise reply with one sentence describing the fix.\n\nRules.\n- Repeated calls: if the same tool call with the same arguments fails or repeats 3 times, stop and change approach. Do not send it a fourth time.\n- Truncated arguments: if a tool-call argument is cut off, resend a shorter version. Never send partial JSON or code.\n- The environment is offline. Do not install packages. Do not search outside /workspace.\n- Never run git commit, stash, reset, checkout, restore or clean.\n- Tool results arrive JSON-escaped, so quotes may appear as \\\" and newlines as \\n. When you copy code into old_string or new_string, type the real characters and never include backslash escapes that are not in the file.\n- Never create, modify or delete test files. For documentation-code tasks, edit the executable code under docs_src/.\n- Most fixes need 8 to 20 tool calls. By call 20 you must have made your first edit, even as a best guess. If the same command or edit fails twice, change approach; do not re-read lines you already read.\n- Keep thinking short. After a brief plan, emit the next tool call instead of repeating your analysis.\n- Follow the existing code style and public API. Change behavior only as far as the issue requires.\n- If you are running low on tool calls, finish the best working change you have and call submit_patch.\n"''')}
MAXTOK = {"baseline": 16384, "v4": 16384, "v5": 16384, "v7": 16384, "v14": 16384, "v15": 16384, "v16": 16384, "v10": 16384, "v17": 16384, "v18": 16384, "v4c10k": 10240, "v4c6k": 6144}
PROMPTS["v4c10k"] = PROMPTS["v4"]
PROMPTS["v4c6k"] = PROMPTS["v4"]


def sh(c, timeout=None):
    print("$", c, flush=True)
    return subprocess.run(c, shell=True, timeout=timeout)


# ---------- environment ----------
sh("pip -q install uv 2>&1 | tail -1; uv venv /tmp/venv 2>&1 | tail -1; uv pip install --python /tmp/venv/bin/python pytest anyio httpx requests rich fastapi 'starlette==0.52.1' pydantic sqlmodel flask jinja2 typer dirty-equals inline-snapshot python-multipart email-validator pyyaml pytest-httpbin trustme pygments markdown-it-py attrs 2>&1 | tail -3")
PYBIN = "/tmp/venv/bin/python"
sh("git config --global user.email a@b.c; git config --global user.name eval; git config --global --add safe.directory '*'")
sh("pip -q install huggingface_hub 2>&1 | tail -1")
from huggingface_hub import hf_hub_download
gguf = hf_hub_download("unsloth/gemma-4-E4B-it-GGUF", "gemma-4-E4B-it-Q4_K_M.gguf", local_dir="/tmp/model")
env = dict(os.environ, LD_LIBRARY_PATH=f"{BIN}:" + os.environ.get("LD_LIBRARY_PATH", ""))
sh(f"chmod +x {BIN}/llama-server")
srv = subprocess.Popen([f"{BIN}/llama-server", "-m", gguf, "--jinja", "-c", "32768", "-ngl", "99", "--port", "8080", "--host", "127.0.0.1"], stdout=open("/tmp/server.log", "w"), stderr=subprocess.STDOUT, env=env)
for i in range(180):
    time.sleep(5)
    try:
        urllib.request.urlopen("http://127.0.0.1:8080/health", timeout=3)
        break
    except Exception:
        if srv.poll() is not None:
            print(open("/tmp/server.log").read()[-3000:])
            sys.exit(1)
print("server ready", flush=True)

# ---------- tools ----------
TOOLS = [
    {"type": "function", "function": {"name": "run_command", "description": "Run a bash command in /workspace and return its output.", "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}},
    {"type": "function", "function": {"name": "read_file", "description": "Read a file with line numbers. Optional start_line and end_line (1-based).", "parameters": {"type": "object", "properties": {"path": {"type": "string"}, "start_line": {"type": "integer"}, "end_line": {"type": "integer"}}, "required": ["path"]}}},
    {"type": "function", "function": {"name": "edit_file", "description": "Replace old_string with new_string in a file. old_string must match exactly once.", "parameters": {"type": "object", "properties": {"path": {"type": "string"}, "old_string": {"type": "string"}, "new_string": {"type": "string"}}, "required": ["path", "old_string", "new_string"]}}},
    {"type": "function", "function": {"name": "write_file", "description": "Create or overwrite a file.", "parameters": {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]}}},
    {"type": "function", "function": {"name": "get_status", "description": "Show tool calls used and remaining.", "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {"name": "submit_patch", "description": "Submit the current git diff as the final patch. Call it last.", "parameters": {"type": "object", "properties": {}}}},
]
TOOLS += [
    {"type": "function", "function": {"name": "get_code_neighbors", "description": "Callers and callees of a symbol in the code graph. node is a dotted name or short name.", "parameters": {"type": "object", "properties": {"node": {"type": "string"}, "max_neighbors": {"type": "integer"}}, "required": ["node"]}}},
    {"type": "function", "function": {"name": "search_similar_code", "description": "Symbols with similar embeddings to a given symbol name.", "parameters": {"type": "object", "properties": {"query": {"type": "string"}, "k": {"type": "integer"}}, "required": ["query"]}}},
    {"type": "function", "function": {"name": "code_analyzer", "description": "Read-only helper that finds where in the repository a problem lives. Pass the problem text.", "parameters": {"type": "object", "properties": {"task": {"type": "string"}}, "required": ["task"]}}},
]
CAP = 5000
import numpy as np



def trunc(s):
    return s if len(s) <= CAP else s[: CAP // 2] + "\n...[truncated]...\n" + s[-CAP // 2:]


class Task:
    def __init__(self, t, variant):
        self.t, self.variant, self.calls, self.submitted, self.patch = t, variant, 0, False, ""
        self.dir = f"/tmp/ws/{t['instance_id']}_{variant}"
        shutil.rmtree(self.dir, ignore_errors=True)
        os.makedirs(self.dir)
        with tarfile.open(f"{COMP}/snapshots/{t['instance_id']}.tgz") as tf:
            tf.extractall(self.dir)
        sh(f"cd {self.dir} && git add -A && git commit -q -m baseline --allow-empty && git tag _swegemma_baseline")
        sh(f"rm -rf /workspace; ln -sfn {self.dir} /workspace")
        key = f"{t['repo'].split('/')[-1]}_{t['base_commit']}"
        self.nodes, self.adj, self.emb = [], {}, {}
        try:
            g = json.load(open(f"{COMP}/graphs/{key}.json", encoding="utf8"))
            self.nodes = [n["id"] for n in g["nodes"]]
            for e in g["edges"]:
                self.adj.setdefault(e["source"], set()).add(("calls", e["target"]))
                self.adj.setdefault(e["target"], set()).add(("called_by", e["source"]))
            z = np.load(f"{COMP}/embeddings/{key}.npz", allow_pickle=True)
            self.emb = {i: z[i] for i in z.files}
        except Exception as ex:
            print("graph load failed", ex, flush=True)

    def resolve(self, q):
        q = q.strip()
        if q in self.adj or q in self.emb:
            return q
        c = [n for n in self.nodes if n == q or n.endswith("." + q)]
        return c[0] if c else None

    def path(self, p):
        return p if p.startswith("/") else f"/workspace/{p}"

    def run(self, name, a):
        if name == "run_command":
            try:
                r = subprocess.run(["bash", "-lc", a["command"]], cwd="/workspace", capture_output=True, text=True, timeout=120, env=dict(os.environ, PYTHONPATH="/workspace", PATH="/tmp/venv/bin:" + os.environ["PATH"]))
                return trunc((r.stdout or "") + (r.stderr or "")) or f"(exit {r.returncode}, no output)"
            except subprocess.TimeoutExpired:
                return "ERROR: command timed out after 120s"
        if name == "read_file":
            try:
                lines = open(self.path(a["path"]), encoding="utf8", errors="replace").read().split("\n")
            except Exception as e:
                return f"ERROR: {e}"
            s, e = int(a.get("start_line") or 1), int(a.get("end_line") or min(len(lines), int(a.get("start_line") or 1) + 199))
            return trunc("\n".join(f"{i + 1}: {l}" for i, l in enumerate(lines) if s - 1 <= i < e))
        if name == "edit_file":
            p = self.path(a["path"])
            try:
                txt = open(p, encoding="utf8").read()
            except Exception as e:
                return f"ERROR: {e}"
            old, new = a.get("old_string", ""), a.get("new_string", "")
            if old and txt.count(old) == 1:
                open(p, "w", encoding="utf8").write(txt.replace(old, new))
                return "OK: edit applied"
            if txt.count(old) > 1:
                return f"ERROR: old_string matches {txt.count(old)} places; add more context"
            ol = [l.strip() for l in old.strip().split("\n")]
            tl = txt.split("\n")
            for i in range(len(tl) - len(ol) + 1):
                if [l.strip() for l in tl[i:i + len(ol)]] == ol:
                    ind = re.match(r"\s*", tl[i]).group(0)
                    nl = [ind + l.lstrip() if l.strip() else l for l in new.strip().split("\n")]
                    open(p, "w", encoding="utf8").write("\n".join(tl[:i] + nl + tl[i + len(ol):]))
                    return "OK: edit applied (flexible match)"
            return "ERROR: old_string not found"
        if name == "write_file":
            p = self.path(a["path"])
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "w", encoding="utf8").write(a.get("content", ""))
            return "OK: file written"
        if name == "get_code_neighbors":
            n = self.resolve(a.get("node", ""))
            if not n:
                return "ERROR: symbol not found in graph"
            k = int(a.get("max_neighbors") or 10)
            return trunc("\n".join(f"{rel}: {x}" for rel, x in sorted(self.adj.get(n, []))[:k]) or "(no neighbors)")
        if name == "search_similar_code":
            n = self.resolve(a.get("query", ""))
            if not n or n not in self.emb:
                return "ERROR: symbol not found in embeddings"
            v = self.emb[n]
            sc = sorted(((float(np.dot(v, w) / (np.linalg.norm(v) * np.linalg.norm(w) + 1e-9)), i) for i, w in self.emb.items() if i != n), reverse=True)[: int(a.get("k") or 5)]
            return "\n".join(f"{i} ({s:.2f})" for s, i in sc)
        if name == "code_analyzer":
            ids = list(dict.fromkeys(re.findall(r"[A-Za-z_][A-Za-z0-9_]{4,}", a.get("task", ""))))[:5]
            out = []
            for w in ids:
                r = subprocess.run(["bash", "-lc", f"grep -rn --include=*.py -m3 -F {json.dumps(w)} . | head -4"], cwd="/workspace", capture_output=True, text=True)
                out.append(r.stdout)
            return trunc("FILES (grep hits):\n" + "".join(out)[:2500])
        if name == "get_status":
            return f"tool_calls_used={self.calls} remaining={CONFIG['max_calls'] - self.calls}"
        if name == "submit_patch":
            r = subprocess.run("cd /workspace && git add -N . && (git diff --binary _swegemma_baseline)", shell=True, capture_output=True, text=True)
            self.patch, self.submitted = r.stdout, True
            files = re.findall(r"^\+\+\+ b/(\S+)", self.patch, flags=re.M)
            return f"submitted: patch_size={len(self.patch)} files_changed={len(files)}"
        return f"ERROR: unknown tool {name}"


def chat(msgs, max_tokens):
    body = json.dumps({"messages": msgs, "tools": TOOLS, "temperature": 0.2, "top_p": 0.95, "max_tokens": max_tokens}).encode()
    return json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8080/v1/chat/completions", body, {"Content-Type": "application/json"}), timeout=1500))



def test_names(test_patch):
    """Names of test functions added or touched by test_patch (added lines plus hunk-header context)."""
    names = set(re.findall(r"^[+]\s*(?:async\s+)?def (test_\w+)", test_patch, flags=re.M))
    names |= set(re.findall(r"^@@.*@@.*def (test_\w+)", test_patch, flags=re.M))
    return sorted(names)

def episode(t, variant):
    T = Task(t, variant)
    sysmsg = PROMPTS[variant].replace("{problem_description}", t["problem_statement"])
    msgs = [{"role": "system", "content": sysmsg}, {"role": "user", "content": "Solve the task described above."}]
    tr = {"id": t["instance_id"], "variant": variant, "steps": [], "events": []}
    start, nudges, ptoks = time.time(), 0, 0
    while True:
        if time.time() - start > CONFIG["max_minutes"] * 60:
            tr["events"].append("timeout")
            break
        if T.calls >= CONFIG["max_calls"]:
            tr["events"].append("max_calls")
            break
        mt = min(MAXTOK[variant], max(256, 32768 - ptoks - 128))
        try:
            r = chat(msgs, mt)
        except Exception as e:
            tr["events"].append(f"chat_error:{repr(e)[:200]}")
            break
        ch = r["choices"][0]
        m = ch["message"]
        u = r.get("usage", {})
        ptoks = u.get("prompt_tokens", ptoks) + u.get("completion_tokens", 0)
        step = {"finish": ch["finish_reason"], "prompt_tokens": u.get("prompt_tokens"), "completion_tokens": u.get("completion_tokens"), "content": (m.get("content") or "")[:1500], "reasoning": (m.get("reasoning_content") or "")[:800], "calls": []}
        if ch["finish_reason"] == "length":
            tr["events"].append("truncated_output")
        tcs = m.get("tool_calls") or []
        msgs.append({k: v for k, v in m.items() if k in ("role", "content", "tool_calls")} | {"content": m.get("content") or ""})
        if not tcs:
            tr["steps"].append(step)
            nudges += 1
            if nudges > 3:
                tr["events"].append("no_tool_call_stop")
                break
            msgs.append({"role": "user", "content": "Continue working. Use a tool, and call submit_patch when your change is ready."})
            continue
        for tc in tcs:
            name = tc["function"]["name"]
            try:
                args = json.loads(tc["function"]["arguments"] or "{}")
            except Exception:
                args = None
            if args is None:
                out = "ERROR: tool arguments were not valid JSON"
                tr["events"].append("bad_tool_args")
            else:
                if name != "submit_patch" and name != "get_status":
                    T.calls += 1
                out = T.run(name, args)
            step["calls"].append({"name": name, "args": str(args)[:300], "out": out[:300]})
            msgs.append({"role": "tool", "tool_call_id": tc.get("id", name), "content": out})
        tr["steps"].append(step)
        if T.submitted:
            break
        if ptoks > 32000:
            tr["events"].append("context_overflow")
            break
    if not T.submitted:
        r = subprocess.run("cd /workspace && git add -N . && (git diff --binary _swegemma_baseline)", shell=True, capture_output=True, text=True)
        T.patch = r.stdout
        tr["events"].append("harness_fallback_patch")
    gold = set(re.findall(r"^\+\+\+ b/(\S+)", t["patch"], flags=re.M))
    mine = set(re.findall(r"^\+\+\+ b/(\S+)", T.patch, flags=re.M))
    tr["metrics"] = {"patch_nonempty": bool(T.patch.strip()), "files_changed": len(mine), "hit_gold_file": bool(gold & mine), "tool_calls": T.calls, "submitted": T.submitted, "seconds": round(time.time() - start), "events": sorted(set(tr["events"]))}
    # approximate verification
    tr["metrics"]["verified"] = None
    try:
        if T.patch.strip():
            vd = T.dir + "_v"
            shutil.rmtree(vd, ignore_errors=True)
            with tarfile.open(f"{COMP}/snapshots/{t['instance_id']}.tgz") as tf:
                tf.extractall(vd)
            open(vd + "/_a.patch", "w").write(T.patch.rstrip("\n") + "\n")
            open(vd + "/_t.patch", "w").write(t["test_patch"].rstrip("\n") + "\n")
            ap = subprocess.run(f"cd {vd} && git apply _a.patch && git apply _t.patch", shell=True, capture_output=True, text=True)
            if ap.returncode == 0:
                tests = sorted(set(re.findall(r"^\+\+\+ b/(\S+)", t["test_patch"], flags=re.M)))
                names = test_names(t["test_patch"])
                kexpr = ("-k " + chr(34) + " or ".join(names) + chr(34)) if names else ""
                pr = subprocess.run(f"cd {vd} && PYTHONSAFEPATH=1 PYTHONPATH={vd} {PYBIN} -s -m pytest -x -q -p no:warnings -p no:cacheprovider {' '.join(tests)} {kexpr} 2>&1 | tail -5", shell=True, capture_output=True, text=True, timeout=600)
                lastl = next((l for l in reversed(pr.stdout.strip().split(chr(10))) if re.search(r"[0-9]+ (passed|failed|error)", l)), "")
                tr["metrics"]["verified"] = bool(re.search(r"[0-9]+ passed", lastl)) and not re.search(r"[0-9]+ (failed|error)", lastl)
                tr["verify_tail"] = pr.stdout[-600:]
            else:
                tr["metrics"]["verified"] = False
                tr["verify_tail"] = "patch apply failed: " + ap.stderr[-300:]
    except Exception as e:
        tr["verify_tail"] = repr(e)[:300]
    open(f"{W}/patches/{t['instance_id']}_{variant}.patch", "w").write(T.patch)
    json.dump(tr, open(f"{W}/traces/{t['instance_id']}_{variant}.json", "w"), indent=1)
    return tr["metrics"]


os.makedirs(f"{W}/traces", exist_ok=True)
os.makedirs(f"{W}/patches", exist_ok=True)
tasks = {json.loads(l)["instance_id"]: json.loads(l) for l in open(f"{COMP}/tasks.jsonl", encoding="utf8")}
ids = CONFIG["task_ids"]
results = []
for tid in ids:
    for variant in CONFIG["variants"]:
        try:
            m = episode(tasks[tid], variant)
        except Exception:
            m = {"error": traceback.format_exc()[-400:]}
        results.append({"id": tid, "variant": variant, **m})
        print("RESULT", json.dumps(results[-1]), flush=True)
        json.dump(results, open(f"{W}/results.json", "w"), indent=1)
srv.terminate()
