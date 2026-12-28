/usr/bin/python3 -I -S -B - <<'PY_QUERY96_COMBINED_PREPARE_V3'
import hashlib,os
from pathlib import Path
p=Path("/home/qq/HeptaTorch-work/r47-query96-unroll-loop-directory-source-numeric-v1/preparation-controls-v3/ENTRY.py")
b=p.read_bytes();assert len(b)==3515 and hashlib.sha256(b).hexdigest()=="20dec2aed58b518e042a964c0d24f10cffa0bcce5e891fe0cab48857ff980dbd"
os.execv("/usr/bin/python3",["/usr/bin/python3","-I","-S","-B",str(p)])
PY_QUERY96_COMBINED_PREPARE_V3
