#!/usr/bin/env python3
import hashlib,importlib.util,json,os,stat,sys,tarfile
from pathlib import Path
ROOT=Path("/data/heptatorch-root-current2962-unary216-v1")
ARCHIVE=Path("/data/heptatorch-root-current2962-unary216-input-v1.tar.xz")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2)+"\n")
def complete(r):
 return r["started"] is True and r["exit_code"]==0 and r["stdout_EOF"] is True and r["stderr_EOF"] is True and r["stderr_bytes"]==0 and r["forced_cleanup"] is False and not any(r.get(k) for k in ("timed_out","execution_error","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
request=json.loads(sys.stdin.read());assert pin(ARCHIVE.read_bytes())==request["archive"]
ROOT.mkdir();(ROOT/"input").mkdir()
with tarfile.open(ARCHIVE,"r:xz") as t:
 members=t.getmembers();assert len({m.name for m in members})==len(members)
 for m in members:
  rel=Path(m.name);assert m.isfile() and not rel.is_absolute() and ".." not in rel.parts
  p=ROOT/"input"/rel;p.parent.mkdir(parents=True,exist_ok=True);b=t.extractfile(m).read();assert len(b)==m.size
  with p.open("xb") as f:f.write(b)
  os.chmod(p,m.mode)
manifest=json.loads((ROOT/"input/manifest.json").read_bytes())
for row in manifest["files"]:
 p=ROOT/"input"/row["path"];assert pin(p.read_bytes())=={"bytes":row["bytes"],"sha256":row["sha256"]} and stat.S_IMODE(p.stat().st_mode)==row["mode"]
sp=importlib.util.spec_from_file_location("current2962_process",ROOT/"input/process.py");process=importlib.util.module_from_spec(sp);sp.loader.exec_module(process)
assert pin((ROOT/"input/process.py").read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
d=ROOT/"native-process";d.mkdir()
argv=[sys.executable,"-I","-S","-B",str(ROOT/"input/observer/native48.py"),"--build",str(ROOT/"input/build"),"--out",str(ROOT/"native216")]
dump(ROOT/"native-request.json",dict(argv=argv,existing_same_image_transported=True,cold_build_reperformed=False,manifest=pin((ROOT/"input/manifest.json").read_bytes())))
r=process.execute(argv,d,3600,cwd=ROOT,mirror_stderr=True);dump(ROOT/"native-receipt.json",r)
assert complete(r)
normal=json.loads((ROOT/"native216/report.json").read_bytes())
assert normal["cases"]==216 and normal["failed"]==[] and normal["frames"]==31976 and normal["complete_Owner_endpoints"]==63952 and normal["source"]["sha256"]=="4836bfe73403e3cbd3e46d7f0310d54a0ccf8853095d59b5b79a25421d329441" and normal["native"]["sha256"]=="ef84710a882734b793872a94b959f17e84f3d93e5a9e2305aed9c60d74f03725"
d=ROOT/"metadata-process";d.mkdir();argv=[sys.executable,"-I","-S","-B",str(ROOT/"input/compare.py")]
dump(ROOT/"metadata-request.json",dict(argv=argv,diagnostic_only=True));r2=process.execute(argv,d,600,cwd=ROOT,mirror_stderr=True);dump(ROOT/"metadata-receipt.json",r2);assert complete(r2)
for row in manifest["files"]:assert pin((ROOT/"input"/row["path"]).read_bytes())=={"bytes":row["bytes"],"sha256":row["sha256"]}
summary=dict(status="PASS_CURRENT2962_NATIVE216_AND_METADATA_DIAGNOSTIC_EXECUTED",normal=pin((ROOT/"native216/report.json").read_bytes()),metadata=pin((ROOT/"metadata/report.json").read_bytes()),native_receipt=r,metadata_receipt=r2,all_inputs_unchanged=True,metadata_zero_diff_not_implied=True,pure_replay_done=False,full_pytorch_rewrite_complete=False)
dump(ROOT/"summary.json",summary);print(json.dumps({k:v for k,v in summary.items() if not k.endswith("_receipt")}),flush=True)
