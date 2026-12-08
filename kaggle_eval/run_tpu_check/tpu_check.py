import subprocess
print(subprocess.run("pip list 2>/dev/null | grep -i -E '^(torch|torch[-_]xla|jax|jaxlib|vllm|transformers|llama)' ", shell=True, capture_output=True, text=True).stdout, flush=True)
try:
    import torch_xla.core.xla_model as xm
    print("xla devices", xm.get_xla_supported_devices(), flush=True)
except Exception as e:
    print("torch_xla error", repr(e)[:200], flush=True)
try:
    import jax
    print("jax devices", jax.devices(), flush=True)
except Exception as e:
    print("jax error", repr(e)[:200], flush=True)
print(subprocess.run("ls /usr/local/lib/python3*/dist-packages | grep -i -E 'vllm|llama' | head", shell=True, capture_output=True, text=True).stdout, flush=True)
