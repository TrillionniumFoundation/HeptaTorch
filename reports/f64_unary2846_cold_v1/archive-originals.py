#!/usr/bin/env python3
"""Capture every selected original file/directory and independently restore bytes/modes."""
import hashlib,json,os,stat,sys,tarfile
from pathlib import Path
R=Path("/tmp/heptatorch-root-f64-unary-input-runtime-v2")
S=Path("/dev/shm/heptatorch-root-f64-input-unary-candidate-v2/source")
P=Path("/workspace/scratch/26f138161a0c/HeptaTorch-r42-clone-view/parent-project")
T=Path("/workspace/scratch/26f138161a0c/HeptaTorch-r42-clone-view/native2774-paired-v3/native-first/toolchain")
A=Path("/dev/shm/heptatorch-root-restored-combined2806-v2/emitted/aggregate.hepta")
OUT=Path("/dev/shm/heptatorch-root-f64unary2846-cold445-native54-archive-v1")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def stamp(q):
 st=q.lstat();need(not q.is_symlink(),"no original symlinks")
 return tuple(getattr(st,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
def digest(q):
 v=hashlib.sha256();total=0
 with q.open("rb") as f:
  while True:
   b=f.read(1024*1024)
   if not b:break
   total+=len(b);v.update(b)
 return dict(bytes=total,sha256=v.hexdigest())
def save(p,x):
 with p.open("x") as f:f.write(json.dumps(x,sort_keys=True,indent=2)+"\n")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"real isolated archive")
OUT.mkdir()
selected={};directories={}
for tag,root in (("runtime",R),("source",S),("native54",Path("/dev/shm/heptatorch-root-f64unary2846-clone54-v1"))):
 need(root.is_dir(),"complete original root")
 directories[tag]=dict(path=str(root),mode=stat.S_IMODE(root.stat().st_mode))
 for p in sorted(root.rglob("*")):
  rel=tag+"/"+p.relative_to(root).as_posix()
  need(not p.is_symlink(),"ordinary original paths")
  if p.is_dir():directories[rel]=dict(path=str(p),mode=stat.S_IMODE(p.stat().st_mode))
  else:need(p.is_file(),"regular original member");selected[rel]=p
deps=json.loads((S/"build-dependencies.json").read_bytes())
for name in deps["project_inputs"]:selected["project/"+name]=P/name
for name in ("stack-module-compiler","stack-linker-session"):selected["tools/"+name]=T/name
selected["parent/aggregate.hepta"]=A
directories["project"]=dict(path=str(P),mode=stat.S_IMODE(P.stat().st_mode))
directories["tools"]=dict(path=str(T),mode=stat.S_IMODE(T.stat().st_mode))
directories["parent"]=dict(path=str(A.parent),mode=stat.S_IMODE(A.parent.stat().st_mode))
index=[]
for rel,p in sorted(selected.items()):
 st=stamp(p);need(stat.S_ISREG(st[2]) and st[3]==1,"regular single-link original")
 q=digest(p);need(stamp(p)==st,"stable original bytes")
 index.append(dict(member=rel,path=str(p),mode=stat.S_IMODE(st[2]),identity=list(st),**q))
archive=OUT/"complete.tar.xz"
with tarfile.open(archive,"x:xz",preset=3) as tar:
 for rel,d in sorted(directories.items()):
  ti=tar.gettarinfo(d["path"],arcname=rel);ti.mode=stat.S_IMODE(ti.mode);need(ti.isdir() and ti.mode==d["mode"],"whole directory mode");tar.addfile(ti)
 for row in index:
  p=Path(row["path"]);need(stamp(p)==tuple(row["identity"]),"original unchanged before capture")
  with p.open("rb") as f:
   ti=tar.gettarinfo(str(p),arcname=row["member"]);ti.mode=stat.S_IMODE(ti.mode);need(ti.isfile() and ti.size==row["bytes"] and ti.mode==row["mode"],"whole ordinary member metadata");tar.addfile(ti,f)
  need(stamp(p)==tuple(row["identity"]) and digest(p)=={k:row[k] for k in ("bytes","sha256")},"original unchanged after complete capture")
manifest=dict(schema="heptatorch.original-cold-full-tree.v1",files=index,directories=directories,archive=digest(archive),all_original_bytes_and_modes_captured=True,original_execution_reperformed=False,full_pytorch_rewrite_complete=False)
save(OUT/"manifest.json",manifest)
blocked=set(row["path"] for row in index);audit=dict(original_path_open_attempts=0,process_attempts=0,Torch_import_attempts=0)
def observe(event,args):
 if event=="open" and args and isinstance(args[0],(str,bytes,os.PathLike)):
  q=os.fsdecode(args[0])
  if q in blocked:audit["original_path_open_attempts"]+=1;raise RuntimeError("restore may not read an original path")
 if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):audit["process_attempts"]+=1;raise RuntimeError("restore starts no process")
 if event=="import" and args and str(args[0]).split(".")[0]=="torch":audit["Torch_import_attempts"]+=1;raise RuntimeError("restore imports no Torch")
sys.addaudithook(observe)
restored=OUT/"independent-restored";restored.mkdir();seen=set();expected={row["member"]:row for row in index};seen_dirs=set()
with tarfile.open(archive,"r:xz") as tar:
 for ti in tar:
  rel=Path(ti.name);need(not rel.is_absolute() and ".." not in rel.parts and ti.name not in seen and ti.name not in seen_dirs,"unique safe member")
  q=restored/rel
  if ti.isdir():
   need(ti.name in directories and ti.mode==directories[ti.name]["mode"],"complete directory record");q.mkdir(parents=True,exist_ok=True);seen_dirs.add(ti.name);continue
  need(ti.isfile() and ti.name in expected,"all and only regular members");row=expected[ti.name];q.parent.mkdir(parents=True,exist_ok=True)
  need(ti.size==row["bytes"] and ti.mode==row["mode"],"exact original size and mode");v=hashlib.sha256();total=0
  with tar.extractfile(ti) as inp,q.open("xb") as f:
   while True:
    b=inp.read(1024*1024)
    if not b:break
    total+=len(b);v.update(b);f.write(b)
  need(dict(bytes=total,sha256=v.hexdigest())=={k:row[k] for k in ("bytes","sha256")},"full archive member hash")
  os.chmod(q,row["mode"]);need(digest(q)=={k:row[k] for k in ("bytes","sha256")} and stat.S_IMODE(q.stat().st_mode)==row["mode"],"physical restored bytes and mode");seen.add(ti.name)
for rel,d in directories.items():os.chmod(restored/rel,d["mode"]);need(stat.S_IMODE((restored/rel).stat().st_mode)==d["mode"],"physical directory mode")
need(seen==set(expected) and seen_dirs==set(directories) and audit==dict(original_path_open_attempts=0,process_attempts=0,Torch_import_attempts=0),"complete independent restore")
report=dict(schema="heptatorch.original-cold-full-physical-restore.v1",status="PASS_ALL_ORIGINAL_BYTES_MODES_WITHOUT_ORIGINAL_PATH_ACCESS",files=len(index),directories=len(directories),bytes=sum(row["bytes"] for row in index),archive=manifest["archive"],manifest=digest(OUT/"manifest.json"),audit=audit,original_execution_reperformed=False,full_pytorch_rewrite_complete=False)
save(OUT/"verification.json",report);print(json.dumps(report),flush=True)
