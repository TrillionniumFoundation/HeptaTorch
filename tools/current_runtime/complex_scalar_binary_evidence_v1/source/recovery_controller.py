import hashlib,json,os,subprocess,time
from pathlib import Path
D=Path("/var/tmp/HeptaTorch-numeric-complex-evidence-v1")
P=D/"sealed-v2/repository/tools/current_runtime/complex_scalar_binary_evidence_v1"
O=D/"recovery-v1";O.mkdir(exist_ok=False)
source=D/"source/restore.py";raw=source.read_bytes()
with(P/"restore.py").open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
argv=["/usr/bin/python3","-I","-S","-B",str(P/"restore.py"),"--verify-only","--compare-originals","--report",str(O/"report.json")]
def write(p,o):
 b=(json.dumps(o,indent=2,sort_keys=True)+"\n").encode()
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
write(O/"request.json",{"argv":argv,"timeout_seconds":180,"source_sha256":hashlib.sha256(raw).hexdigest()})
start=time.monotonic();cp=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180)
for name,b in[("stdout.bin",cp.stdout),("stderr.bin",cp.stderr)]:
 with(O/name).open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
report={"exit_code":cp.returncode,"elapsed_seconds":time.monotonic()-start,"stdout_bytes":len(cp.stdout),"stdout_sha256":hashlib.sha256(cp.stdout).hexdigest(),"stderr_bytes":len(cp.stderr),"stderr_sha256":hashlib.sha256(cp.stderr).hexdigest(),"source_unchanged":source.read_bytes()==raw==(P/"restore.py").read_bytes()}
write(O/"terminal.json",report);print(json.dumps(report,sort_keys=True))
raise SystemExit(cp.returncode)
