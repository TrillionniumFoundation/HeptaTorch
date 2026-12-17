import base64,hashlib,json,os,sys,types
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
payload=sys.stdin.buffer.read()
data=json.loads(payload)
for row in data["files"]:
    assert {"path","content","encoding","sha256","bytes","mode"}<=set(row)
    raw=base64.b64decode(row["content"]) if row["encoding"]=="base64" else row["content"].encode()
    assert len(raw)==row["bytes"] and hashlib.sha256(raw).hexdigest()==row["sha256"]
root=Path(data["root"]);root.mkdir(parents=True,exist_ok=False)
(root/"transport-input.json").write_bytes(payload)
(root/"write-and-stage.py").write_text(data["entry_source"])
rows=[]
for row in data["files"]:
    path=root/row["path"];assert path.is_relative_to(root) and ".." not in Path(row["path"]).parts
    raw=base64.b64decode(row["content"]) if row["encoding"]=="base64" else row["content"].encode()
    assert hashlib.sha256(raw).hexdigest()==row["sha256"]
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:stream.write(raw)
    path.chmod(row["mode"])
    assert path.stat().st_nlink==1 and path.stat().st_mode&511==row["mode"] and path.read_bytes()==raw
    rows.append(dict(path=row["path"],bytes=len(raw),sha256=row["sha256"],mode=row["mode"]))
(root/"complete-source-transport.json").write_text(json.dumps(dict(files=rows,file_count=len(rows),no_hardlinks_created=True,native_executed=False,Torch_executed=False,actual_process=dict(pid=os.getpid(),argv=list(sys.orig_argv))),sort_keys=True,indent=2)+"\n")
supervisor=root/"support/tests/current_runtime_process.py";raw=supervisor.read_bytes()
assert hashlib.sha256(raw).hexdigest()=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
m=types.ModuleType("frozen_process");m.__file__=str(supervisor)
exec(compile(raw,str(supervisor),"exec",dont_inherit=True,optimize=0),m.__dict__)
directory=root/"source-authority";directory.mkdir()
argv=[sys.executable,"-I","-S","-B",str(root/"source-original24/stage_copy.py"),
      "--abi-repository",str(root/"repository"),"--native-source",str(root/"source-native11"),"--support",str(root/"support"),"--capsule",data["capsule"],
      "--output",str(root/"source-stage"),"--source-manifest-sha256","c06b6c45c98a9ba9b56dd7a68ad485ff8a077d62cc93c0650e0f5de7414919d8"]
request=dict(argv=argv,cwd=str(root),timeout_seconds=600)
(directory/"request.json").write_text(json.dumps(request,sort_keys=True,indent=2)+"\n")
receipt=m.execute(argv,directory,600,cwd=root,mirror_stderr=False)
print(json.dumps(receipt,sort_keys=True),flush=True)
ok=receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and not receipt["stderr_bytes"] and not receipt["forced_cleanup"] and not receipt.get("execution_error") and not receipt.get("timed_out") and not receipt["cleanup_errors"] and not receipt["running_descendants_after_cleanup"] and not receipt["terminated_process_groups"]
raise SystemExit(0 if ok else 1)
