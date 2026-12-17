#!/usr/bin/env python3
"""Give each independent original population one available CPU before exec."""
import os
import sys
slot=int(sys.argv[1])
allowed=sorted(os.sched_getaffinity(0))
assert 0 <= slot < len(allowed)
os.sched_setaffinity(0,{allowed[slot]})
os.execv(sys.executable,[sys.executable,'-I','-S','-B',*sys.argv[2:]])
