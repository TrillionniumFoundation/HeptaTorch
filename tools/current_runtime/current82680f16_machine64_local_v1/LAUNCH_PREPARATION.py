#!/usr/bin/env python3
import os,resource,runpy,signal
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(60,60))
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
os.nice(19-os.getpriority(os.PRIO_PROCESS,0))
signal.alarm(90)
runpy.run_path(str(Path(__file__).resolve().with_name("DERIVE_MACHINE_BINDINGS.py")),run_name="__main__")
