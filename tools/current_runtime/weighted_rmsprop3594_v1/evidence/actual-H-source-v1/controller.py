from pathlib import Path
import hashlib,importlib.util,json,os,stat,sys
C=json.load(sys.stdin);root=Path("/tmp/HeptaTorch-weighted-rmsprop3594-source-H-v1")
root.mkdir(exist_ok=False);source=root/"source";source.mkdir();os.umask(0o022)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink()
 b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
 return b
assert C["schema"]=="heptatorch.weighted-rmsprop3594.source-stage-request.v1" and len(C["files"])==7
for row in C["files"]:
 path=Path(row["path"]);assert path.name==row["path"] and pin(row["content"].encode())==row["pin"]
 (source/path).write_text(row["content"]);(source/path).chmod(0o644)
supervisor=read(C["supervisor"]);assert pin(supervisor)==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
spec=importlib.util.spec_from_file_location("joint3594_original_process",C["supervisor"]);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
command=[sys.executable,"-I","-S","-B",str(source/"compose.py")]
for name,path in C["parents"].items():command+=["--"+name,path]
command+=["--output",str(root/"composed")]
logs=root/"process";logs.mkdir()
t=P.execute(command,logs,300,cwd=root,mirror_stderr=True)
(root/"terminal.json").write_text(json.dumps(t,sort_keys=True,indent=2)+"\n")
assert t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0
assert not any(t.get(k) for k in ("timed_out","error","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
for channel in ("stdout","stderr"):assert pin(read(logs/("runner."+channel)))==dict(bytes=t[channel+"_bytes"],sha256=t[channel+"_sha256"])
raw=read(root/"composed/aggregate.hepta");assert pin(raw)==dict(bytes=11612293,sha256="6cc916fe3375d1b7d43e7c87e7088b847d7c9868319283d096b804df9deb9d11")
proofraw=read(root/"composed/source-admission.json");proof=json.loads(proofraw)
assert proof["functions"]==3594 and proof["all_inputs_unchanged"] and all(proof["proof"]["complete_parent_byte_inverses"].values())
for row in C["files"]:assert read(source/row["path"])==row["content"].encode()
assert read(C["supervisor"])==supervisor
result=dict(schema="heptatorch.weighted-rmsprop3594.actual-H-source.v1",status="PASS_COMPLETE_H_SOURCE_COMPOSITION",source=pin(raw),source_proof=pin(proofraw),functions=3594,process=t,whole_source_matches_Primary=True,all_inputs_unchanged=True,numerically_qualified=False,full_pytorch_rewrite_complete=False)
(root/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:result[k] for k in ("status","source","source_proof","functions")}),flush=True)
