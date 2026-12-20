"""Execute the frozen forty-case rational binary and lifetime matrix."""
import hashlib,json,math,os,stat,struct,sys,time,traceback
from fractions import Fraction
from pathlib import Path
R=Path(__file__).resolve().parent
B=R/"work/bindings/python"
IMAGE=Path(sys.argv[1]);IMAGE_PIN={"bytes":int(sys.argv[2]),"sha256":sys.argv[3]}
OUT=Path(sys.argv[4]);OUT.mkdir(parents=True,exist_ok=False)
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
def guard(event,args):
 if event=="import"and(args[0]=="torch"or args[0].startswith("torch.")):raise RuntimeError("Native-only functional execution")
sys.addaudithook(guard)
def sha(b):return hashlib.sha256(b).hexdigest()
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
 return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def pin(p):
 a=physical(p);b=p.read_bytes();assert physical(p)==a
 return{"bytes":len(b),"sha256":sha(b),"physical":a}
def save(p,x):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("x")as f:json.dump(x,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n");f.flush();os.fsync(f.fileno())
fixture_raw=(R/"cases.json").read_bytes();assert sha(fixture_raw)=="d022b276324ea7462bbca274987bd06eb6ae06c18880f9e4cba267b702998503"
fixture=json.loads(fixture_raw);assert fixture["total"]==len(fixture["cases"])==40
assert {k:pin(IMAGE)[k]for k in("bytes","sha256")}==IMAGE_PIN
paths=[Path(__file__).resolve(),R/"cases.json",IMAGE,*sorted((B/"heptatorch").glob("*.py"))]
before={str(p):pin(p)for p in paths};save(OUT/"inputs-before.json",before)
sys.path.insert(0,str(B));import heptatorch as ht
assert Path(ht.__file__).resolve()==B/"heptatorch/__init__.py"
def literal(session,shape,values,requires):
 vals=[float(Fraction(v))for v in values]
 return session.from_bytes(struct.pack("<"+str(len(vals))+"d",*vals),shape,dtype=ht.float64,requires_grad=requires)
def observation(t):
 m=t.metadata();raw=t.to_bytes()
 return{"shape":list(m.shape),"strides":list(m.strides),"dtype":m.dtype.name,"requires_grad":m.requires_grad,"is_leaf":m.is_leaf,"storage_id":m.storage_id,"storage_offset_bytes":m.storage_offset_bytes,"words":raw.hex(),"values":list(struct.unpack("<"+str(len(raw)//8)+"d",raw))}
def equal_values(values,expected,scale=1):
 assert len(values)==len(expected),(len(values),len(expected))
 for a,b in zip(values,expected):
  reference=float(Fraction(b)*scale)
  assert math.isclose(a,reference,abs_tol=1e-13,rel_tol=1e-13),(a,reference)
def gradient(t,shape,values,requires,scale=1):
 g=t.grad
 if not requires:assert g is None;return None
 assert g is not None
 o=observation(g);assert o["shape"]==shape and o["dtype"]=="float64"and not o["requires_grad"]
 equal_values(o["values"],values,scale);return o
rows=[];terminals=[];started=time.monotonic()
for c in fixture["cases"]:
 d=OUT/"cases"/c["id"];row={"id":c["id"],"mode":c["mode"],"status":"FAIL","backward_steps":[]};stage="construct"
 try:
  with ht.TensorSession(IMAGE,expected_sha256=IMAGE_PIN["sha256"],trace_directory=d)as s:
   try:
    x=literal(s,c["x_shape"],c["x_values"],c["x_requires"]);x_before=observation(x)
    xv=x.transpose(0,1)if c["transpose_x"]else x
    y=x if c["shared"]else literal(s,c["y_shape"],c["y_values"],c["y_requires"]);y_before=observation(y)
    stage="forward";z=getattr(ht,c["op"])(xv,y);o=observation(z);row["output"]=o
    assert o["shape"]==c["output_shape"]and o["dtype"]=="float64"and o["requires_grad"]and not o["is_leaf"]
    equal_values(o["values"],c["expected_values"]);z.retain_grad()
    seed=None if c["implicit"]else literal(s,c["output_shape"],c["seed"],False)
    seed_before=observation(seed)if seed is not None else None
    stage="public-release"
    if c["release"]=="parents":
     x.release()
     if y is not x:y.release()
    elif c["release"]=="view":
     assert xv is not x;xv.release();x.release()
    stage="pre-backward-audit";assert s.audit()
    def check_gradients(scale):
     step={"scale":scale}
     if c["release"]is None:step["x_gradient"]=gradient(x,c["x_shape"],c["expected_x_gradient"],c["x_requires"],scale)
     if c["release"]!="parents"and not c["shared"]:step["y_gradient"]=gradient(y,c["y_shape"],c["expected_y_gradient"],c["y_requires"],scale)
     step["retained_output_gradient"]=gradient(z,c["output_shape"],c["seed"],True,scale)
     assert s.audit();step["audit"]=True;row["backward_steps"].append(step)
    stage="backward-first";z.backward(seed,retain_graph=c["repeat"]);check_gradients(1)
    if c["repeat"]:
     stage="backward-second";z.backward(seed);check_gradients(2)
     stage="backward-third"
     if c["op"]in("add","sub"):
      z.backward(seed);check_gradients(3)
     else:
      try:z.backward(seed)
      except Exception as error:
       assert getattr(error,"status",None)==5,(type(error).__name__,str(error))
       row["released_graph_refusal"]={"exception":type(error).__name__,"status":error.status,"message":str(error)}
      else:raise AssertionError("Saved graph unexpectedly remained reusable")
      assert s.audit()
    stage="unchanged-inputs"
    if c["release"]is None:assert observation(x)==x_before
    if c["release"]!="parents"and not c["shared"]:assert observation(y)==y_before
    if seed is not None:assert observation(seed)==seed_before
    stage="output-release";z.release();assert s.audit()
    row.update(status="PASS",stage="complete",inputs_and_seed_unchanged_where_live=True,audit=True)
   except Exception as error:
    row.update(stage=stage,exception=type(error).__name__,message=str(error),traceback=traceback.format_exc())
    try:row["audit_after_failure"]=s.audit()
    except Exception as audit_error:row["audit_error"]=str(audit_error)
 except Exception as context_error:
  row.update(status="FAIL",context_error=traceback.format_exc())
 try:
  t=json.loads((d/"transport.json").read_bytes())
  assert t["exit_code"]==0 and t["clean_eof"]and t["process_stopped"]and not t["cleanup_errors"]
  assert t["binary_before"]==t["binary_after"]==IMAGE_PIN
  terminal={"id":c["id"],"exit_code":0,"clean_eof":True,"frames":t["completed_frames"]}
  terminals.append(terminal);row["transport"]=terminal
 except Exception:
  row.update(status="FAIL",transport_error=traceback.format_exc())
 save(d/"observation.json",row);rows.append(row)
 print(json.dumps({"id":c["id"],"status":row["status"],"stage":row.get("stage")}),flush=True)
after={str(p):pin(p)for p in paths};save(OUT/"inputs-after.json",after);assert before==after
save(OUT/"cases-result.json",rows)
failures=[{"id":r["id"],"stage":r.get("stage"),"message":r.get("message"),"audit_error":r.get("audit_error")}for r in rows if r["status"]!="PASS"]
report={"status":"FAIL"if failures else"PASS","passed":sum(r["status"]=="PASS"for r in rows),"total":40,"sessions":len(terminals),"frames":sum(t["frames"]for t in terminals),"image":IMAGE_PIN,"fixture":{"bytes":len(fixture_raw),"sha256":sha(fixture_raw)},"failures":failures,"all_inputs_physically_unchanged":True,"torch_executed":False,"source33_qualified":False,"original35_qualified":False,"default_promoted":False,"elapsed_seconds":time.monotonic()-started}
save(OUT/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
raise SystemExit(int(bool(failures)))
