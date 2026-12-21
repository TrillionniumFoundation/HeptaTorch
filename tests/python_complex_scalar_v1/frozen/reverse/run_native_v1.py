"""Actual HIA execution of the frozen 32 reflected complex-scalar cases."""
import argparse,hashlib,inspect,json,math,operator,os,stat,struct,sys,time,traceback
from fractions import Fraction
from pathlib import Path
R=Path(__file__).resolve().parent
FIXTURE={'bytes': 37951, 'sha256': 'cc571de59dfc1fd01e6b591c1ae2ea1bc5f45f5630d95b067490891b7eda8c80'}
REFERENCE={'bytes': 69969, 'sha256': '39252989f5c308465aba99446d7902b0a432b316cd93df9b90cd6c9103998ed6'}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(d):return (json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink()
 return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 a=physical(p);b=p.read_bytes();assert physical(p)==a;return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
def snapshot(paths):return [dict(path=str(p),physical=physical(p),**pin(read(p))) for p in paths]
def reject_torch(event,args):
 if event=="import" and (args[0]=="torch" or args[0].startswith("torch.")):raise RuntimeError("native test forbids Torch")
def flat(value):
 if isinstance(value,list):return [item for sub in value for item in flat(sub)]
 return [value]
def observe(t):
 m=t.metadata();raw=t.to_bytes();is_complex=m.dtype.name.startswith("complex")
 fmt="f" if m.dtype.name in ("float32","complex64") else "d"
 components=struct.unpack("<"+str(m.numel*(2 if is_complex else 1))+fmt,raw)
 values=[list(components[i:i+2]) for i in range(0,len(components),2)] if is_complex else list(components)
 listed=flat(t.tolist())
 rebuilt=[part for z in listed for part in (z.real,z.imag)] if is_complex else listed
 assert struct.pack("<"+str(len(rebuilt))+fmt,*rebuilt)==raw
 if m.numel==1:
  value=t.item();parts=[value.real,value.imag] if is_complex else [value]
  assert struct.pack("<"+str(len(parts))+fmt,*parts)==raw
 return dict(shape=list(m.shape),strides=list(m.strides),numel=m.numel,dtype=m.dtype.name,
             requires_grad=m.requires_grad,is_leaf=m.is_leaf,incarnation=m.incarnation,
             storage_key=m.storage_id,version_id=m.version_id,version=m.version,
             storage_offset=m.storage_offset_bytes//m.dtype.itemsize,storage_bytes=m.storage_bytes,
             words=raw.hex(),values=values)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ("bindings","image","output","reference"):p.add_argument("--"+name,type=Path,required=True)
 p.add_argument("--expected-image-sha256",required=True);a=p.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 sys.addaudithook(reject_torch)
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 bindings=a.bindings.resolve(strict=True);image=a.image.resolve(strict=True);reference=a.reference.resolve(strict=True)
 raw=read(R/"cases-v1.json");assert pin(raw)==FIXTURE;fixture=json.loads(raw)
 refraw=read(reference);assert pin(refraw)==REFERENCE;references={x["id"]:x for x in json.loads(refraw)}
 image_identity=pin(read(image));assert image_identity["sha256"]==a.expected_image_sha256
 paths=[Path(__file__).resolve(),R/"cases-v1.json",reference,image,Path(sys.executable).resolve(),*sorted((bindings/"heptatorch").glob("*.py"))]
 assert len(paths)==15
 before=snapshot(paths);save(out/"inputs-before.json",enc(before))
 for pth in paths:
  if pth not in (image,Path(sys.executable).resolve()):
   save(out/"executed-source"/("bindings/"+pth.name if pth.parent==bindings/"heptatorch" else pth.name),read(pth))
 sys.path.insert(0,str(bindings));import heptatorch as ht
 assert Path(ht.__file__).resolve()==bindings/"heptatorch/__init__.py"
 assert ht.complex64.value==7 and ht.complex64.itemsize==8 and ht.complex128.value==8 and ht.complex128.itemsize==16
 for name in ("add","sub","mul","div"):assert name in ht.__all__ and str(inspect.signature(getattr(ht,name)))=="(input, other)"
 rows=[];terminals=[];started=time.monotonic();comparisons=0
 for spec in fixture["cases"]:
  d=out/"cases"/spec["id"];row=dict(id=spec["id"],status="PASS",legacy_control_id=spec["legacy_control_id"]);stage="construct"
  with ht.TensorSession(image,expected_sha256=image_identity["sha256"],trace_directory=d) as session:
   try:
    fmt="f" if spec["dtype"]=="float32" else "d";values=[float(Fraction(x)) for x in spec["base_values"]]
    base=session.from_bytes(struct.pack("<"+str(len(values))+fmt,*values),spec["base_shape"],dtype=getattr(ht,spec["dtype"]),requires_grad=False)
    base_before=observe(base);row["base_before"]=base_before
    v=spec["view"];x=base if v is None else base.as_strided(v["shape"],v["strides"],v["offset"])
    input_before=observe(x);row["input_before"]=input_before
    for key in ("shape","strides","storage_offset"):assert input_before[key]==spec["input_geometry"][key]
    for side,observed in (("base_before",base_before),("input_before",input_before)):
     for key in ("shape","strides","numel","dtype","requires_grad","is_leaf","storage_offset","words"):
      assert observed[key]==references[spec["id"]][side][key],(side,key,observed[key],references[spec["id"]][side][key])
      comparisons+=1
    scalar=complex(*[float(Fraction(x)) for x in spec["scalar"]]);stage="forward"
    y=getattr(operator,"truediv" if spec["op"]=="div" else spec["op"])(scalar,x);actual=observe(y);row["output"]=actual;ref=references[spec["id"]]["output"]
    for key,want in (("shape",spec["expected_shape"]),("strides",spec["output_strides"]),("dtype",spec["expected_dtype"]),("storage_offset",0),("requires_grad",False),("is_leaf",True)):
     assert actual[key]==want==ref[key],(key,actual[key],want,ref[key]);comparisons+=2
    assert len(actual["values"])==len(spec["expected_values"])==len(ref["values"])
    tol=spec["comparison_tolerance"]
    for actual_pair,exact_pair,ref_pair in zip(actual["values"],spec["expected_values"],ref["values"],strict=True):
     for value,exact,oracle in zip(actual_pair,exact_pair,ref_pair,strict=True):
      assert math.isfinite(value) and math.isclose(value,float(Fraction(exact)),abs_tol=tol["atol"],rel_tol=tol["rtol"])
      assert math.isclose(value,oracle,abs_tol=tol["atol"],rel_tol=tol["rtol"]);comparisons+=2
    row["output_aliases_base"]=actual["storage_key"]==base_before["storage_key"]
    assert row["output_aliases_base"] is spec["expected_output_aliases_base"] is references[spec["id"]]["output_aliases_base"]
    stage="unchanged";row["base_after"]=observe(base);row["input_after"]=observe(x)
    assert row["base_after"]==base_before and row["input_after"]==input_before
    row["inputs_unchanged"]=True;assert session.audit()
    stage="release";y.release()
    assert observe(base)==base_before and observe(x)==input_before
    if x is not base:x.release()
    base.release();assert session.audit();row["released_and_audited"]=True
   except Exception as error:row.update(status="FAIL",stage=stage,error_type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
   try:assert session.audit();row["audit"]=True
   except Exception as error:row.update(status="FAIL",audit=False,audit_exception=str(error))
  t=json.loads(read(d/"transport.json"))
  assert t["exit_code"]==0 and t["clean_eof"] and t["process_stopped"] and not t["cleanup_errors"] and t["binary_before"]==t["binary_after"]==image_identity
  assert not (d/"stderr.bin").read_bytes() and not (d/"stdout-after-responses.bin").read_bytes()
  terminals.append(dict(id=spec["id"],exit_code=0,clean_eof=True,frames=t["completed_frames"]))
  rows.append(row);save(d/"observation.json",enc(row))
 save(out/"cases-result.json",enc(rows));save(out/"terminals.json",enc(terminals))
 after=snapshot(paths);save(out/"inputs-after.json",enc(after));assert after==before
 failures=[dict(id=x["id"],stage=x.get("stage"),message=x.get("message")) for x in rows if x["status"]!="PASS"]
 report=dict(schema=fixture["schema"],status="FAIL" if failures else "PASS",cases=len(rows),passed=sum(x["status"]=="PASS" for x in rows),failures=failures,comparisons=comparisons,sessions=len(terminals),frames=sum(t["frames"] for t in terminals),image=image_identity,fixture=FIXTURE,reference=REFERENCE,all_declared_inputs_physically_unchanged=True,transport_original_unchanged=True,original_rejection_fixture_edited=False,Torch_executed=False,native_executed=True,source33_qualified=False,original35_qualified=False,default_promoted=False,full_rewrite_complete=False,elapsed_seconds=time.monotonic()-started)
 save(out/"report.json",enc(report));print(json.dumps(report,sort_keys=True),flush=True);return int(bool(failures))
if __name__=="__main__":raise SystemExit(main())
