"""One bounded invocation of only the pure Python publication proof controls."""
import ast,hashlib,json,subprocess,sys,time
from pathlib import Path
r=Path(__file__).resolve().parent
p=r/"repository/tools/current_runtime/f64_factory3485_publication_domain_v1"
out=r/"controls-attempt-v1";out.mkdir(exist_ok=False)
raw=(p/"controls.py").read_bytes();(out/"controls.py").write_bytes(raw)
compile(ast.parse(raw),str(p/"controls.py"),"exec",dont_inherit=True,optimize=0)
argv=[sys.executable,"-I","-S","-B",str(p/"controls.py"),"--module",str(p/"publication_domain.py"),
"--source","/tmp/heptatorch-f64-factory3485-canonical800-c10d-v39/comparison-v1/aggregate3485.hepta",
"--canonical","/tmp/heptatorch-f64-factory3485-canonical800-c10d-v39/original/tools/current_runtime/source/runtime.hepta",
"--output",str(out/"actual")]
(out/"request.json").write_text(json.dumps(dict(argv=argv,timeout_seconds=120,native_executed=False,Torch_executed=False),indent=2,sort_keys=True)+"\n")
start=time.monotonic()
with (out/"stdout").open("xb") as so,(out/"stderr").open("xb") as se:
 child=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=so,stderr=se)
 timed=False
 try:code=child.wait(timeout=120)
 except subprocess.TimeoutExpired:timed=True;child.kill();code=child.wait()
def info(p):
 b=p.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
t=dict(exit_code=code,timed_out=timed,elapsed_seconds=time.monotonic()-start,
 stdout=info(out/"stdout"),stderr=info(out/"stderr"),stdout_eof=True,stderr_eof=True,
 controls_source_unchanged=(p/"controls.py").read_bytes()==raw,native_executed=False,Torch_executed=False)
(out/"terminal.json").write_text(json.dumps(t,indent=2,sort_keys=True)+"\n")
print(json.dumps(t,sort_keys=True))
if code or timed or t["stderr"]["bytes"] or not t["controls_source_unchanged"]:
 print((out/"stderr").read_text(),file=sys.stderr);raise SystemExit(1)

