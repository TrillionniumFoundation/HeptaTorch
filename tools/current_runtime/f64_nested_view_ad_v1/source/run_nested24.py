"""Frozen ordinary nested F64 as_strided cases; unchanged across old/new images."""
import argparse,hashlib,json,math,os,stat,struct,sys,time,traceback
from pathlib import Path
from fractions import Fraction
R=Path(__file__).resolve().parent
def encoded(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
 return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 before=physical(p);b=p.read_bytes();assert before==physical(p);return b
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
def snapshot(paths):return[dict(path=str(p),physical=physical(p),**pin(read(p)))for p in paths]
def pack(values):return struct.pack("<"+str(len(values))+"d",*[float(Fraction(v))for v in values])
def observe(t,native):
 if native:
  m=t.metadata();raw=t.to_bytes()
  return dict(shape=list(m.shape),strides=list(m.strides),storage_offset=m.storage_offset_bytes//8,storage=m.storage_id,version=m.version_id,words=raw.hex(),dtype=m.dtype.name,requires_grad=m.requires_grad,is_leaf=m.is_leaf)
 raw=pack(t.detach().reshape(-1).tolist())
 return dict(shape=list(t.shape),strides=list(t.stride()),storage_offset=t.storage_offset(),storage=t.untyped_storage()._cdata,words=raw.hex(),dtype=str(t.dtype).removeprefix("torch."),requires_grad=t.requires_grad,is_leaf=t.is_leaf)
def literal(module,session,native,shape,values,requires=False):
 if native:return session.from_bytes(pack(values),shape,dtype=module.float64,requires_grad=requires)
 return module.tensor([float(Fraction(v))for v in values],dtype=module.float64).reshape(shape).detach().requires_grad_(requires)
def run_case(case,module,session,native):
 row=dict(id=case["id"],status="FAIL");stage="construct";nodes=[];released=set()
 try:
  x=literal(module,session,native,case["base_shape"],case["base_values"],True);nodes.append(x);del x
  if case["clone"]:nodes.append(nodes[0].clone())
  for geometry in case["views"]:
   nodes.append(nodes[-1].as_strided(geometry["shape"],geometry["strides"],geometry["offset"]))
  stage="forward";original=[observe(t,native)for t in nodes];row["forward"]=original
  for index,(actual,want)in enumerate(zip(original,case["nodes"])):
   assert actual["shape"]==want["shape"]and actual["strides"]==want["strides"]and actual["storage_offset"]==want["offset"],(index,"geometry",actual,want)
   assert actual["words"]==pack(want["values"]).hex()and actual["dtype"]=="float64"and actual["requires_grad"]and actual["is_leaf"]==(index==0)
   assert actual["storage"]==original[want["storage_group"]]["storage"]
   if native:assert actual["version"]==original[want["storage_group"]]["version"]
   if index:nodes[index].retain_grad()
  row["forward_aliases_valid"]=True
  stage="release"
  for index in case["release"]:
   if native:nodes[index].release()
   nodes[index]=None;released.add(index)
   if native:assert session.audit()
  row["released"]=sorted(released)
  seed=literal(module,session,native,case["nodes"][-1]["shape"],case["seed"]);seed_before=observe(seed,native)
  row["gradients"]=[]
  for repeat in range(case["repeats"]):
   stage="backward";nodes[-1].backward(seed,retain_graph=repeat+1<case["repeats"])
   stage="gradients";observations=[]
   for index,node in enumerate(nodes):
    if node is None:observations.append(None);continue
    grad=node.grad;assert grad is not None,(index,"missing gradient")
    actual=observe(grad,native);want=case["gradients"][repeat][index]
    assert actual["shape"]==case["nodes"][index]["shape"],(index,"gradient shape")
    assert actual["words"]==pack(want).hex(),(index,"gradient values",actual["words"],pack(want).hex())
    assert actual["dtype"]=="float64"and not actual["requires_grad"]and actual["is_leaf"],(index,"gradient flags")
    observations.append(actual)
   row["gradients"].append(observations)
   assert observe(seed,native)==seed_before
   for index,node in enumerate(nodes):
    if node is not None:assert observe(node,native)==original[index],(index,"input changed")
   if native:assert session.audit()
  row.update(status="PASS",seed_unchanged=True,live_values_unchanged=True)
 except Exception as error:
  row.update(stage=stage,exception=type(error).__name__,message=str(error),traceback=traceback.format_exc())
 return row
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False)
 parser.add_argument("--backend",choices=["native","torch"],required=True);parser.add_argument("--output",type=Path,required=True);parser.add_argument("--image-profile",type=Path)
 args=parser.parse_args();native=args.backend=="native";out=args.output;out.mkdir(parents=True,exist_ok=False)
 assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
 raw=read(R/"cases-v1.json");expected=json.loads(read(R/"fixture-pin.json"));assert pin(raw)==expected
 fixture=json.loads(raw);paths=[Path(__file__).resolve(),R/"cases-v1.json",R/"fixture-pin.json",Path(sys.executable).resolve()]
 lock_fd=None
 if native:
  assert sys.flags.no_site and args.image_profile is not None
  profile=json.loads(read(args.image_profile));assert profile["fixture"]==expected
  image=Path(profile["path"]);assert pin(read(image))==profile["image"]
  def forbid(event,items):
   if event=="import"and(items[0]=="torch"or items[0].startswith("torch.")):raise RuntimeError("native cases forbid importing Torch")
  sys.addaudithook(forbid);bindings=R/"bindings/python";sys.path.insert(0,str(bindings));import heptatorch as module
  assert Path(module.__file__).resolve()==bindings/"heptatorch/__init__.py"
  paths +=[args.image_profile,image,*sorted((bindings/"heptatorch").glob("*.py"))]
 else:
  import fcntl
  assert pin(read(Path(sys.executable).resolve()))==dict(bytes=32185208,sha256="56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574")
  lock=Path("/var/tmp/HeptaTorch-torch215-finite-oracle-v1.lock")
  lock_fd=os.open(lock,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW);st=os.fstat(lock_fd)
  assert stat.S_ISREG(st.st_mode)and st.st_nlink==1 and stat.S_IMODE(st.st_mode)==0o600
  fcntl.flock(lock_fd,fcntl.LOCK_EX)
  write(out/"finite-lock.json",encoded(dict(path=str(lock),physical=physical(lock),original35_strict_lock=False)))
  import torch as module
  assert module.__version__=="2.15.0+cpu"and module.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
  assert pin(read(Path(module.__file__).resolve()))["sha256"]=="7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db"
  assert pin(read(Path(module._C.__file__).resolve()))["sha256"]=="b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0"
  paths +=[Path(module.__file__).resolve(),Path(module._C.__file__).resolve()]
 before=snapshot(paths);write(out/"inputs-before.json",encoded(before))
 for p in paths:
  if p.suffix==".py"and p.is_relative_to(R):write(out/"executed-source"/p.relative_to(R),read(p))
 started=time.monotonic();rows=[];terminals=[]
 for case in fixture["cases"]:
  d=out/"cases"/case["id"]
  if native:
   with module.TensorSession(image,expected_sha256=profile["image"]["sha256"],trace_directory=d)as session:
    row=run_case(case,module,session,True)
    try:assert session.audit();row["audit"]=True
    except Exception as error:row.update(status="FAIL",audit=False,audit_error=str(error))
   transport=json.loads(read(d/"transport.json"))
   assert transport["exit_code"]==0 and transport["clean_eof"]and transport["process_stopped"]and not transport["cleanup_errors"]
   assert transport["binary_before"]==transport["binary_after"]==profile["image"]
   terminals.append(dict(id=case["id"],exit_code=0,clean_eof=True,frames=transport["completed_frames"]))
  else:row=run_case(case,module,None,False)
  write(d/"observation.json",encoded(row));rows.append(row)
 write(out/"cases-result.json",encoded(rows))
 after=snapshot(paths);write(out/"inputs-after.json",encoded(after));assert before==after
 failures=[dict(id=r["id"],stage=r.get("stage"),exception=r.get("exception"),message=r.get("message"))for r in rows if r["status"]!="PASS"]
 report=dict(status="FAIL"if failures else"PASS",backend=args.backend,cases=len(rows),passed=sum(r["status"]=="PASS"for r in rows),failures=failures,fixture=expected,all_inputs_physically_unchanged=True,
             elapsed_seconds=time.monotonic()-started,terminals=terminals,sessions=len(terminals),frames=sum(t["frames"]for t in terminals),source33_qualified=False,original35_qualified=False,default_promoted=False,full_rewrite_complete=False,
             torch_version=None if native else module.__version__,torch_git_version=None if native else module.version.git_version)
 write(out/"report.json",encoded(report));print(json.dumps({k:v for k,v in report.items()if k!="terminals"},sort_keys=True),flush=True)
 if lock_fd is not None:
  assert physical(lock)[:2]==[st.st_dev,st.st_ino];fcntl.flock(lock_fd,fcntl.LOCK_UN);os.close(lock_fd)
 return int(bool(failures))
if __name__=="__main__":raise SystemExit(main())
