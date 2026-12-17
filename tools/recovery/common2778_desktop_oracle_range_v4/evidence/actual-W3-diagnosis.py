import hashlib,json,stat,time
from pathlib import Path
root=Path("/tmp/HeptaTorch-common2778-desktop-oracle-inputs-v3")
out=Path("/tmp/HeptaTorch-common2778-desktop-range-v3-failure-diagnosis-v1");out.mkdir(exist_ok=False)
def pin(p):
 s=p.stat()
 with p.open("rb") as f:h=hashlib.file_digest(f,"sha256").hexdigest()
 t=p.stat()
 if (s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)!=(t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns,t.st_mode):raise ValueError("changed original")
 return dict(bytes=t.st_size,sha256=h,mode=stat.S_IMODE(t.st_mode),device=t.st_dev,inode=t.st_ino,mtime_ns=t.st_mtime_ns,ctime_ns=t.st_ctime_ns)
def read(p):
 a=pin(p);data=p.read_bytes()
 if pin(p)!=a or hashlib.sha256(data).hexdigest()!=a["sha256"]:raise ValueError("changed full original")
 return json.loads(data),a
failure,fp=read(root/"failure.json");summary,sp=read(root/"range-summary.json")
original={str(root/"failure.json"):fp,str(root/"range-summary.json"):sp}
stderr=root/"process/runner.stderr";original[str(stderr)]=pin(stderr)
(out/"original-worker.stderr").write_bytes(stderr.read_bytes())
failed_indices={r["index"] for r in summary["failures"]}
actual=[]
for rel,record in sorted(summary["all_attempt_failures"].items()):
 p=root/rel;raw,rp=read(p)
 if raw!=record:raise ValueError("classification differs")
 original[str(p)]=rp
 d=Path(record["directory"]);files={str(x):pin(x) for x in d.iterdir() if x.is_file()}
 req,qp=read(d/"request.json")
 info=dict(relative_classification=rel,classification=record,complete_file_identities=files,request=req,
           terminal_range_failure=any(record["directory"].endswith("/parts/%04d"%i) for i in failed_indices))
 if (d/"response.json").is_file():info["response"]=read(d/"response.json")[0]
 info["original_failure"]=read(d/"failure.json")[0]
 actual.append(info)
diagnosis=dict(status="ACTUAL_W3_FAILURE_DIAGNOSIS_ONLY",original_failure_status=failure["status"],
 process=failure["process"],completed_canonical=len(summary["rows"]),
 original_success_indices=[r["index"] for r in summary["rows"]],expected_parts=summary["expected_parts"],
 retry_requests=summary["retry_requests"],terminal_failures=summary["failures"],
 attempt_classifications=len(actual),reused_prior_successes=summary["reused_prior_successes"],
 expected_new_ranges=summary["expected_new_ranges"],original_reports=original,
 original_whole_wheel_qualified=False,original_files_unchanged=True,observed_ns=time.time_ns())
for name,v in (("terminal-summary.json",diagnosis),("all-attempt-failures.json",actual)):
 (out/name).write_text(json.dumps(v,indent=2,sort_keys=True)+"\n")
for p,a in original.items():
 if pin(Path(p))!=a:raise ValueError("original changed after diagnosis")
print(json.dumps(dict(output=str(out),complete=len(summary["rows"]),failed=len(summary["failures"]),retry_requests=summary["retry_requests"],
 files={p.name:pin(p) for p in out.iterdir()}),indent=2,sort_keys=True),flush=True)
