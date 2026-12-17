import hashlib,json,os,stat,subprocess,sys,time,traceback
from pathlib import Path

def need(value,message):
    if not value:
        raise ValueError(message)
def stable(st):
    return (st.st_dev,st.st_ino,st.st_size,st.st_mode,st.st_mtime_ns,st.st_ctime_ns,st.st_nlink)
def pin(path):
    path=Path(path); a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink==1,"ordinary single-link input: "+str(path))
    digest=hashlib.sha256(); git=hashlib.sha1()
    git.update(b"blob "+str(a.st_size).encode()+b"\0"); count=0
    with path.open("rb") as stream:
        while True:
            chunk=stream.read(1048576)
            if not chunk: break
            count+=len(chunk);digest.update(chunk);git.update(chunk)
    b=path.lstat();need(stable(a)==stable(b) and count==a.st_size,"stable whole input: "+str(path))
    return dict(bytes=count,sha256=digest.hexdigest(),blob=git.hexdigest(),mode=stat.S_IMODE(a.st_mode),device=a.st_dev,inode=a.st_ino)
def record(path,value):
    Path(path).write_text(json.dumps(value,sort_keys=True,indent=2)+"\n")
raw=sys.stdin.buffer.read()
cfg=json.loads(raw)
root=Path(cfg["root"])
need(str(root)=="/data/heptatorch-native-retainedview2748-source-v2","fixed new source-only root")
root.mkdir(parents=False,exist_ok=False)
(root/"input.json").write_bytes(raw)
(root/"producer.py").write_text(cfg["producer"])
source=root/"source";source.mkdir()
report=dict(schema="heptatorch.typed-retained-view2748.source-stage.v2",status="STARTED",normal_API_only=True,native_executed=False,Torch_executed=False,runtime_qualified=False)
try:
    sources={}
    for row in cfg["files"]:
        name=row["name"]
        need(name and "/" not in name and name not in (".",".."),"safe exact source name")
        path=source/name;path.write_text(row["content"]);path.chmod(0o644)
        observed=pin(path)
        need(all(observed[k]==row[k] for k in ("bytes","sha256","blob")),"complete supplied source pin: "+name)
        if name.endswith(".py"): compile(row["content"],str(path),"exec")
        sources[name]=observed
    manifest=json.loads((source/"source-manifest.json").read_text())
    need(len(manifest["source_files"])==15,"all fifteen complete source files")
    for row in manifest["source_files"]:
        need(all(sources[row["path"]][k]==row[k] for k in ("bytes","sha256","blob")),"indexed whole source")
    inverse=json.loads((source/"composer-authoring-inverse.json").read_text())
    recovered=(source/"compose.py").read_text()
    for edit in reversed(inverse["edits"]):
        need(recovered.count(edit["after"])==edit["count"],"counted composer edit")
        recovered=recovered.replace(edit["after"],edit["before"])
    need(recovered==(source/"basis-clone-view2743-compose.py").read_text(),"whole original compose source recovered")
    parent=Path(cfg["parent"]);before=pin(parent)
    need(all(before[k]==cfg["parent_pin"][k] for k in ("bytes","sha256")),"exact2743 complete parent")
    argv=["/usr/bin/python3","-I","-S","-B",str(source/"compose.py"),"--parent",str(parent),"--output",str(root/"composed")]
    started=time.monotonic();p=subprocess.Popen(argv,cwd=str(root),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    timeout=False
    try: out,err=p.communicate(timeout=120)
    except subprocess.TimeoutExpired:
        timeout=True;p.kill();out,err=p.communicate()
    (root/"compose.stdout.bin").write_bytes(out);(root/"compose.stderr.bin").write_bytes(err)
    terminal=dict(argv=argv,pid=p.pid,returncode=p.returncode,timeout=timeout,elapsed_seconds=time.monotonic()-started,stdout_bytes=len(out),stderr_bytes=len(err),stdout_eof=True,stderr_eof=True)
    record(root/"compose.terminal.json",terminal)
    need(p.returncode==0 and not timeout and not err,"actual isolated whole compose must exit zero")
    admission=json.loads((root/"composed/source-admission.json").read_text())
    need(admission["status"]=="PASS_COMPLETE_SOURCE_INVERSE" and admission["functions"]==2748 and admission["unchanged_parent_functions"]==2739 and admission["complete_parent_inverse"],"whole successor source result")
    need(admission["whole_native_callgraph_acyclic"] and admission["all_new_blocks_reachable"] and admission["all_new_direct_call_arities_verified"],"complete new native call constraints")
    need(pin(parent)==before,"fixed parent unchanged")
    for name,expected in sources.items(): need(pin(source/name)==expected,"all physical source inputs unchanged")
    outputs={name:pin(root/"composed"/name) for name in ("aggregate.hepta","kernels.hepta","emission.json","source-admission.json")}
    report.update(status="PASS_ACTUAL_SOURCE_COMPOSE_COMPLETE2743_INVERSE_ONLY",parent=before,source_files=sources,outputs=outputs,actual_compose=terminal,source_admission=admission,whole_old_composer_inverse=True)
    record(root/"report.json",report)
    print(json.dumps(dict(status=report["status"],report=pin(root/"report.json"),source=outputs["aggregate.hepta"],functions=2748,native_executed=False),sort_keys=True))
except BaseException as error:
    report.update(status="FAIL_ACTUAL_SOURCE_COMPOSE_ONLY",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
    record(root/"report.json",report)
    raise
