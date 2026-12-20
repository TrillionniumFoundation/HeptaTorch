import hashlib,json,os,subprocess,sys,time
from pathlib import Path
P=Path("/tmp/HeptaTorch-current-lookup-publication-v1")
R=P/"independent-replay-v1"
C=P/"independent-control-v1";C.mkdir(exist_ok=False)
command=[sys.executable,"-I","-S","-B",str(P/"repository/tools/current_runtime/successor_admission/current_lookup_f65_v1/verify.py"),"--output",str(R)]
def save(name,value):
 with (C/name).open("x") as f:json.dump(value,f,indent=2,sort_keys=True);f.write("\n");f.flush();os.fsync(f.fileno())
save("request.json",dict(argv=command,additional_total_timeout_seconds=None,per_proof_timeout_seconds=1200))
at=time.monotonic()
with (C/"stdout.bin").open("xb") as stdout,(C/"stderr.bin").open("xb") as stderr:
 p=subprocess.Popen(command,stdout=stdout,stderr=stderr);rc=p.wait()
result=dict(argv=command,pid=p.pid,exit_code=rc,elapsed_seconds=time.monotonic()-at,stdout_eof=True,stderr_eof=True)
for name in ("stdout","stderr"):
 raw=(C/(name+".bin")).read_bytes();result[name]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
save("terminal.json",result)
print(json.dumps(result,sort_keys=True),flush=True)
raise SystemExit(rc if 0<=rc<=255 else 1)
