/usr/bin/python3 -I -S -B - <<'PY_QUERY96_COMBINED_SOURCE_V2'
import hashlib,os
from pathlib import Path
p=Path("/home/qq/HeptaTorch-work/r47-query96-unroll-loop-directory-source-numeric-v1/controls-v2/RUN_SOURCE.py")
b=p.read_bytes();assert len(b)==12040 and hashlib.sha256(b).hexdigest()=="9b63e1a105d8bcfa98aec514bc16530b438aac322853fd282943f74a61c17cf3"
os.execv("/usr/bin/python3",["/usr/bin/python3","-I","-S","-B",str(p)])
PY_QUERY96_COMBINED_SOURCE_V2
