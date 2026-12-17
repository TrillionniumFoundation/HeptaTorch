#!/usr/bin/env python3
"""Set the fixed Oracle CPU capability, then exec the unchanged Python producer."""
import os,sys
if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
    raise ValueError("isolated environment launcher")
if len(sys.argv)<3 or not all(os.path.isabs(p) for p in sys.argv[1:3]) or "torch" in sys.modules:
    raise ValueError("explicit absolute interpreter and original producer")
os.environ["ATEN_CPU_CAPABILITY"]="avx2"
os.execv(sys.argv[1],[sys.argv[1],"-I","-B",*sys.argv[2:]])
