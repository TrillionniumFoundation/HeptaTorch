"""Frozen rank 0..4 complex construction and existing refusal contract."""
import argparse,fcntl,hashlib,json,math,os,stat,struct,sys,time,traceback
from pathlib import Path
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 return [s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def read(p):
 before=physical(p);b=p.read_bytes();assert physical(p)==before;return b,dict(**pin(b),physical=before)
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
def raw_for(spec):
 block=bytes.fromhex(spec["pattern_words"]);n=math.prod(spec["shape"]);width=8 if spec["dtype"]=="complex64"else 16
 return (block*((n*width+len(block)-1)//len(block)))[:n*width]
def nested(values,shape):
 it=iter(values)
 def build(s):return next(it)if not s else[build(s[1:])for _ in range(s[0])]
 return build(shape)
def values_for(raw,dtype):
 return [complex(*p)for p in struct.iter_unpack("<ff"if dtype=="complex64"else"<dd",raw)]
def metadata_native(x):
 m=x.metadata();b=x.to_bytes()
 return dict(shape=list(m.shape),strides=list(m.strides),numel=m.numel,dtype=m.dtype.name,requires_grad=m.requires_grad,is_leaf=m.is_leaf,
 storage_offset=m.storage_offset_bytes//m.dtype.itemsize,storage_bytes=m.storage_bytes,storage_id=m.storage_id,version=m.version,words=b.hex(),raw=pin(b))
def metadata_torch(x,torch):
 b=bytes(x.detach().reshape(-1).contiguous().view(torch.uint8).tolist())
 return dict(shape=list(x.shape),strides=list(x.stride()),numel=x.numel(),dtype=str(x.dtype).removeprefix("torch."),requires_grad=x.requires_grad,is_leaf=x.is_leaf,
 storage_offset=x.storage_offset(),storage_bytes=x.untyped_storage().nbytes(),storage_id=x.untyped_storage()._cdata,version=x._version,words=b.hex(),raw=pin(b))
def make_native(spec,session,ht):
 raw=raw_for(spec);shape=tuple(spec["shape"]);dtype=getattr(ht,spec["dtype"]);method=spec["method"]
 if method=="wire":
  from heptatorch._native import Payload
  config=struct.pack("<8Q",len(shape),0,*(shape+(0,)*(4-len(shape))),160,len(raw))
  return session._wrap(session.native.command(97,dtype.value,Payload(config+raw)))
 if method=="from_bytes":return session.from_bytes(raw,shape,dtype=dtype)
 if method in("tensor","inferred","real_tensor"):
  values=values_for(raw,spec["dtype"])
  if method=="real_tensor":values=[v.real for v in values]
  return session.tensor(nested(values,shape),**({}if method=="inferred"else dict(dtype=dtype)))
 if method=="full":return session.full(shape,values_for(bytes.fromhex(spec["pattern_words"]),spec["dtype"])[0],dtype=dtype)
 return getattr(session,method)(shape,dtype=dtype)
def make_torch(spec,torch):
 raw=raw_for(spec);shape=tuple(spec["shape"]);dtype=getattr(torch,spec["dtype"]);method=spec["method"]
 if method in("wire","from_bytes"):
  return torch.frombuffer(bytearray(raw),dtype=dtype).clone().reshape(shape)if raw else torch.empty(shape,dtype=dtype)
 if method in("tensor","inferred","real_tensor"):
  values=values_for(raw,spec["dtype"])
  if method=="real_tensor":values=[v.real for v in values]
  return torch.tensor(nested(values,shape),**({}if method=="inferred"else dict(dtype=dtype)))
 if method=="full":return torch.full(shape,values_for(bytes.fromhex(spec["pattern_words"]),spec["dtype"])[0],dtype=dtype)
 return getattr(torch,method)(shape,dtype=dtype)
def check_success(spec,first,second):
 expected=raw_for(spec);shape=spec["shape"]
 strides=[];stride=1
 for size in reversed(shape):strides.append(stride);stride*=max(size,1)
 for row in(first,second):
  assert row["shape"]==shape and row["strides"]==list(reversed(strides)),("geometry",spec["id"],row)
  assert row["dtype"]==spec["dtype"]and row["numel"]==math.prod(shape)
  assert row["requires_grad"]is False and row["is_leaf"]is True and row["storage_offset"]==0 and row["version"]==0
  assert row["words"]==expected.hex() and row["raw"]==pin(expected)
 assert first["storage_id"]!=second["storage_id"]
def control(spec,session,ht):
 dtype=getattr(ht,spec["dtype"]);raw=bytes.fromhex(spec["words"]);operation=spec["operation"];row=dict(operation=operation,phase="prepare")
 from heptatorch._native import Payload
 def wire(requires=0):
  config=struct.pack("<8Q",0,requires,0,0,0,0,160,len(raw))
  return session._wrap(session.native.command(97,dtype.value,Payload(config+raw)))
 if operation in("rank5","requires","wire_requires"):
  row["phase"]="target";caught=None
  try:
   if operation=="rank5":session.from_bytes(raw,(1,1,1,1,1),dtype=dtype)
   elif operation=="requires":session.from_bytes(raw,(),dtype=dtype,requires_grad=True)
   else:wire(1)
  except Exception as e:caught=e
  assert caught is not None,"required rejection did not occur"
  row.update(exception=type(caught).__name__,status=getattr(caught,"status",None),message=str(caught))
  assert row["exception"]==spec["exception"] and row["status"]==spec.get("status")
  assert session.audit();row["audit_after"]=True;return row
 x=wire();row["before"]=metadata_native(x);row["phase"]="target";caught=None
 try:
  if operation=="relu":x.relu()
  elif operation=="clone":x.clone()
  elif operation=="reshape":x.reshape(1)
  elif operation=="grad":_=x.grad
  elif operation=="retain":x.retain_grad()
  elif operation=="complex_pair":session.native.command(2,1,session._handle(x),session._handle(x))
  elif operation=="rankn_query":session.native.command(96,session._handle(x),2)
  else:raise AssertionError(operation)
 except Exception as e:caught=e
 assert caught is not None,"required rejection did not occur"
 row.update(exception=type(caught).__name__,status=getattr(caught,"status",None),message=str(caught))
 assert row["exception"]==spec["exception"]and row["status"]==spec.get("status")
 row["after"]=metadata_native(x);assert row["before"]==row["after"]
 assert session.audit();x.release();assert session.audit();row["audit_after"]=True;return row
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--backend",choices=("torch","native"),required=True);ap.add_argument("--fixture",type=Path,required=True)
 ap.add_argument("--profile",type=Path);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
 root=Path(__file__).resolve().parent;plan=json.loads(read(root/"frozen-plan.json")[0]);source=Path(__file__).resolve()
 fixture_raw=read(a.fixture)[0];assert pin(fixture_raw)==plan["fixture"]and pin(read(source)[0])==plan["worker"]
 fixture=json.loads(fixture_raw);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 paths=[source,root/"frozen-plan.json",a.fixture,Path(sys.executable).resolve()];lock_fd=None;torch=None;ht=None;profile=None
 try:
  if a.backend=="torch":
   ref=fixture["reference"];assert pin(read(paths[-1])[0])==dict(bytes=ref["interpreter_bytes"],sha256=ref["interpreter_sha256"])
   lock=Path("/var/tmp/HeptaTorch-torch215-finite-oracle-v1.lock");lock_fd=os.open(lock,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW);ls=os.fstat(lock_fd)
   assert stat.S_ISREG(ls.st_mode)and ls.st_nlink==1 and stat.S_IMODE(ls.st_mode)==0o600;fcntl.flock(lock_fd,fcntl.LOCK_EX)
   save(out/"oracle-lock.json",enc(dict(path=str(lock),dev=ls.st_dev,inode=ls.st_ino,original35_strict_lock=False)))
   import torch
   assert torch.__version__==ref["torch_version"]and torch.version.git_version==ref["torch_git_version"];torch.set_num_threads(1)
   ti=Path(torch.__file__).resolve();tc=Path(torch._C.__file__).resolve()
   assert pin(read(ti)[0])["sha256"]==ref["torch_init_sha256"]and pin(read(tc)[0])["sha256"]==ref["torch_C_sha256"];paths.extend([ti,tc])
  else:
   assert sys.flags.no_site and a.profile is not None
   def forbid(event,args):
    if event=="import"and(args[0]=="torch"or args[0].startswith("torch.")):raise RuntimeError("native worker forbids Torch")
   sys.addaudithook(forbid);profile=json.loads(read(a.profile)[0]);paths.append(a.profile)
   assert profile["fixture"]==plan["fixture"]and profile["worker"]==plan["worker"]
   image=Path(profile["image"]["path"]);assert pin(read(image)[0])=={k:profile["image"][k]for k in("bytes","sha256")};paths.append(image)
   bindings=Path(profile["bindings_root"])
   for name,pinned in profile["bindings"].items():
    p=bindings/"heptatorch"/name;assert pin(read(p)[0])==pinned;paths.append(p)
   sys.path.insert(0,str(bindings));import heptatorch as ht
   assert Path(ht.__file__).resolve()==bindings/"heptatorch/__init__.py"
  before={str(p):read(p)[1]for p in paths};save(out/"inputs-before.json",enc(before))
  for p in(source,root/"frozen-plan.json",a.fixture):save(out/"executed-source"/p.name,read(p)[0])
  if profile is not None:
   save(out/"executed-source/profile.json",read(a.profile)[0])
   for name in profile["bindings"]:save(out/"executed-source/bindings"/name,read(bindings/"heptatorch"/name)[0])
  rows=[];terminals=[];start=time.monotonic()
  specs=fixture["success_cases"]+(fixture["native_controls"]if ht is not None else[])
  for spec in specs:
   directory=out/"cases"/spec["id"];row=dict(id=spec["id"],category="control"if"operation"in spec else"construction",status="PASS")
   if torch is not None:
    try:
     x=make_torch(spec,torch);y=make_torch(spec,torch);row["first"]=metadata_torch(x,torch);row["second"]=metadata_torch(y,torch)
     check_success(spec,row["first"],row["second"]);del x
     row["survivor"]=metadata_torch(y,torch);assert row["survivor"]==row["second"];del y
    except Exception as e:row.update(status="FAIL",exception=type(e).__name__,message=str(e),traceback=traceback.format_exc())
   else:
    with ht.TensorSession(image,expected_sha256=profile["image"]["sha256"],trace_directory=directory)as session:
     try:
      if "operation"in spec:row["control"]=control(spec,session,ht)
      else:
       x=make_native(spec,session,ht);y=make_native(spec,session,ht);row["first"]=metadata_native(x);row["second"]=metadata_native(y)
       check_success(spec,row["first"],row["second"]);raw=raw_for(spec)
       if math.prod(spec["shape"])<=16:
        assert b"".join(struct.pack("<ff"if spec["dtype"]=="complex64"else"<dd",v.real,v.imag)for v in flatten(x.tolist()))==raw
       if math.prod(spec["shape"])==1:
        v=x.item();assert struct.pack("<ff"if spec["dtype"]=="complex64"else"<dd",v.real,v.imag)==raw
       n=math.prod(spec["shape"]);chunks=[]
       for offset,count in sorted(set([(0,min(n,3)),(max(0,n//2-1),min(3,n-max(0,n//2-1))),(n,0)])):
        z=session.native.command(98,session._handle(x),offset,count);width=getattr(ht,spec["dtype"]).itemsize
        assert z.value==count and z.payload==raw[offset*width:(offset+count)*width];chunks.append(dict(start=offset,count=count,words=z.payload.hex()))
       row["chunks"]=chunks;assert session.audit();x.release()
       row["survivor"]=metadata_native(y);assert row["survivor"]==row["second"];y.release();assert session.audit();row["released_and_audited"]=True
     except Exception as e:row.update(status="FAIL",exception=type(e).__name__,message=str(e),traceback=traceback.format_exc())
     try:assert session.audit();row["final_audit"]=True
     except Exception as e:row.update(status="FAIL",audit_error=dict(exception=type(e).__name__,message=str(e)))
    transport=json.loads(read(directory/"transport.json")[0])
    row["terminal"]=dict(exit_code=transport["exit_code"],clean_eof=transport["clean_eof"],process_stopped=transport["process_stopped"],cleanup_errors=transport["cleanup_errors"],frames=transport["completed_frames"])
    assert row["terminal"]["exit_code"]==0 and row["terminal"]["clean_eof"]and row["terminal"]["process_stopped"]and not row["terminal"]["cleanup_errors"]
    assert read(directory/"stderr.bin")[0]==read(directory/"stdout-after-responses.bin")[0]==b""
    terminals.append(dict(id=spec["id"],**row["terminal"]))
   rows.append(row);save(directory/"observation.json",enc(row))
  after={str(p):read(p)[1]for p in paths};save(out/"inputs-after.json",enc(after));assert before==after
  save(out/"cases-result.json",enc(rows));save(out/"terminals.json",enc(terminals))
  failed=[dict(id=r["id"],exception=r.get("exception"),message=r.get("message"))for r in rows if r["status"]!="PASS"]
  report=dict(status="FAIL_FINITE_CONSTRUCTION"if failed else"PASS_FINITE_CONSTRUCTION",backend=a.backend,cases=len(rows),passed=len(rows)-len(failed),failed=len(failed),failures=failed,
   construction_cases=len(fixture["success_cases"]),native_controls=len(fixture["native_controls"])if ht is not None else 0,frames=sum(r["frames"]for r in terminals),native_sessions=len(terminals),
   fixture=pin(fixture_raw),worker=pin(read(source)[0]),image=profile["image"]if profile else None,source_sha256=profile["source_sha256"]if profile else None,inputs_unchanged=True,
   native_executed=ht is not None,torch_executed=torch is not None,scope="rank0..4,noAD,CPU,request bounded complex64/128 construction",
   source33_qualified=False,original35_qualified=False,default_promoted=False,full_rewrite_complete=False,elapsed_seconds=time.monotonic()-start)
  save(out/"report.json",enc(report));print(json.dumps(report,sort_keys=True),flush=True);return int(bool(failed))
 finally:
  if lock_fd is not None:fcntl.flock(lock_fd,fcntl.LOCK_UN);os.close(lock_fd)
def flatten(value):
 if isinstance(value,(list,tuple)):
  for item in value:yield from flatten(item)
 else:yield value
if __name__=="__main__":raise SystemExit(main())
