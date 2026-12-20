"""Run frozen selection cases on native HIA or a fixed installed Torch reference."""
import argparse,hashlib,inspect,json,math,os,stat,struct,sys,time,traceback
from fractions import Fraction
from pathlib import Path
R=Path(__file__).resolve().parent
IMAGE=Path("/var/tmp/HeptaTorch-numeric-f64-binary-v1/cold-candidate-v2-v1/native/heptatorch")
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ph(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
 return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 a=ph(p);b=p.read_bytes();assert a==ph(p);return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
def snapshot(paths):return[dict(path=str(p),physical=ph(p),**pin(read(p)))for p in paths]
def val(v):return float(Fraction(v))if isinstance(v,str)else v
FORMATS={"float32":"f","float64":"d","int64":"q","bool":"?"}
def packed(values,dtype):return struct.pack("<"+str(len(values))+FORMATS[dtype],*[val(v)for v in values])
def observe(t,native):
 if native:
  m=t.metadata();raw=t.to_bytes();dtype=m.dtype.name
  return dict(shape=list(m.shape),strides=list(m.strides),dtype=dtype,requires_grad=m.requires_grad,is_leaf=m.is_leaf,
              storage_key=m.storage_id,version_key=m.version_id,storage_offset=m.storage_offset_bytes//m.dtype.itemsize,
              words=raw.hex(),values=list(struct.unpack("<"+str(m.numel)+FORMATS[dtype],raw)))
 dtype=str(t.dtype).removeprefix("torch.");values=t.detach().reshape(-1).tolist()
 return dict(shape=list(t.shape),strides=list(t.stride()),dtype=dtype,requires_grad=t.requires_grad,is_leaf=t.is_leaf,
             storage_key=t.untyped_storage()._cdata,storage_offset=t.storage_offset(),words=packed(values,dtype).hex(),values=values)
def literal(module,session,native,dtype,shape,values,requires=False):
 if native:return session.from_bytes(packed(values,dtype),shape,dtype=getattr(module,dtype),requires_grad=requires)
 return module.tensor([val(v)for v in values],dtype=getattr(module,dtype)).reshape(shape).detach().requires_grad_(requires)
def arguments(args,module,session,native):
 out=[]
 for a in args:
  if isinstance(a,dict):
   out.append(literal(module,session,native,a["dtype"],a["shape"],[a["tensor"]],False))
  else:out.append(a)
 return out
def process_case(spec,module,session,native):
 row=dict(id=spec["id"],status="PASS");stage="construct"
 try:
  dtype=spec["dtype"];base=literal(module,session,native,dtype,spec["base_shape"],spec["base_values"],spec["requires_grad"])
  before=observe(base,native);row["base_before"]=before
  view=spec["view"];input=base.as_strided(view["shape"],view["strides"],view["offset"])if view else base
  row["input_before"]=observe(input,native)
  expected=spec["input_geometry"];assert all(row["input_before"][k]==expected[k if k!="storage_offset"else"offset"]for k in("shape","strides","storage_offset"))
  args=arguments(spec["args"],module,session,native)
  stage="forward"
  result=getattr(input,spec["op"])(*args)if spec["style"]=="method"else getattr(module,spec["op"])(input,*args)
  if spec["op"]=="unbind":assert type(result)is tuple;outputs=list(result)
  else:outputs=[result]
  assert len(outputs)==len(spec["expected_outputs"])
  row["outputs"]=[]
  for output,want in zip(outputs,spec["expected_outputs"]):
   o=observe(output,native);row["outputs"].append(o)
   for k in("shape","strides","storage_offset"):assert o[k]==want[k],(k,o[k],want[k])
   assert o["dtype"]==dtype and o["words"]==packed(want["values"],dtype).hex()
   assert o["requires_grad"]==spec["requires_grad"]and o["is_leaf"]==(not spec["requires_grad"])
   assert o["storage_key"]==before["storage_key"]
   if native:assert o["version_key"]==before["version_key"]
  row["all_outputs_alias_base"]=True
  if spec["release_input"]:
   assert input is not base
   if native:input.release()
   del input;row["intermediate_input_released"]=True
  if spec["requires_grad"]and outputs:
   stage="retain";seeds=[]
   for output,want in zip(outputs,spec["expected_outputs"]):
    output.retain_grad();seeds.append(literal(module,session,native,dtype,want["shape"],want["seed"],False))
   seed_before=[observe(t,native)for t in seeds];stage="backward"
   for j,(output,seed)in enumerate(zip(outputs,seeds)):output.backward(seed,retain_graph=j+1<len(outputs))
   stage="gradients";g=base.grad;assert g is not None;row["base_gradient"]=observe(g,native)
   assert row["base_gradient"]["shape"]==spec["base_shape"]and row["base_gradient"]["words"]==packed(spec["expected_base_gradient"],dtype).hex()
   row["retained_gradients"]=[]
   for output,want in zip(outputs,spec["expected_outputs"]):
    grad=output.grad;assert grad is not None;o=observe(grad,native);row["retained_gradients"].append(o)
    assert o["shape"]==want["shape"]and o["words"]==packed(want["seed"],dtype).hex()
   assert [observe(t,native)for t in seeds]==seed_before;row["seeds_unchanged"]=True
  else:assert base.grad is None;row["base_gradient"]=None
  stage="unchanged";assert observe(base,native)==before
  assert [observe(t,native)for t in outputs]==row["outputs"];row["base_and_outputs_unchanged"]=True
 except Exception as error:
  row.update(status="FAIL",stage=stage,exception=type(error).__name__,message=str(error),traceback=traceback.format_exc())
 return row
def process_control(spec,module,session,native):
 row=dict(id=spec["id"],status="FAIL",expected_outcome=spec["expected_outcome"]);shape=spec["shape"]
 x=literal(module,session,native,"float32",shape,[0]*math.prod(shape),False)
 args=arguments(spec["args"],module,session,native)
 try:
  y=getattr(module,spec["op"])(object()if spec["bad_input"]else x,*args)
  row.update(outcome="returned",returned=[observe(t,native)for t in y]if isinstance(y,tuple)else observe(y,native))
 except Exception as error:
  row.update(status="PASS",outcome="exception",exception=type(error).__name__,message=str(error))
 return row
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument("--backend",choices=("native","torch"),required=True)
 parser.add_argument("--output",type=Path,required=True);parser.add_argument("--image-profile",type=Path);args=parser.parse_args()
 native=args.backend=="native";out=args.output;out.mkdir(parents=True,exist_ok=False)
 assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
 raw=read(R/"cases-v1.json");assert pin(raw)=={"bytes":157940,"sha256":"cd99a6c049a92c186f924c221d72170c58e73dee6de252a4656b0bc55a68c536"}
 fixture=json.loads(raw);base_paths=[Path(__file__).resolve(),R/"cases-v1.json",Path(sys.executable).resolve()]
 image_path=IMAGE;image_identity=fixture["image"]
 if args.image_profile is not None:
  assert native
  profile_raw=read(args.image_profile);profile=json.loads(profile_raw)
  assert profile["baseline_image"]==fixture["image"]and profile["frozen_fixture"]==pin(raw)
  image_path=Path(profile["path"]);image_identity=profile["image"];base_paths.append(args.image_profile)
 lock_fd=None
 if native:
  assert sys.flags.no_site
  def forbid(event,items):
   if event=="import"and(items[0]=="torch"or items[0].startswith("torch.")):raise RuntimeError("native test forbids Torch")
  sys.addaudithook(forbid)
  assert pin(read(image_path))==image_identity
  bindings=R/"bindings/python";sys.path.insert(0,str(bindings));import heptatorch as module
  assert Path(module.__file__).resolve()==bindings/"heptatorch/__init__.py"
  paths=base_paths+[image_path,*sorted((bindings/"heptatorch").glob("*.py"))]
 else:
  import fcntl
  assert pin(read(Path(sys.executable).resolve()))==dict(bytes=32185208,sha256="56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574")
  lock=Path("/var/tmp/HeptaTorch-torch215-finite-oracle-v1.lock")
  lock_fd=os.open(lock,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW);st=os.fstat(lock_fd)
  assert stat.S_ISREG(st.st_mode)and st.st_nlink==1 and stat.S_IMODE(st.st_mode)==0o600
  fcntl.flock(lock_fd,fcntl.LOCK_EX)
  save(out/"finite-lock.json",enc(dict(path=str(lock),physical=ph(lock),original35_strict_lock=False)))
  import torch as module
  assert module.__version__=="2.15.0+cpu"and module.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
  assert pin(read(Path(module.__file__).resolve()))["sha256"]=="7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db"
  assert pin(read(Path(module._C.__file__).resolve()))["sha256"]=="b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0"
  paths=base_paths+[Path(module.__file__).resolve(),Path(module._C.__file__).resolve()]
 before=snapshot(paths);save(out/"inputs-before.json",enc(before))
 for p in paths:
  if p.suffix==".py"and str(p).startswith(str(R)+"/"):save(out/"executed-source"/p.relative_to(R),read(p))
 rows=[];controls=[];terminals=[];at=time.monotonic()
 for kind,specs,fn,collection in(("cases",fixture["cases"],process_case,rows),("controls",fixture["controls"],process_control,controls)):
  for spec in specs:
   d=out/kind/spec["id"]
   if native:
    with module.TensorSession(image_path,expected_sha256=image_identity["sha256"],trace_directory=d)as session:
     row=fn(spec,module,session,True)
     try:assert session.audit();row["audit"]=True
     except Exception as error:row.update(status="FAIL",audit=False,audit_exception=str(error))
    t=json.loads(read(d/"transport.json"))
    assert t["exit_code"]==0 and t["clean_eof"]and t["process_stopped"]and not t["cleanup_errors"]
    assert t["binary_before"]==t["binary_after"]==image_identity
    terminals.append(dict(id=spec["id"],exit_code=0,clean_eof=True,frames=t["completed_frames"]))
   else:row=fn(spec,module,None,False)
   save(d/"observation.json",enc(row));collection.append(row)
 save(out/"cases-result.json",enc(rows));save(out/"controls-result.json",enc(controls))
 after=snapshot(paths);save(out/"inputs-after.json",enc(after));assert before==after
 failures=[dict(id=r["id"],stage=r.get("stage"),exception=r.get("exception"),message=r.get("message"),outcome=r.get("outcome"))for r in rows+controls if r["status"]!="PASS"]
 report=dict(status="FAIL"if failures else"PASS",backend=args.backend,cases=len(rows),passed_cases=sum(x["status"]=="PASS"for x in rows),controls=len(controls),passed_controls=sum(x["status"]=="PASS"for x in controls),
             failures=failures,sessions=len(terminals),frames=sum(t["frames"]for t in terminals),terminals=terminals,fixture=pin(raw),all_inputs_physically_unchanged=True,
             native_image=image_identity if native else None,torch_version=None if native else module.__version__,torch_git_version=None if native else module.version.git_version,
             complete_installed_distribution_qualified=False,source33_qualified=False,original35_qualified=False,default_promoted=False,full_rewrite_complete=False,elapsed_seconds=time.monotonic()-at)
 save(out/"report.json",enc(report));print(json.dumps({k:v for k,v in report.items()if k!="terminals"},sort_keys=True),flush=True)
 if lock_fd is not None:
  assert ph(lock)[:2]==[st.st_dev,st.st_ino];fcntl.flock(lock_fd,fcntl.LOCK_UN);os.close(lock_fd)
 return int(bool(failures))
if __name__=="__main__":raise SystemExit(main())
