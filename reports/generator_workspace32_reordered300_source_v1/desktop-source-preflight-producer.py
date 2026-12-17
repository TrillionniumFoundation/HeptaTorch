import hashlib,json,sys,types
from pathlib import Path
root=Path("/data/heptatorch-generator59-reordered300-r3-v1")
payload=json.loads(sys.stdin.read())
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
root.mkdir(parents=True,exist_ok=False)
source=root/"source";source.mkdir()
for row in payload["files"]:
 path=source/row["name"];path.parent.mkdir(parents=True,exist_ok=True);raw=row["content"].encode()
 assert len(raw)==row["bytes"] and hashlib.sha256(raw).hexdigest()==row["sha256"]
 with path.open("xb") as stream:stream.write(raw)
 path.chmod(row["mode"])
 assert path.read_bytes()==raw
assert hashlib.sha256((source/"source-index.json").read_bytes()).hexdigest()==payload["index_sha256"]
p=Path("/data/heptatorch-generator59-desktop-r3-v5/execution-v5/checkouts/support/tests/current_runtime_process.py")
raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
module=types.ModuleType("original_complete_36e_supervisor");module.__file__=str(p)
exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),module.__dict__)
command=[str(Path(sys.executable).resolve()),"-I","-S","-B",str(source/"resume.py"),
 "--original-root","/data/heptatorch-generator59-desktop-r3-v5/execution-v5/actual-original59",
 "--project","/data/heptatorch-generator59-desktop-r3-v1/execution-v1/checkouts/project",
 "--support","/data/heptatorch-generator59-desktop-r3-v5/execution-v5/checkouts/support",
 "--upstream","/data/heptatorch-generator59-desktop-r3-v5/execution-v5/checkouts/hepta",
 "--output",str(root/"source-preflight-v1"),"--source-manifest-sha256",payload["index_sha256"],"--source-only"]
directory=root/"source-preflight-process";directory.mkdir()
(directory/"request.json").write_text(json.dumps(dict(argv=command,cwd=str(root),timeout_seconds=3600),sort_keys=True,indent=2)+"\n")
receipt=module.execute(command,directory,3600,cwd=root,mirror_stderr=False)
assert json.loads((directory/"runner.json").read_bytes())==receipt
for name in ("stdout","stderr"):
 b=(directory/("runner."+name)).read_bytes()
 assert len(b)==receipt[name+"_bytes"] and hashlib.sha256(b).hexdigest()==receipt[name+"_sha256"] and receipt[name+"_EOF"]
(root/"source-materialization.json").write_text(json.dumps(dict(source_files=[{k:r[k] for k in ("name","bytes","sha256","mode")} for r in payload["files"]],
 source_index_sha256=payload["index_sha256"],actual_source_process=receipt,numerical_executed=False),sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(stage="source-admission",exit_code=receipt["exit_code"],stdout_bytes=receipt["stdout_bytes"],stderr_bytes=receipt["stderr_bytes"],
 original59_qualified=False,new_native_started=False),sort_keys=True))
raise SystemExit(receipt["exit_code"])
