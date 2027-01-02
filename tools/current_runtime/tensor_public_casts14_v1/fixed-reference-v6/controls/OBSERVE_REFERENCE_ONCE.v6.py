#!/usr/bin/env python3
"""Observe resource usage around the unchanged original cast56 supervisor."""
import hashlib,json,resource,subprocess,sys,time
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/root-tensor-casts-v2")
OUT=Path("/tmp/heptatorch-cast56-r68-v6")
REQUEST=Path("/workspace/library-files/heptatorch-execution-cp175/root-tensor-casts-v2/controls-v6/REQUEST.reference-v6.json")
assert not OUT.exists()
OUT.mkdir()
raw=REQUEST.read_bytes()
assert hashlib.sha256(raw).hexdigest()=="155d0e5234cec7d099c06e645625730a82a80e64d2042c88a18511110df2aa28"
start=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN)
argv=[sys.executable,"-I","-S","-B",str(ROOT/"controls-v1/RUN_CAST56_ONCE.v1.py"),"--request",str(REQUEST),"--request-sha256","155d0e5234cec7d099c06e645625730a82a80e64d2042c88a18511110df2aa28","--directory",str(OUT/"process")]
child=subprocess.run(argv,stdin=subprocess.DEVNULL)
after=resource.getrusage(resource.RUSAGE_CHILDREN)
observation=dict(schema="heptatorch.cast56.actual-original-supervisor-observation.v6",outer_exit_code=child.returncode,wall_seconds=time.monotonic()-start,child_user_CPU_seconds=after.ru_utime-before.ru_utime,child_system_CPU_seconds=after.ru_stime-before.ru_stime,child_maxrss_KiB=after.ru_maxrss,original_terminal_present=(OUT/"process/TERMINAL.json").is_file(),qualification_source="Only the unchanged original supervisor and worker determine PASS.",old_reference_failures_unchanged=True)
p=OUT/"OBSERVER.json"
with p.open("x")as f:json.dump(observation,f,sort_keys=True,indent=2);f.write("\n")
print(json.dumps(observation),flush=True)
raise SystemExit(child.returncode)
