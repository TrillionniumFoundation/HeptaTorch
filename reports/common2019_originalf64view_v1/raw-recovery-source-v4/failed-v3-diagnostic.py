import hashlib,json,shutil,stat
from pathlib import Path
T=Path("/home/qian-qi/heptatorch-1b03-f64-evidence-v1");P=T/"raw-publication-v3";o=T/"recovery-analysis-v4";o.mkdir(exist_ok=False)
def read(p):
 a=p.stat();b=p.read_bytes();z=p.stat();assert(a.st_size,a.st_mtime_ns,a.st_ino)==(z.st_size,z.st_mtime_ns,z.st_ino);return b
def ident(p):
 b=read(p);return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
r=json.loads(read(P/"report.json"));plan=json.loads(read(P/"shard-plan.json"));rows=[json.loads(read(p))for p in sorted(P.glob("batch-*-actual.json"))]
failed=[x for x in rows if x["remote_readback"]!=x["commit"]]
v=dict(status=r["status"],error=r.get("error"),report=ident(P/"report.json"),prepared=ident(P/"prepared.json"),plan=ident(P/"shard-plan.json"),staged_files=len(r["staged"]),operations=len(r["operations"]),shards=[{k:s[k]for k in("shard","branch","head")}for s in r.get("shards",[])],shard_failures=r.get("shard_failures"),actual_batch_rows=len(rows),matched_rows=sum(x["remote_readback"]==x["commit"]for x in rows),failed_rows=failed,planned_batches=sum(len(x["batches"])for x in plan["plans"]),shard_progress=[dict(shard=s["shard"],branch=s["branch"],planned=len(s["batches"]),actual=sum(x["shard"]==s["shard"]for x in rows),completed=sum(x["shard"]==s["shard"]and x["remote_readback"]==x["commit"]for x in rows))for s in plan["plans"]],root_free=shutil.disk_usage(T).free)
(o/"diagnostic.json").write_text(json.dumps(v,sort_keys=True,indent=2)+"\n");print(json.dumps(v,sort_keys=True))
