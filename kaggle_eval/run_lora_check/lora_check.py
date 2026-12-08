import subprocess
print(subprocess.run("pip list 2>/dev/null | grep -i -E '^(peft|transformers|trl|bitsandbytes|accelerate|torch) '", shell=True, capture_output=True, text=True).stdout)
print(subprocess.run("ls /kaggle/input 2>/dev/null | head; nvidia-smi --query-gpu=name,memory.total --format=csv", shell=True, capture_output=True, text=True).stdout)
