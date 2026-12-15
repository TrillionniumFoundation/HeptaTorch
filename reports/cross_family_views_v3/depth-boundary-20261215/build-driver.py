import hashlib,json,os,stat,subprocess,sys,time,traceback
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-cross217220-depth2230-v3");assert root.is_dir()
os.umask(0o077)
payload_raw=sys.stdin.buffer.read();payload=json.loads(payload_raw)
(root/"build-payload.json").open("xb").write(payload_raw);(root/"build-driver.py").open("x").write(sys.argv[1])
out=(root/"build-quiet.stdout").open("xb");err=(root/"build-quiet.stderr").open("xb");os.dup2(out.fileno(),1);os.dup2(err.fileno(),2)
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def record(p):
 p=Path(p);s=p.lstat();raw=p.read_bytes();t=p.lstat();fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mode,x.st_mtime_ns,x.st_ctime_ns,x.st_nlink)
 assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and fields(s)==fields(t)and len(raw)==s.st_size
 return dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(s.st_mode),physical=list(fields(s)))
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
report=dict(schema="heptatorch.cross-depth-boundary-double-cold.v3",status="BUILDING",runtime_qualified=False,processes=[])
try:
 d=os.statvfs(root);report["initial_available_bytes"]=d.f_bavail*d.f_frsize;assert report["initial_available_bytes"]>=12<<30
 source=root/"source";builder=source/"tools/current_runtime/cross_family_views_v3/build.py"
 raw=payload["builder"].encode();assert len(raw)==3702 and sha(raw)=="700724231b3f8379ac50ccdf6230a0302c9594bb12b24f8b41d0da6901c7824f"
 builder.open("xb").write(raw);builder.chmod(0o400);compile(raw,str(builder),"exec",dont_inherit=True,optimize=0)
 report["source_before"]={str(p.relative_to(source)):record(p)for p in source.rglob("*")if p.is_file()}
 fixed=Path("/data/heptatorch-1b03-cross217220-gradient2230-v2/cold-a/report.json")
 previous=json.loads(fixed.read_bytes());report["previous_builder"]=record(fixed)
 compilers=[Path(p)for p,v in previous["inputs"].items()if v["sha256"]=="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"]
 assert len(compilers)==1
 for label in("cold-a","cold-b"):
  folder=root/("processes/build-"+label);folder.mkdir(parents=True)
  argv=["/usr/bin/python3.12","-I","-S","-B",str(builder),"--runtime",str(root/"composed/aggregate.hepta"),"--parent-build","/data/heptatorch-1b03-unified2191-build-v1/fresh","--parent-inventory","/data/heptatorch-1b03-unified2191-build-v1/fresh-build-inventory.json","--support",str(source),"--compiler",str(compilers[0]),"--linker","/data/heptatorch-1b03-cross217220-image16-v1/tool/generator-session-linker-image16","--output",str(root/label)]
  tick=time.monotonic()
  with (folder/"stdout").open("xb")as a,(folder/"stderr").open("xb")as b:
   result=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=a,stderr=b,cwd=root,timeout=7200,check=False)
  row=dict(argv=argv,exit_code=result.returncode,elapsed_seconds=time.monotonic()-tick,stdout=record(folder/"stdout"),stderr=record(folder/"stderr"),stdout_EOF=True,stderr_EOF=True)
  save(folder/"process.json",row);report["processes"].append(row);save(root/"build-driver-report.json",report)
  assert result.returncode==0,row
  original=json.loads((root/label/"report.json").read_bytes());assert original["status"]=="PASS_CURRENT_NATIVE_BUILD_ONLY"and original["whole527_parent_unchanged"]and original["all_inputs_unchanged"]
  assert original["source_sha256"]=="ce9484a5681043f98e570c5f9aa08dbcd9e47c31da1a7eaa14a41f3f8ef0d4fd"and original["functions"]==2230 and original["units"]==40
  assert original["depth_boundary_adapter"]["complete_original_gradient_role_builder_inverse"]
  report[label]=dict(report=record(root/label/"report.json"),native=record(root/label/"native/heptatorch"),source=record(root/label/"native/runtime.hepta"))
 assert all(report["cold-a"][key][field]==report["cold-b"][key][field]for key in("native","source")for field in("bytes","sha256"))
 assert report["cold-a"]["native"]["physical"][:2]!=report["cold-b"]["native"]["physical"][:2]
 assert report["source_before"]=={str(p.relative_to(source)):record(p)for p in source.rglob("*")if p.is_file()}
 assert report["previous_builder"]==record(fixed)
 report.update(status="PASS_TWO_ACTUAL_COLD_BUILDS_ONLY",complete126_artifact_reader_pending=True,all_source_files_unchanged=True)
except BaseException as e:report.update(status="FAIL",error=str(e),traceback=traceback.format_exc());raise
finally:save(root/"build-driver-report.json",report)
