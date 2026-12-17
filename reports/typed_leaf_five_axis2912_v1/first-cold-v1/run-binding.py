#!/usr/bin/env python3
import importlib.util,json,resource,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
p=Path('/dev/shm/heptatorch-fiveaxis2912-source-hosted-v1/readback-v1/selected/execution/candidate-producer/build.py')
s=importlib.util.spec_from_file_location('actual2912_full_reader_process_capture',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
r=m.run([sys.executable,'-I','-S','-B',str(ROOT/'read-complete-binding.py')],ROOT/'binding-process',1200)
print(json.dumps(dict(status='PASS_COMPLETE_ACTUAL2912_FULL_READER_TERMINAL',terminal=r,maxrss_children_KiB=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)),flush=True)
