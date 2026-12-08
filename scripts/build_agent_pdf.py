"""Build a PDF summary of an agent submission (configuration files and change notes). Usage: python build_agent_pdf.py OUT.pdf "Title" "Notes text" """
import html, os, subprocess, sys

ROOT = os.environ.get("AGENT_ROOT", r"E:\gemma4-agent\submission")
out = sys.argv[1]
title = sys.argv[2]
notes = sys.argv[3] if len(sys.argv) > 3 else ""
files = [f for f in ["agent.yaml", "prompts/system.md", "sub_agents/code_analyzer.yaml", "eval_config.yaml"] if os.path.exists(os.path.join(ROOT, f))]
parts = [f"<h1>{html.escape(title)}</h1>", f"<p>{html.escape(notes)}</p>"]
for f in files:
    txt = open(os.path.join(ROOT, f), encoding="utf8").read()
    parts.append(f"<h2>{html.escape(f)}</h2><pre>{html.escape(txt)}</pre>")
css = """
@page { size: A4; margin: 20mm; }
body { font-family: 'Times New Roman', Times, serif; color: #000; font-size: 11.5pt; line-height: 1.35; }
h1 { font-size: 17pt; } h2 { font-size: 13pt; margin-top: 14pt; }
pre { font-family: 'Courier New', monospace; font-size: 8.5pt; white-space: pre-wrap; border: 1px solid #000; padding: 6pt; }
"""
doc = f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{''.join(parts)}</body></html>"
hp = os.path.splitext(out)[0] + ".html"
open(hp, "w", encoding="utf8").write(doc)
chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={out}", "file:///" + hp.replace("\\", "/")], check=True, timeout=120)
os.remove(hp)
print(out, os.path.getsize(out))
