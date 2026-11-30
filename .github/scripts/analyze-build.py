import sys
from pathlib import Path
lines = Path(sys.argv[1]).read_text(errors="replace").splitlines()
keys = ("error:", "fatal:", "undefined reference", "module_layout:", "Stop.", "KSU_NEXT:")
hits = [i for i,line in enumerate(lines) if any(k.lower() in line.lower() for k in keys)]
indexes = sorted({j for i in hits[-80:] for j in range(max(0,i-3),min(len(lines),i+4))})
print("\n".join(lines[i] for i in indexes)[-40000:])
