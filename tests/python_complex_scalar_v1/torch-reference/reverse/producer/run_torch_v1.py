"""Actual pinned Torch observations for frozen reflected complex-scalar operators."""
import argparse,fcntl,hashlib,json,math,operator,os,stat,struct,sys,time,traceback
from fractions import Fraction
from pathlib import Path
R=Path(__file__).resolve().parent
FIXTURE={'bytes': 37951, 'sha256': 'cc571de59dfc1fd01e6b591c1ae2ea1bc5f45f5630d95b067490891b7eda8c80'}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 before=physical(p);b=p.read_bytes();assert physical(p)==before;return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
def snapshot(paths):return[dict(path=str(p),physical=physical(p),**pin(read(p)))for p in paths]
def observe(t):
 dtype=str(t.dtype).removeprefix("torch.");values=t.detach().reshape(-1).tolist()
 complex_type=dtype.startswith("complex");fmt="f"if dtype in("float32","complex64")else"d"
 components=[v for z in values for v in(z.real,z.imag)]if complex_type else values
 raw=struct.pack("<"+str(len(components))+fmt,*components)
 return dict(shape=list(t.shape),strides=list(t.stride()),dtype=dtype,numel=t.numel(),requires_grad=t.requires_grad,is_leaf=t.is_leaf,storage_key=t.untyped_storage()._cdata,storage_offset=t.storage_offset(),version=t._version,words=raw.hex(),values=[[z.real,z.imag]for z in values]if complex_type else values)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);begun=time.monotonic()
 assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
 raw=read(R/"cases-v1.json");assert pin(raw)==FIXTURE;fixture=json.loads(raw);ref=fixture["reference"]
 executable=Path(sys.executable).resolve(strict=True)
 assert pin(read(executable))==dict(bytes=ref["interpreter_bytes"],sha256=ref["interpreter_sha256"])
 lock=Path("/var/tmp/HeptaTorch-torch215-finite-oracle-v1.lock")
 fd=os.open(lock,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW);ls=os.fstat(fd)
 assert stat.S_ISREG(ls.st_mode)and ls.st_nlink==1 and stat.S_IMODE(ls.st_mode)==0o600
 fcntl.flock(fd,fcntl.LOCK_EX)
 try:
  save(out/"finite-oracle-lock.json",enc(dict(path=str(lock),physical=physical(lock),original35_strict_lock=False)))
  import torch
  assert torch.__version__==ref["torch_version"]and torch.version.git_version==ref["torch_git_version"]
  ti=Path(torch.__file__).resolve(strict=True);tc=Path(torch._C.__file__).resolve(strict=True)
  assert pin(read(ti))["sha256"]==ref["torch_init_sha256"]and pin(read(tc))["sha256"]==ref["torch_C_sha256"]
  sources=[R/"run_torch_v1.py",R/"build-reverse-cases-v1.py",R/"cases-v1.json",R/"forward-cases-v1.json",R/"forward-torch-runner.py"]
  paths=[*sources,executable,ti,tc];before=snapshot(paths);save(out/"inputs-before.json",enc(before))
  for source in sources:save(out/"executed-source"/source.name,read(source))
  rows=[]
  for spec in fixture["cases"]:
   row=dict(id=spec["id"],status="PASS",legacy_control_id=spec["legacy_control_id"]);stage="construct"
   try:
    base=torch.tensor([float(Fraction(x))for x in spec["base_values"]],dtype=getattr(torch,spec["dtype"])).reshape(spec["base_shape"]).detach()
    assert not base.requires_grad
    base_before=observe(base);row["base_before"]=base_before
    v=spec["view"];x=base if v is None else base.as_strided(v["shape"],v["strides"],v["offset"])
    before_x=observe(x);row["input_before"]=before_x
    assert all(before_x[k]==spec["input_geometry"][k]for k in("shape","strides","storage_offset"))
    scalar=complex(*[float(Fraction(v))for v in spec["scalar"]]);stage="forward"
    y=getattr(operator,"truediv" if spec["op"]=="div" else spec["op"])(scalar,x);observed=observe(y);row["output"]=observed
    for key,expected in [("shape",spec["expected_shape"]),("strides",spec["output_strides"]),("dtype",spec["expected_dtype"]),("storage_offset",0),("requires_grad",False),("is_leaf",True)]:
     assert observed[key]==expected,(key,observed[key],expected)
    assert len(observed["values"])==len(spec["expected_values"])
    tolerance=spec["comparison_tolerance"]
    for actual,want in zip(observed["values"],spec["expected_values"]):
     for value,target in zip(actual,want):
      assert math.isfinite(value)and math.isclose(value,float(Fraction(target)),abs_tol=tolerance["atol"],rel_tol=tolerance["rtol"]),(value,target,tolerance)
    row["output_aliases_base"]=observed["storage_key"]==base_before["storage_key"]
    assert row["output_aliases_base"]is spec["expected_output_aliases_base"]
    stage="unchanged";row["base_after"]=observe(base);row["input_after"]=observe(x)
    assert row["base_after"]==base_before and row["input_after"]==before_x
    row["inputs_unchanged"]=True
   except Exception as error:
    row.update(status="FAIL",stage=stage,error_type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
   rows.append(row);save(out/"cases"/spec["id"]/"observation.json",enc(row))
  save(out/"cases-result.json",enc(rows));after=snapshot(paths);save(out/"inputs-after.json",enc(after));assert after==before
  failures=[dict(id=x["id"],stage=x.get("stage"),message=x.get("message"))for x in rows if x["status"]!="PASS"]
  result=dict(schema=fixture["schema"],status="FAIL"if failures else"PASS",cases=len(rows),passed=sum(x["status"]=="PASS"for x in rows),legacy_positive_cases=sum(x["legacy_control_id"]is not None for x in rows),fixture=FIXTURE,reference_version=torch.__version__,reference_git_version=torch.version.git_version,failures=failures,all_declared_inputs_physically_unchanged=True,original_rejection_fixture_edited=False,complete_installed_distribution_qualified=False,native_executed=False,source33_qualified=False,original35_qualified=False,full_rewrite_complete=False,elapsed_seconds=time.monotonic()-begun)
  save(out/"report.json",enc(result));print(json.dumps(result,sort_keys=True),flush=True)
  return int(bool(failures))
 finally:
  assert physical(lock)[:2]==[ls.st_dev,ls.st_ino]
  fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd)
if __name__=="__main__":raise SystemExit(main())

