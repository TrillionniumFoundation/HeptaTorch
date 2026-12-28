/usr/bin/python3 -I -S -B - <<'PY_QUERY96_COMBINED_PREPARE'
import hashlib,os
from pathlib import Path
p=Path("/home/qq/HeptaTorch-work/r47-query96-unroll-loop-directory-source-numeric-v1/preparation-controls-v1/ENTRY.py")
b=p.read_bytes();assert len(b)==3404 and hashlib.sha256(b).hexdigest()=="ee0313fafe4a9982013649b36f81c22014acc9517eec243a6fb00e16a7507be0"
os.execv("/usr/bin/python3",["/usr/bin/python3","-I","-S","-B",str(p)])
PY_QUERY96_COMBINED_PREPARE
