import hashlib,json,os,pathlib,subprocess,sys,urllib.request
p=json.load(sys.stdin);root=pathlib.Path(p["source_root"]);out=pathlib.Path(p["output"])
f=json.loads(p["prior_fence_text"])
assert f["job_id"]=="1a289eaa1fa-774e-5cd9" and f["request_digest"]=="9de60c8202d8261329ed0b7888f2c0f4cff85710005ed1f4d9d7862681687ebd"
assert f["future_original_launch_fenced"] is True and f["original_request_must_not_be_replayed"] is True and f["historical_execution_outcome"]=="unknown" and f["business_effects_reverted"] is False
old_roots=[pathlib.Path("/tmp/HeptaTorch-I64-full35-materialization-source-v1"),pathlib.Path("/tmp/HeptaTorch-I64-full35-complete-materialization-v1")]
assert all(not q.exists() and not q.is_symlink() for q in old_roots),"prior output exists; do not start a successor"
examined=[]
for proc in pathlib.Path("/proc").iterdir():
 if not proc.name.isdigit() or int(proc.name)==os.getpid():continue
 try:
  if proc.stat().st_uid!=os.geteuid():continue
  command=(proc/"cmdline").read_bytes()
 except (FileNotFoundError,ProcessLookupError):continue
 assert all(str(q).encode() not in command for q in old_roots),"current process refers to prior materialization scope"
 examined.append(int(proc.name))
assert root.is_absolute() and root.resolve()==root and not root.exists()
assert out.is_absolute() and out.resolve()==out and not out.exists()
os.umask(0o022);root.mkdir()
(root/"prior-unknown-reconciliation.json").write_text(json.dumps(dict(prior_fence=f,old_output_roots=[str(q) for q in old_roots],current_outputs_absent=True,current_processes_examined=examined,current_process_quiescence_verified=True,historical_execution_outcome="unknown",original_request_not_replayed=True),sort_keys=True,indent=2)+"\n")
package=root/"repository"/p["package"];package.mkdir(parents=True)
for name,pin in sorted(p["files"].items()):
 q=pathlib.PurePosixPath(name);assert str(q)==name and not q.is_absolute() and ".." not in q.parts
 url="https://raw.githubusercontent.com/"+p["repository"]+"/"+p["commit"]+"/"+p["package"]+"/"+name
 with urllib.request.urlopen(url,timeout=120) as response:
  assert response.status==200
  raw=response.read(pin["bytes"]+1)
 assert len(raw)==pin["bytes"] and hashlib.sha256(raw).hexdigest()==pin["sha256"]
 assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==pin["git_blob"]
 dest=package/name;dest.parent.mkdir(parents=True,exist_ok=True)
 with dest.open("xb") as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
 dest.chmod(0o644);assert dest.read_bytes()==raw
(root/"fixed-bootstrap.json").write_text(json.dumps(p,sort_keys=True,indent=2)+"\n")
command=[p["python"],"-I","-S","-B",str(package/"adapter.py"),"--source-check","--output",str(root/"source-preflight")]
result=subprocess.run(command,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=300)
(root/"source-preflight.stdout").write_bytes(result.stdout);(root/"source-preflight.stderr").write_bytes(result.stderr)
(root/"source-preflight.process.json").write_text(json.dumps(dict(argv=command,returncode=result.returncode,stdout_bytes=len(result.stdout),stdout_sha256=hashlib.sha256(result.stdout).hexdigest(),stderr_bytes=len(result.stderr),stderr_sha256=hashlib.sha256(result.stderr).hexdigest()),sort_keys=True,indent=2)+"\n")
assert result.returncode==0 and result.stderr==b"", "complete original source preflight"
sys.stdout.buffer.write(result.stdout);sys.stdout.flush()
os.execv(p["python"],[p["python"],"-I","-S","-B",str(package/"run.py"),"--output",str(out)])
