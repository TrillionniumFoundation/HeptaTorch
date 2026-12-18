import hashlib,json,os,pathlib,runpy,sys
p=json.load(sys.stdin);root=pathlib.Path(p["root"])
f=json.loads(p["prior_fence_text"])
assert f["job_id"]=="1a28955b6cb-774e-570b" and f["request_digest"]=="63ef62e638de0f56afa51855ac90e3ba0b7700f7574fbff80a6a5507e570c9a6"
assert f["future_original_launch_fenced"] is True and f["historical_execution_outcome"]=="unknown" and f["original_request_must_not_be_replayed"] is True and f["business_effects_reverted"] is False
oldroot=pathlib.Path("/tmp/HeptaTorch-I64-full35-six-original-tools-v1")
assert not oldroot.exists() and not oldroot.is_symlink(),"prior tool output exists; do not start a successor"
examined=[]
for proc in pathlib.Path("/proc").iterdir():
 if not proc.name.isdigit() or int(proc.name)==os.getpid():continue
 try:
  if proc.stat().st_uid!=os.geteuid():continue
  command=(proc/"cmdline").read_bytes()
 except (FileNotFoundError,ProcessLookupError):continue
 assert str(oldroot).encode() not in command,"current process refers to prior tool scope"
 examined.append(int(proc.name))
assert not root.exists() and root.resolve()==root
os.umask(0o022);root.mkdir()
for name,row in p["files"].items():
 assert pathlib.Path(name).name==name
 b=row["content"].encode();assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==row["sha256"]
 q=root/name
 with q.open("xb") as source_stream:source_stream.write(b);source_stream.flush();os.fsync(source_stream.fileno())
 q.chmod(0o644);assert q.read_bytes()==b
(root/"reconciliation.json").write_text(json.dumps(dict(schema="heptatorch.original-six-tools.unknown-successor-admission.v1",prior_fence=f,prior_output_root=str(oldroot),old_output_currently_absent=True,current_processes_examined=examined,current_process_quiescence_verified=True,historical_execution_outcome="unknown",original_request_not_replayed=True),indent=2,sort_keys=True)+"\n")
inv=json.loads((root/"driver-inverse.json").read_bytes());base=(root/"basis-driver-v1.py").read_bytes();candidate=(root/"driver.py").read_bytes()
assert len(base)==inv["original"]["bytes"] and hashlib.sha256(base).hexdigest()==inv["original"]["sha256"]
assert len(candidate)==inv["derived"]["bytes"] and hashlib.sha256(candidate).hexdigest()==inv["derived"]["sha256"]
text=base.decode()
for edit in inv["edits"]:
 assert edit["count"]==1 and text.count(edit["original"])==1;text=text.replace(edit["original"],edit["derived"],1)
assert text.encode()==candidate
for edit in reversed(inv["edits"]):
 assert text.count(edit["derived"])==1;text=text.replace(edit["derived"],edit["original"],1)
assert text.encode()==base
import ast
for raw in (base,candidate):ast.parse(raw)
runpy.run_path(str(root/"driver.py"),run_name="__main__")
