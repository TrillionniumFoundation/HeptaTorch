import hashlib,json,os,subprocess,time
from pathlib import Path
D=Path("/var/tmp/HeptaTorch-numeric-complex-evidence-v1")
P=D/"sealed-v2/repository/tools/current_runtime/complex_scalar_binary_evidence_v1"
O=D/"products-controller-v1";O.mkdir(exist_ok=False)
source=D/"source/verify_source_products.py";raw=source.read_bytes()
with(P/"verify_source_products.py").open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
argv=["/usr/bin/python3","-I","-S","-B",str(P/"verify_source_products.py"),"--originals","--output",str(D/"products-verification-v1")]
def write(p,o):
 with p.open("x")as f:json.dump(o,f,indent=2,sort_keys=True);f.write("\n");f.flush();os.fsync(f.fileno())
write(O/"request.json",{"argv":argv,"timeout_seconds":180,"source_sha256":hashlib.sha256(raw).hexdigest()})
start=time.monotonic();cp=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180)
for name,b in[("stdout.bin",cp.stdout),("stderr.bin",cp.stderr)]:
 with(O/name).open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
report={"exit_code":cp.returncode,"elapsed_seconds":time.monotonic()-start,"stdout_bytes":len(cp.stdout),"stdout_sha256":hashlib.sha256(cp.stdout).hexdigest(),"stderr_bytes":len(cp.stderr),"stderr_sha256":hashlib.sha256(cp.stderr).hexdigest(),"source_unchanged":source.read_bytes()==raw==(P/"verify_source_products.py").read_bytes()}
write(O/"terminal.json",report);print(json.dumps(report,sort_keys=True));raise SystemExit(cp.returncode)
