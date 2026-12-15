import sys,json,pathlib,hashlib,subprocess,time,os,stat,traceback
P=pathlib.Path;root=P("/home/qian-qi/heptatorch-1b03-cross-add2280-build-v2")
root.mkdir(exist_ok=False);os.umask(0o077)
(root/"driver.py").write_text(sys.argv[1])
o=(root/"quiet.stdout").open("xb");e=(root/"quiet.stderr").open("xb");os.dup2(o.fileno(),1);os.dup2(e.fileno(),2)
def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
def rec(p):
 s=p.lstat();b=p.read_bytes();t=p.lstat();fields=lambda q:[q.st_dev,q.st_ino,q.st_size,q.st_mode,q.st_mtime_ns,q.st_ctime_ns,q.st_nlink]
 assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and fields(s)==fields(t)
 return dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(s.st_mode),physical=fields(s))
report=dict(schema="heptatorch.cross224.actual-cold-build.v1",status="PREFLIGHT",runtime_qualified=False)
try:
 d=os.statvfs(root);assert d.f_bavail*d.f_frsize>=12<<30
 staged=P("/home/qian-qi/heptatorch-1b03-cross-add224-source-v6")
 assert json.loads((staged/"report.json").read_bytes())["status"]=="PASS_NATIVE_SOURCE_COMPOSITION_ONLY"
 source=staged/"source";aggregate=staged/"composed/aggregate.hepta"
 assert rec(aggregate)["sha256"]=="784fbc8e557298783b9a75fa573fbcc689388a56da650ba465527e44cea25fd9"
 report["source_before"]={str(p.relative_to(source)):rec(p)for p in source.rglob("*")if p.is_file()}
 oldtests=P("/home/qian-qi/heptatorch-1b03-cross217220-gate88-src-v4/tests/cross_family_views_v3")
 report["parent_reader_files"]={str(p.relative_to(oldtests)):rec(p)for p in oldtests.rglob("*")if p.is_file()}
 sys.path.insert(0,str(oldtests));import build_binding
 parent=P("/home/qian-qi/heptatorch-1b03-cross217220-depth2230-v3/cold-a/native/heptatorch")
 report["status"]="COMPLETE_PARENT_BEFORE";save(root/"report.json",report)
 before=build_binding.bind_current(parent.parent/"build.json",parent);save(root/"parent2230-before.json",before)
 fixed=P("/data/heptatorch-1b03-cross217220-gradient2230-v2/cold-a/report.json")
 old=json.loads(fixed.read_bytes());compilers=[P(p)for p,x in old["inputs"].items()if x["sha256"]=="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"];assert len(compilers)==1
 builder=source/"tools/current_runtime/cross_family_add_v1/build.py"
 argv=["/usr/bin/python3.12","-I","-S","-B",str(builder),"--runtime",str(aggregate),
  "--parent-build","/data/heptatorch-1b03-unified2191-build-v1/fresh",
  "--parent-inventory","/data/heptatorch-1b03-unified2191-build-v1/fresh-build-inventory.json",
  "--support",str(source),"--compiler",str(compilers[0]),
  "--linker","/data/heptatorch-1b03-cross217220-image16-v1/tool/generator-session-linker-image16","--output",str(root/"cold-a")]
 report["status"]="COLD_BUILD";save(root/"report.json",report);tick=time.monotonic()
 with(root/"build.stdout").open("xb")as a,(root/"build.stderr").open("xb")as b:
  result=subprocess.run(argv,cwd=root,stdin=subprocess.DEVNULL,stdout=a,stderr=b,timeout=7200,check=False)
 report["process"]=dict(argv=argv,exit_code=result.returncode,elapsed_seconds=time.monotonic()-tick,
  stdout=rec(root/"build.stdout"),stderr=rec(root/"build.stderr"),stdout_EOF=True,stderr_EOF=True)
 save(root/"report.json",report);assert result.returncode==0,report["process"]
 native=json.loads((root/"cold-a/native/build.json").read_bytes());assert native["status"]=="PASS_NATIVE_BUILD_ONLY"and native["functions"]==2280
 report["status"]="COMPLETE_PARENT_AFTER";save(root/"report.json",report)
 after=build_binding.bind_current(parent.parent/"build.json",parent);save(root/"parent2230-after.json",after)
 assert after==before
 assert report["parent_reader_files"]=={str(p.relative_to(oldtests)):rec(p)for p in oldtests.rglob("*")if p.is_file()}
 assert report["source_before"]=={str(p.relative_to(source)):rec(p)for p in source.rglob("*")if p.is_file()}
 report.update(status="PASS_ACTUAL_INDEPENDENT_COLD_BUILD_ONLY",source=rec(root/"cold-a/native/runtime.hepta"),
  binary=rec(root/"cold-a/native/heptatorch"),complete_parent2230_before_after_identical=True,
  complete_parent2191_527_before_after_identical=True,functions=2280,units=native["units_planned"],
  native_application_executed=False,all_source_files_unchanged=True)
except BaseException as ex:report.update(status="FAIL",error=str(ex),traceback=traceback.format_exc());raise
finally:save(root/"report.json",report)
