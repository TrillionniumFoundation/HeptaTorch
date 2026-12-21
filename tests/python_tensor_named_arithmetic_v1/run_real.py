"""Execute exact-rational binary cases using the HIA native process."""
import argparse,hashlib,inspect,json,math,os,stat,struct,sys,time,traceback
from fractions import Fraction
from pathlib import Path
R=Path(__file__).resolve().parent
ap=argparse.ArgumentParser(allow_abbrev=False)
ap.add_argument("--bindings",type=Path,required=True);ap.add_argument("--binary",type=Path,required=True);ap.add_argument("--output",type=Path,required=True)
args=ap.parse_args();B=args.bindings.resolve();IMAGE_PATH=args.binary.resolve()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ph(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
 return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 a=ph(p);b=p.read_bytes();assert a==ph(p);return b
def snapshot(paths):return[{"path":str(p),"physical":ph(p),**pin(read(p))}for p in paths]
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
def forbid_torch(event,args):
 if event=="import"and(args[0]=="torch"or args[0].startswith("torch.")):raise RuntimeError("HIA-only native test")
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
sys.addaudithook(forbid_torch)
OUT=args.output.resolve();OUT.mkdir(parents=True,exist_ok=False)
fixture_raw=read(R/"inputs/binary32-cases.json");assert pin(fixture_raw)=={"bytes":34187,"sha256":"70bc7258add51cb0cc63c256d396d665b00e663f8a6f6ceee56ee7494136da29"}
fixture=json.loads(fixture_raw);profile=json.loads(read(R/"profile.json"));image=profile["image"];assert pin(read(IMAGE_PATH))==image
selection=json.loads(read(R/"inputs/selection.json"));selected=set(selection["real_binary_ids"]);positional=set(selection["positional_ids"])
assert selected<={c["id"] for c in fixture["cases"]}
for path in sorted((B/"heptatorch").glob("*.py")):assert pin(read(path))==profile["bindings"][path.name]
assert len(list((B/"heptatorch").glob("*.py")))==len(profile["bindings"])==11
paths=[Path(__file__).resolve(),R/"inputs/binary32-cases.json",R/"inputs/selection.json",R/"profile.json",IMAGE_PATH,*sorted((B/"heptatorch").glob("*.py"))]
before=snapshot(paths);save(OUT/"inputs-before.json",enc(before))
for p in paths:
 if p!=IMAGE_PATH:save(OUT/"executed-source"/("bindings/"+p.name if p.parent==B/"heptatorch"else p.name),read(p))
sys.path.insert(0,str(B));import heptatorch as ht
assert Path(ht.__file__).resolve()==B/"heptatorch/__init__.py"
exports=[]
for name in fixture["functions"]:
 fn=getattr(ht.Tensor,name);assert str(inspect.signature(fn))=="(self, other)"
 exports.append({"name":name,"signature":str(inspect.signature(fn)),"exported":True})
save(OUT/"exports.json",enc(exports))
def numbers(xs):return[float(Fraction(x))for x in xs]
def literal(session,dtype,shape,values,requires=True):
 fmt="f"if dtype=="float32"else"d";vals=numbers(values)
 return session.from_bytes(struct.pack("<"+str(len(vals))+fmt,*vals),shape,dtype=getattr(ht,dtype),requires_grad=requires)
def observe(t):
 m=t.metadata();raw=t.to_bytes()
 return{"shape":list(m.shape),"strides":list(m.strides),"dtype":m.dtype.name,"requires_grad":m.requires_grad,
 "is_leaf":m.is_leaf,"storage_id":m.storage_id,"storage_offset_bytes":m.storage_offset_bytes,"words":raw.hex(),
 "values":list(struct.unpack("<"+str(len(raw)//m.dtype.itemsize)+m.dtype.format,raw))}
def compare(actual,expected,dtype):
 tol=3e-6 if dtype=="float32"else 1e-13
 assert len(actual)==len(expected)
 for a,b in zip(actual,numbers(expected)):assert math.isclose(a,b,abs_tol=tol,rel_tol=tol),(a,b,dtype)
rows=[];terminals=[];at=time.monotonic()
def terminal(d,id):
 t=json.loads(read(d/"transport.json"));assert t["exit_code"]==0 and t["clean_eof"]and t["process_stopped"]and not t["cleanup_errors"]
 assert t["binary_before"]==t["binary_after"]==image
 terminals.append({"id":id,"exit_code":0,"clean_eof":True,"frames":t["completed_frames"]})
for case in fixture["cases"]:
 if case["id"]not in selected:continue
 d=OUT/"cases"/case["id"];row={"id":case["id"],"status":"PASS"};stage="construct"
 with ht.TensorSession(IMAGE_PATH,expected_sha256=image["sha256"],trace_directory=d)as session:
  try:
   x=literal(session,case["dtype"],case["input"]["shape"],case["input"]["values"]);x_before=observe(x)
   xv=x.transpose(0,1)if case["input"]["transpose"]else x
   if case["other"]["scalar"]is not None:y=case["other"]["scalar"];y_before=None
   else:y=literal(session,case["dtype"],case["other"]["shape"],case["other"]["values"]);y_before=observe(y)
   stage="forward";z=(getattr(xv,case["op"])(y)if case["id"]in positional else getattr(xv,case["op"])(other=y));o=observe(z);row["output"]=o
   assert o["shape"]==case["output_shape"]and o["dtype"]==case["dtype"];compare(o["values"],case["expected_values"],case["dtype"])
   assert o["requires_grad"]and not o["is_leaf"]
   stage="retain-gradient";z.retain_grad()
   seed=literal(session,case["dtype"],case["output_shape"],case["seed"],False);seed_before=observe(seed)
   stage="backward";z.backward(seed)
   stage="input-gradient";gx=x.grad;assert gx is not None;ox=observe(gx);row["input_gradient"]=ox
   assert ox["shape"]==case["input"]["shape"];compare(ox["values"],case["expected_input_gradient"],case["dtype"])
   if y_before is not None:
    stage="other-gradient";gy=y.grad;assert gy is not None;oy=observe(gy);row["other_gradient"]=oy
    assert oy["shape"]==case["other"]["shape"];compare(oy["values"],case["expected_other_gradient"],case["dtype"])
    assert observe(y)==y_before
   stage="retained-output-gradient";gz=z.grad;assert gz is not None;oz=observe(gz);row["output_gradient"]=oz
   assert oz["shape"]==case["output_shape"];compare(oz["values"],case["seed"],case["dtype"])
   stage="input-seed-unchanged";assert observe(x)==x_before and observe(seed)==seed_before
   row["inputs_and_seed_unchanged"]=True
  except Exception as error:row.update(status="FAIL",stage=stage,exception=type(error).__name__,message=str(error),traceback=traceback.format_exc())
  try:assert session.audit();row["audit"]=True
  except Exception as error:row.update(status="FAIL",audit=False,audit_exception=str(error))
 terminal(d,case["id"]);save(d/"observation.json",enc(row));rows.append(row)
probes=[]
for case in []:  # The original twelve-control population is not rerun.
 d=OUT/"probes"/case["id"];row={"id":case["id"],"status":"FAIL"}
 with ht.TensorSession(IMAGE_PATH,expected_sha256=image["sha256"],trace_directory=d)as session:
  x=session.tensor([1.,2.])
  args=(object(),x)if case["kind"]=="bad_input"else(x,[1,2])if case["kind"]=="bad_other_list"else(x,1+2j)
  try:getattr(ht,case["op"])(*args)
  except Exception as error:row.update(status="PASS"if type(error).__name__==case["exception"]else"FAIL",exception=type(error).__name__,message=str(error))
  assert session.audit()
 terminal(d,case["id"]);save(d/"observation.json",enc(row));probes.append(row)
save(OUT/"cases-result.json",enc(rows));save(OUT/"probes-result.json",enc(probes))
after=snapshot(paths);save(OUT/"inputs-after.json",enc(after));assert before==after
failures=[{"id":r["id"],"stage":r.get("stage"),"message":r.get("message")}for r in rows+probes if r["status"]!="PASS"]
report={"status":"FAIL"if failures else"PASS","cases":len(rows),"passed_cases":sum(r["status"]=="PASS"for r in rows),"controls":len(probes),
"passed_controls":sum(r["status"]=="PASS"for r in probes),"failures":failures,"sessions":len(terminals),"frames":sum(t["frames"]for t in terminals),
"terminals":terminals,"image":image,"fixture":pin(fixture_raw),"all_inputs_physically_unchanged":True,"Torch_executed":False,
"new_named_methods_executed":True,"selected_ids":selection["real_binary_ids"],"original_argument_controls_executed":False,"source33_qualified":False,"original35_qualified":False,"default_promoted":False,"full_rewrite_complete":False,"elapsed_seconds":time.monotonic()-at}
save(OUT/"report.json",enc(report));print(json.dumps({k:v for k,v in report.items()if k!="terminals"},sort_keys=True),flush=True)
raise SystemExit(int(bool(failures)))
