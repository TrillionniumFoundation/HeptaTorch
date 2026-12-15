import hashlib,json,sys
from pathlib import Path
p=Path("/data/heptatorch-1b03-backward221-prior2067-publication-v1/reconcile-push-02/report.json")
raw=p.read_bytes();expected=sys.stdin.buffer.read()
assert raw==expected
r=json.loads(raw)
assert r["status"]=="PASS_EXACT_ORIGINAL_PREPARED_COMMIT_RECONCILED_AND_READ_BACK" and r["commit"]=="40670c4973a1c115fe698bebdc68647675cb944b"
assert r["push_exit_code"]==0 and r["remote_after"].strip().startswith(r["commit"])
assert r["shared_head_after"]==r["shared_head_before"] and r["shared_index_before"]==r["shared_index_after"] and r["shared_worktree_not_modified"]
for i,step in enumerate(r["steps"]):
 assert step["exit_code"]==0 and step["streams_complete"] and not step["timed_out"]
 for stream in ("stdout","stderr"):
  f=p.parent/"git"/(str(i).zfill(3)+"."+stream);b=f.read_bytes()
  assert dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())==step[stream]
print(json.dumps(dict(status="PASS_EXACT_WHOLE_PUBLICATION_REPORT_AND_ALL_GIT_STREAMS",path=str(p),report=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),commit=r["commit"],steps=len(r["steps"]),streams=2*len(r["steps"]),original_failure_preserved=r["original_failure_not_rewritten"],shared_head=r["shared_head_after"],shared_index=r["shared_index_after"]),sort_keys=True))
