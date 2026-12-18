import ast,hashlib,json,os,pathlib,runpy,shutil,sys
p=json.load(sys.stdin);root=pathlib.Path(p["root"]);repo=root/"repository"
prior=p["prior_identities"];assert len(prior)==2
checked_fences=[]
for row in prior:
 f=json.loads(row["fence_text"])
 assert f["job_id"]==row["job_id"] and f["request_digest"]==row["request_digest"]
 assert f["future_original_launch_fenced"] is True and f["historical_execution_outcome"]=="unknown" and f["business_effects_reverted"] is False and f["original_request_must_not_be_replayed"] is True
 oldroot=row["root"]
 assert not pathlib.Path(oldroot).exists() and not pathlib.Path(oldroot).is_symlink(),"prior unknown task root must be absent"
 checked_fences.append(f)
checked=0
for proc in pathlib.Path("/proc").iterdir():
 if not proc.name.isdigit() or int(proc.name)==os.getpid():continue
 try:
  if proc.stat().st_uid!=os.geteuid():continue
  command=(proc/"cmdline").read_bytes()
 except (FileNotFoundError,ProcessLookupError):continue
 checked+=1
 assert not any(row["root"].encode() in command for row in prior),"current process references a prior identity"
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__
assert sys.version_info[:2]==(3,12)
mem=[x.split() for x in pathlib.Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")]
assert len(mem)==1 and mem[0][2]=="kB"
resources=dict(mem_available_bytes=int(mem[0][1])*1024,disk_free_bytes=shutil.disk_usage("/tmp").free)
assert resources["mem_available_bytes"]>=3<<30 and resources["disk_free_bytes"]>=2<<30,"original complete source startup reserves"
py=pathlib.Path(sys.executable).read_bytes()
assert len(py)==8020928 and hashlib.sha256(py).hexdigest()=="e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f"
os.umask(0o022);root.mkdir(parents=True,exist_ok=False);repo.mkdir()
for row in p["files"]:
 rel=pathlib.PurePosixPath(row["path"]);assert not rel.is_absolute() and ".." not in rel.parts
 raw=row["content"].encode();assert len(raw)==row["bytes"] and hashlib.sha256(raw).hexdigest()==row["sha256"]
 dst=repo/str(rel);dst.parent.mkdir(parents=True,exist_ok=True)
 with dst.open("xb") as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
 dst.chmod(0o644);assert dst.read_bytes()==raw
 if dst.suffix==".py":compile(raw,str(dst),"exec",dont_inherit=True,optimize=0)
with (root/"startup-resource.json").open("x") as stream:stream.write(json.dumps(resources,sort_keys=True,indent=2)+"\n")
with (root/"complete-input-manifest.json").open("x") as stream:stream.write(json.dumps([{k:v for k,v in row.items() if k!="content"} for row in p["files"]],sort_keys=True,indent=2)+"\n")
script=repo/p["script"]
pkg=script.parent
inverse=json.loads((pkg/"compose-scope-inverse.json").read_bytes())
old=(pkg/"basis-compose-v1.py").read_bytes();new=script.read_bytes()
assert len(old)==inverse["original"]["bytes"] and hashlib.sha256(old).hexdigest()==inverse["original"]["sha256"]
assert len(new)==inverse["derived"]["bytes"] and hashlib.sha256(new).hexdigest()==inverse["derived"]["sha256"]
body=old.decode()
for edit in inverse["edits"]:
 assert body.count(edit["before"])==1;body=body.replace(edit["before"],edit["after"],1)
assert body.encode()==new
for edit in reversed(inverse["edits"]):
 assert body.count(edit["after"])==1;body=body.replace(edit["after"],edit["before"],1)
assert body.encode()==old
for i,(row,f) in enumerate(zip(prior,checked_fences)):
 with (root/("prior-identity-"+str(i)+"-absence.json")).open("x") as stream:
  stream.write(json.dumps(dict(prior_job_id=f["job_id"],prior_root=row["root"],prior_root_absent=True,current_same_user_processes_checked=checked,current_old_root_process_matches=0,historical_execution_outcome="unknown",business_effects_reverted=False,future_original_launch_fenced=True),sort_keys=True,indent=2)+"\n")
 with (root/("prior-identity-"+str(i)+"-fence.json")).open("x") as stream:stream.write(row["fence_text"])
sys.argv=[str(script),"--parent",p["parent"],"--parent-proof",p["parent_proof"],"--output",str(root/"source")]
runpy.run_path(str(script),run_name="__main__")
