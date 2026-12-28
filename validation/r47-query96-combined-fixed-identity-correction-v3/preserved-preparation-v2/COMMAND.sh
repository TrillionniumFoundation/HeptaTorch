/usr/bin/python3 -I -S -B - <<'PY_QUERY96_COMBINED_PREPARE_V2'
import hashlib,os
from pathlib import Path
p=Path("/home/qq/HeptaTorch-work/r47-query96-unroll-loop-directory-source-numeric-v1/preparation-controls-v2/ENTRY.py")
b=p.read_bytes();assert len(b)==2330 and hashlib.sha256(b).hexdigest()=="b1e2c0ec10a5d9d2f1c1e0fd8d7b0637fd3ade9b2380ad34a96e40448596e791"
os.execv("/usr/bin/python3",["/usr/bin/python3","-I","-S","-B",str(p)])
PY_QUERY96_COMBINED_PREPARE_V2
