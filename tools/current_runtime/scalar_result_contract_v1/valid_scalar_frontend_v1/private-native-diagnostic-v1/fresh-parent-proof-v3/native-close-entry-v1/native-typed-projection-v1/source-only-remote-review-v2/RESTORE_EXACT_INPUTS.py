import ast,hashlib,json,os,resource,signal,subprocess,sys,time
from pathlib import Path,PurePosixPath
resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("source restoration60s")));signal.alarm(60)
t=time.monotonic();c=time.process_time();raw=sys.stdin.buffer.read(1048577);assert len(raw)<=1048576
P=json.loads(raw);root=Path(P["root"]);assert str(root)=="/tmp/heptatorch-private28-remote-native-typed-v4"and not root.exists();root.mkdir()
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return pin(b)
def git(*a):
 q=subprocess.run(["git","--git-dir",P["bare"],*a],stdin=subprocess.DEVNULL,capture_output=True,timeout=10,check=True)
 assert q.stderr==b""
 return q.stdout
assert git("rev-parse",P["head"]+"^{commit}").decode().strip()==P["head"]
refs_before=git("for-each-ref","--format=%(refname) %(objectname)");symbolic_before=git("symbolic-ref","HEAD")
save(root/"RESTORATION_REQUEST.json",raw);source=root/"source";source.mkdir();rows=[]
for n,row in {**P["original_inputs"],**P["exact_new_blobs"]}.items():
 q=PurePosixPath(n);assert str(q)==n and not q.is_absolute()and".."not in q.parts and"\\"not in n
 b=row["whole_utf8"].encode()if"whole_utf8"in row else (Path(P["original_artifact_source"])/n).read_bytes()
 assert pin(b)=={k:row[k]for k in("bytes","sha256")}
 assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git_blob_sha"]
 path=source/n;save(path,b)
 if n.endswith(".py"):ast.parse(b,filename=str(path))
 s=path.stat();rows.append(dict(path=n,**pin(b),git_blob_sha=row["git_blob_sha"],new_physical_fields=[s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns],whole_EOF=True))
workflow=json.loads((source/"EXECUTION_WORKFLOW.yml").read_bytes());trigger=json.loads((source/"TRIGGER.json").read_bytes())
assert trigger["ci_controller"]==pin((source/"RUN_PRIVATE_CI.py").read_bytes())
assert trigger["workflow"]==pin((source/"EXECUTION_WORKFLOW.yml").read_bytes())
assert len(workflow["on"]["push"]["paths"])==1 and workflow["on"]["push"]["paths"][0].endswith("/native-typed-projection-v1/TRIGGER.json")
assert "schedule"not in workflow["on"]and"workflow_dispatch"not in workflow["on"]
assert trigger["source_model_limits"]==dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,address_space_bytes=268435456,nice=19)
assert trigger["native_and_reader_limits"]==dict(worker_seconds=1500,outer_seconds=1800,aggregate_memory_bytes=4294967296,nice=19)
bash=[]
for i,step in enumerate(workflow["jobs"]["private28-complete-once"]["steps"]):
 if"run"in step:
  b=step["run"].encode();q=subprocess.run(["/bin/bash","-n"],input=b,capture_output=True,timeout=5)
  assert q.returncode==0 and not q.stdout and not q.stderr
  bash.append(dict(step=i,name=step["name"],source=pin(b),returncode=q.returncode,stdout_EOF=True,stderr_EOF=True,syntax_only=True))
assert git("rev-parse",P["head"]+"^{commit}").decode().strip()==P["head"]
assert git("for-each-ref","--format=%(refname) %(objectname)")==refs_before and git("symbolic-ref","HEAD")==symbolic_before
result=dict(schema="heptatorch.private28.actual-new-host-restoration-and-syntax.v1",status="PASS_COMPLETE_SOURCE_RESTORATION_AST_JSON_BASH_ONLY",host="ai395",new_execution_identity=True,Python=sys.version,python_executable=sys.executable,root=str(root),source=str(source),original_source_carrier="official artifact18378392053 complete105 audited originals",original_artifact_source=P["original_artifact_source"],fixed_bare_commit=P["head"],bare_symbolic_HEAD=symbolic_before.decode(),complete_refs=refs_before.decode(),fixed_bare_refs_unchanged=True,request=pin(raw),source_files=rows,file_count=len(rows),total_bytes=sum(r["bytes"]for r in rows),all_Python_AST=True,workflow_JSON_and_trigger_pins=True,bash_syntax_checks=bash,elapsed_seconds=time.monotonic()-t,CPU_seconds=time.process_time()-c,original_VM_executed=False,native_compiler_or_linker_executed=False,source_or_native_qualification=False)
report=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode();save(root/"RESTORATION_AND_SYNTAX_REPORT.json",report)
print(json.dumps(dict(status=result["status"],files=len(rows),bytes=result["total_bytes"],report=pin(report),elapsed_seconds=result["elapsed_seconds"],CPU_seconds=result["CPU_seconds"],Python=sys.version),sort_keys=True),flush=True)
