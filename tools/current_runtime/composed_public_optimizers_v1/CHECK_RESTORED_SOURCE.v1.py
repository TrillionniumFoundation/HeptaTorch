#!/usr/bin/env python3
"""Run the restored source entry under an independent bounded identity."""
import os,resource,signal,sys
from pathlib import Path
root=Path("/workspace/library-files/heptatorch-execution-cp175/root-optimizer-composition-v1/restored-v1/composed/result")
resource.setrlimit(resource.RLIMIT_CPU,(60,60))
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
os.nice(max(0,19-os.getpriority(os.PRIO_PROCESS,0)))
signal.alarm(90)
os.execv(sys.executable,[sys.executable,"-I","-S","-B",str(root/"ENTRY.py"),"--package",str(root/"package"),"check"])
