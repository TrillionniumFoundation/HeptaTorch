import ast,hashlib,json,os,resource,signal,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296));signal.alarm(60)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
b=Path("/home/qq/HeptaTorch-work/r47-getw32-original128-cpu-diagnostic-numeric-v1/metadata-control-transport-v1.json").read_bytes();assert pin(b)=={"bytes":54471,"sha256":"a6fcfc5a1b6b3ecd90df5a6518c09369f0a19153f36d786d5856e973d4c3e26a"};q=json.loads(b);start=time.monotonic();out=Path(q["root"]);out.mkdir(parents=True,exist_ok=False);rows={}
for n,e in q["files"].items():
 raw=e["whole_utf8"].encode();assert pin(raw)=={k:e[k]for k in("bytes","sha256")}
 if n.endswith(".py"):ast.parse(raw);compile(raw,str(out/n),"exec")
 with(out/n).open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 assert(out/n).read_bytes()==raw;rows[n]=dict(path=str(out/n),**pin(raw))
r=dict(schema="r47.original128.metadata-controls-preparation.v1",status="PASS_CREATE_ONLY_BYTES_AND_AST",files=rows,transport={"path":"/home/qq/HeptaTorch-work/r47-getw32-original128-cpu-diagnostic-numeric-v1/metadata-control-transport-v1.json","bytes":54471,"sha256":"a6fcfc5a1b6b3ecd90df5a6518c09369f0a19153f36d786d5856e973d4c3e26a"},elapsed_seconds=time.monotonic()-start,native_executed=False);rb=(json.dumps(r,sort_keys=True,indent=2)+"\n").encode()
with(out/"PREPARATION_REPORT.json").open("xb")as f:f.write(rb);f.flush();os.fsync(f.fileno())
assert(out/"PREPARATION_REPORT.json").read_bytes()==rb;print(json.dumps(dict(status=r["status"],report=dict(path=str(out/"PREPARATION_REPORT.json"),**pin(rb))),sort_keys=True),flush=True)
