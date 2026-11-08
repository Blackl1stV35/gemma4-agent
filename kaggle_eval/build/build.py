"""Kernel A: build llama.cpp with CUDA, fetch a Gemma 4 E4B GGUF, and run a live tool-calling sanity test.
Outputs (in /kaggle/working): bin/ (llama-server), model/ (gguf), sanity.json"""
import subprocess, os, sys, json, time, shutil, urllib.request


def sh(c, check=False):
    print("$", c, flush=True)
    r = subprocess.run(c, shell=True)
    print("rc", r.returncode, flush=True)
    return r.returncode


W = "/kaggle/working"
sh("nvidia-smi; nvcc --version | tail -2; df -h /kaggle/working | tail -1; free -g | head -2")
sh(f"cd {W} && git clone --depth 1 https://github.com/ggml-org/llama.cpp")
stub = subprocess.run("find /usr/local/cuda* /usr/lib -name libcuda.so 2>/dev/null | head -1", shell=True, capture_output=True, text=True).stdout.strip()
print("cuda stub:", stub, flush=True)
sh(f'cd {W}/llama.cpp && cmake -B build -DGGML_CUDA=ON -DCUDA_cuda_driver_LIBRARY={stub} -DCMAKE_CUDA_ARCHITECTURES=75 -DLLAMA_CURL=OFF -DCMAKE_BUILD_TYPE=Release > /tmp/cmake.log 2>&1; tail -25 /tmp/cmake.log')
sh(f"cd {W}/llama.cpp && cmake --build build --config Release -j4 --target llama-server > /tmp/build.log 2>&1; tail -12 /tmp/build.log")
os.makedirs(f"{W}/bin", exist_ok=True)
sh(f"cp {W}/llama.cpp/build/bin/llama-server {W}/bin/ ; cp {W}/llama.cpp/build/bin/*.so* {W}/bin/ 2>/dev/null; ls -la {W}/bin")
sh(f"cd {W}/llama.cpp && git log -1 --format=%H%n%cd > {W}/llama_commit.txt; cat {W}/llama_commit.txt")
shutil.rmtree(f"{W}/llama.cpp", ignore_errors=True)

sh("pip -q install huggingface_hub")
from huggingface_hub import list_repo_files, hf_hub_download

repo = "unsloth/gemma-4-E4B-it-GGUF"
files = list_repo_files(repo)
print(files, flush=True)
cands = [f for f in files if f.endswith(".gguf") and "mmproj" not in f.lower()]
pick = next((f for f in cands if "Q4_K_M" in f), cands[0])
print("picked", pick, flush=True)
hf_hub_download(repo, pick, local_dir="/tmp/model")
gguf = f"/tmp/model/{pick}"
print("gguf size GB", os.path.getsize(gguf) / 1e9, flush=True)

# live sanity test
env = dict(os.environ, LD_LIBRARY_PATH=f"{W}/bin:" + os.environ.get("LD_LIBRARY_PATH", ""))
srv = subprocess.Popen([f"{W}/bin/llama-server", "-m", gguf, "--jinja", "-c", "32768", "-ngl", "99", "--port", "8080", "--host", "127.0.0.1"], stdout=open("/tmp/server.log", "w"), stderr=subprocess.STDOUT, env=env)
ok = False
for i in range(120):
    time.sleep(5)
    if srv.poll() is not None:
        break
    try:
        urllib.request.urlopen("http://127.0.0.1:8080/health", timeout=3)
        ok = True
        break
    except Exception:
        pass
print("server up", ok, flush=True)
res = {"server_up": ok, "gguf": pick}
if ok:
    T = [{"type": "function", "function": {"name": n, "description": d, "parameters": {"type": "object", "properties": {k: {"type": "string"}}, "required": [k]}}} for n, d, k in [("run_command", "Run a shell command in /workspace", "command"), ("read_file", "Read a file", "path"), ("edit_file", "Edit a file", "path"), ("submit_patch", "Submit the final patch", "summary")]]
    S = "You are a software engineer fixing an issue in /workspace. Steps: read the file with read_file, make the smallest fix with edit_file, verify with run_command, then call submit_patch alone in its own response. Never run git commit. Keep thinking short and emit the next tool call.\n\nTask: function add(a, b) in /workspace/calc.py returns a - b instead of a + b. Fix it."
    body = json.dumps({"messages": [{"role": "system", "content": S}, {"role": "user", "content": "Begin."}], "tools": T, "temperature": 0.2, "top_p": 0.95, "max_tokens": 2000}).encode()
    t = time.time()
    try:
        r = json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8080/v1/chat/completions", body, {"Content-Type": "application/json"}), timeout=600))
        res["seconds"] = round(time.time() - t, 1)
        res["response"] = r
        m = r["choices"][0]["message"]
        print("USAGE", r.get("usage"), "finish", r["choices"][0]["finish_reason"], flush=True)
        print("CONTENT", repr(m.get("content"))[:400], flush=True)
        print("REASON", repr(m.get("reasoning_content"))[:400], flush=True)
        print("TOOLS", json.dumps(m.get("tool_calls"))[:600], flush=True)
    except Exception as e:
        res["error"] = repr(e)
        print("REQUEST FAILED", e, flush=True)
json.dump(res, open(f"{W}/sanity.json", "w"), indent=1)
sh("tail -40 /tmp/server.log")
srv.terminate()
