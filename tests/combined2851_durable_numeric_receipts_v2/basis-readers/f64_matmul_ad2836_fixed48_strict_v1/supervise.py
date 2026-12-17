#!/usr/bin/env python3
import sys,json,subprocess,time,hashlib
from pathlib import Path
root=Path("/tmp/heptatorch-r3-f64ad2836-strict48-actual-v1");root.mkdir(parents=True,exist_ok=False)
argv=json.loads("[\"python3\",\"-I\",\"-S\",\"-B\",\"/tmp/heptatorch-r3-f64ad2836-strict48-source-v1/compare.py\",\"--variant\",\"f64ad2836\",\"--native-report\",\"/tmp/heptatorch-root-f64ad-v8-runtime-v1/native48-v5/report.json\",\"--pure-report\",\"/tmp/heptatorch-r3-f64ad2836-pure48-v1/report.json\",\"--build-directory\",\"/tmp/heptatorch-root-f64ad-v8-runtime-v1/paired-v8/native-first\",\"--native-sources\",\"/tmp/heptatorch-root-f64ad-v8-runtime-v1/native-observer-v5\",\"--reference\",\"/tmp/heptatorch-r3-f64ad2836-reference48-relocated-v1/actual\",\"--reference-relocations\",\"/tmp/heptatorch-r3-f64ad2836-reference48-relocated-v1/reference-relocations.json\",\"--output\",\"/tmp/heptatorch-r3-f64ad2836-strict48-v1\"]")
argv[0]=sys.executable
request=dict(argv=argv,cwd="/tmp",timeout_seconds=1800)
(root/"request.json").write_text(json.dumps(request,sort_keys=True,indent=2)+"\n")
start=time.monotonic()
p=subprocess.Popen(argv,cwd=request["cwd"],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
try:stdout,stderr=p.communicate(timeout=1800); timedout=False
except subprocess.TimeoutExpired:
 p.kill();stdout,stderr=p.communicate();timedout=True
(root/"stdout.bin").write_bytes(stdout);(root/"stderr.bin").write_bytes(stderr)
receipt=dict(argv=argv,cwd=request["cwd"],pid=p.pid,exit_code=p.returncode,timeout=timedout,elapsed_seconds=time.monotonic()-start,stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(stdout),stderr_bytes=len(stderr),stdout_sha256=hashlib.sha256(stdout).hexdigest(),stderr_sha256=hashlib.sha256(stderr).hexdigest())
(root/"runner.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n")
sys.stdout.buffer.write(stdout);sys.stderr.buffer.write(stderr)
print(json.dumps(receipt),flush=True)
raise SystemExit(p.returncode if p.returncode is not None else 1)
