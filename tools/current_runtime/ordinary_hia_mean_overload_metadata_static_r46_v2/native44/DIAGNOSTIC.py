#!/usr/bin/env python3
"""Actual HIA mean44 diagnostic against frozen Torch observations; not full qualification."""
import hashlib,json,math,os,pathlib,struct,sys,traceback
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def fp(p):
 h=hashlib.sha256();n=0
 with pathlib.Path(p).open("rb") as f:
  while True:
   b=f.read(1048576)
   if not b:break
   h.update(b);n+=len(b)
 return dict(bytes=n,sha256=h.hexdigest())
def read(e):
 p=pathlib.Path(e["path"]);assert p.is_file() and not p.is_symlink(),str(p);b=p.read_bytes();assert pin(b)=={k:e[k] for k in ("bytes","sha256")},str(p);return b
def atom(x):
 if x is None:return dict(type="NoneType",value=None,repr="None")
 if type(x) is bool:return dict(type="bool",value=x,repr=repr(x))
 if type(x) is int:return dict(type="int",decimal=str(x),repr=repr(x))
 if type(x) is float:return dict(type="float",hex=x.hex(),repr=repr(x))
 if type(x) is str:return dict(type="str",value=x,repr=repr(x))
 if type(x) in (tuple,list):return dict(type=type(x).__name__,items=[atom(z) for z in x],repr=repr(x))
 raise TypeError(type(x).__name__)
def flattened(v):
 if type(v) is list:
  for z in v:yield from flattened(z)
 else:yield v
raw=sys.stdin.buffer.read();q=json.loads(raw);out=pathlib.Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
def put(n,v):
 p=out/n;p.parent.mkdir(parents=True,exist_ok=True);b=v if isinstance(v,bytes) else enc(v)
 with p.open("xb") as f:f.write(b)
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
put("REQUEST.raw.json",raw)
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
assert fp(sys.executable)=={k:q["python"][k] for k in ("bytes","sha256")}
assert q["scope"]=="ordinary_f32_mean44_native_diagnostic_not_qualification"
source=json.loads(read(q["static_index"]));link=json.loads(read(q["link_report"]));native=q["native"];read(native)
assert source["status"]=="MEAN_COMPLETE64_STATIC_COMPOSITION_ONLY" and source["functions"]==4415
assert source["actual_source"] is None and source["actual_cold"] is None and source["actual_native"] is None
assert link["native"]==native and link["source_index"]==q["static_index"] and link["SOURCE_or_full_cold_qualified"] is False
assert link["original14_limits"]==source["original14_limits"] and len(source["original14_limits"])==14
assert native["bytes"]<=source["original14_limits"]["image_bytes"] and link["processes"][0]["exit_code"]==0
assert len(source["client14"])==14
repair=json.loads(read(q["client_repair"]))
assert repair["status"]=="STATIC_CLIENT117_IDEMPOTENT_PUBLICATION_FIX_ONLY"
assert repair["original_static_index"]==q["static_index"] and repair["native"]==native
assert repair["client14_before"]==source["client14"] and repair["changed_functions"]==["AccumulateGrad.variable"]
inverse=json.loads(read(repair["whole_inverse"]))
old_tensor=inverse["whole_before_utf8"].encode();new_tensor=inverse["whole_after_utf8"].encode()
assert old_tensor==read(source["client14"]["heptatorch/_tensor.py"])
assert pin(new_tensor)=={k:repair["client14_after"]["heptatorch/_tensor.py"][k] for k in ("bytes","sha256")}
sub=inverse["substitutions"];assert len(sub)==1
s=sub[0];assert old_tensor.count(s["before"].encode())==1 and new_tensor.count(s["after"].encode())==1
assert old_tensor.replace(s["before"].encode(),s["after"].encode())==new_tensor
assert new_tensor.replace(s["after"].encode(),s["before"].encode())==old_tensor
root=pathlib.Path(q["client_root"]);inputs={}
assert set(repair["client14_after"])==set(source["client14"])
for rel,e in repair["client14_after"].items():
 assert pathlib.Path(e["path"])==root/rel
 data=read(e);inputs[rel]=e
 assert data==(new_tensor if rel=="heptatorch/_tensor.py" else read(source["client14"][rel]))
assert inputs["heptatorch/_tensor.py"]["sha256"]=="9f4b284ac0771a215d70443cab8ddfbd7c37ac97383359cacbbdedceee483d96"
assert inputs["heptatorch/_functional.py"]["sha256"]=="b83dd0fcb255823fda965a8c9a579928b2b9cb0dfb30e42371944c89fcc8024e"
obs=json.loads(read(q["observations"]));assert len(obs["observations"])==44 and obs["qualification"] is False
assert sum(x["status"]=="OBSERVED_RESULT" for x in obs["observations"])==40
assert sum(x["status"]=="OBSERVED_API_EXCEPTION" for x in obs["observations"])==4
assert "torch" not in sys.modules and "heptatorch" not in sys.modules
children=[]
def audit(event,a):
 if event=="import" and (a[0]=="torch" or str(a[0]).startswith("torch.")):raise RuntimeError("No Torch import: frozen observed expectations only")
 if event=="subprocess.Popen":
  assert len(children)==0 and pathlib.Path(a[0])==pathlib.Path(native["path"]) and list(a[1])==[native["path"]],("one explicit native process only",a)
  children.append(dict(executable=a[0],argv=list(a[1]),cwd=a[2],env=a[3]))
 if event in ("os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("no other process/network")
sys.addaudithook(audit)
sys.path.insert(0,str(root))
import heptatorch as ht
assert "torch" not in sys.modules
checks=[];rows=[];session=None;failure=None
def check(label,ok,actual=None,expected=None):
 checks.append(dict(label=label,pass_=bool(ok),actual=actual,expected=expected))
def observe(item):
 case=item["case"];cid=item["id"];shape=item["input_shape"];vals=list(flattened(case["input"]))
 assert len(shape)<=2 and math.prod(shape)==len(vals)
 literal=struct.pack("<"+"f"*len(vals),*vals)
 x=session.from_bytes(literal,shape,dtype=ht.float32,requires_grad=True)
 row=dict(id=cid,api=item["api"],case=case,input_bytes_hex=literal.hex(),input_shape=list(x.shape),input_is_leaf=x.is_leaf,input_requires_grad=x.requires_grad,input_dtype=repr(x.dtype),input_values=atom(x.tolist()),actual_native=True)
 check(cid+"/input-shape",list(x.shape)==shape,list(x.shape),shape)
 check(cid+"/input-values",row["input_values"]==item["input_values"],row["input_values"],item["input_values"])
 check(cid+"/input-flags",x.is_leaf is True and x.requires_grad is True and x.dtype is ht.float32)
 kwargs={}
 if "dim" in case:
  d=case["dim"];kwargs["dim"]=None if d["kind"]=="none" else tuple(d["items"]) if d["kind"]=="tuple" else list(d["items"]) if d["kind"]=="list" else d["value"]
 if "keepdim" in case:kwargs["keepdim"]=case["keepdim"]
 frames_before=session.native._completed
 try:y=x.mean(**kwargs) if item["api"]=="Tensor.mean" else ht.mean(x,**kwargs)
 except Exception as e:
  row.update(status="NATIVE_API_EXCEPTION",exception=dict(type=type(e).__module__+"."+type(e).__qualname__,text=str(e)))
  wanted=item.get("exception")
  check(cid+"/exception-kind",item["status"]=="OBSERVED_API_EXCEPTION" and row["exception"]["type"]==wanted["type"] if wanted else False,row["exception"],wanted)
  check(cid+"/exception-complete-text",item["status"]=="OBSERVED_API_EXCEPTION" and str(e)==wanted["text"] if wanted else False,row["exception"],wanted)
  check(cid+"/no-mean-frame-for-invalid-overload",session.native._completed==frames_before,session.native._completed-frames_before,0)
  return row
 row["status"]="NATIVE_RESULT";check(cid+"/return-kind",item["status"]=="OBSERVED_RESULT")
 if item["status"]!="OBSERVED_RESULT":return row
 row.update(output_shape=list(y.shape),output_dtype=repr(y.dtype),output_requires_grad=y.requires_grad,output_values=atom(y.tolist()),output_bytes_hex=y.to_bytes().hex())
 check(cid+"/output-shape",row["output_shape"]==item["output_shape"],row["output_shape"],item["output_shape"])
 check(cid+"/output-values",row["output_values"]==item["output_values"],row["output_values"],item["output_values"])
 check(cid+"/output-flags",y.requires_grad==item["output_requires_grad"] and y.dtype is ht.float32)
 fn=y.grad_fn
 row.update(grad_fn_name=fn.name(),grad_fn_type=type(fn).__module__+"."+type(fn).__qualname__,saved_names=sorted(n for n in dir(fn) if n.startswith("_saved_")))
 check(cid+"/grad-name",row["grad_fn_name"]==item["grad_fn_name"],row["grad_fn_name"],item["grad_fn_name"])
 check(cid+"/grad-class",type(fn).__name__==item["grad_fn_type"].split(".")[-1],type(fn).__name__,item["grad_fn_type"].split(".")[-1])
 check(cid+"/saved-name-table",row["saved_names"]==item["saved_names"],row["saved_names"],item["saved_names"])
 attrs={}
 for name,expected in item["saved_attributes"].items():
  try:v=getattr(fn,name)
  except Exception as e:
   actual=dict(present=False,exception_type=type(e).__module__+"."+type(e).__qualname__,exception_text=str(e))
   check(cid+"/"+name,actual==expected,actual,expected);attrs[name]=actual
  else:
   actual=dict(present=True,value=atom(v));check(cid+"/"+name,actual==expected,actual,expected);attrs[name]=actual
 row["saved_attributes"]=attrs;edges=fn.next_functions
 check(cid+"/one-parent",len(edges)==len(item["next_functions"])==1,len(edges),1)
 parents=[]
 for k,(parent,index) in enumerate(edges):
  if parent is None:pr=dict(slot=k,is_none=True,input_nr=atom(index))
  else:
   variable=parent.variable
   pr=dict(slot=k,is_none=False,input_nr=atom(index),parent_type=type(parent).__module__+"."+type(parent).__qualname__,parent_name=parent.name(),has_variable=True,variable_is_original_input=variable is x,variable_is_leaf=variable.is_leaf,variable_requires_grad=variable.requires_grad,variable_shape=list(variable.shape),variable_dtype="torch.float32" if variable.dtype is ht.float32 else repr(variable.dtype))
  parents.append(pr)
  expected=item["next_functions"][k] if k<len(item["next_functions"]) else None
  check(cid+"/parent-"+str(k)+"/semantic-fields",expected is not None and {n:v for n,v in pr.items() if n!="parent_type"}=={n:v for n,v in expected.items() if n!="parent_type"},pr,expected)
  check(cid+"/parent-"+str(k)+"/class",expected is not None and not pr["is_none"] and pr["parent_type"].split(".")[-1]==expected["parent_type"].split(".")[-1],pr.get("parent_type"),expected.get("parent_type") if expected else None)
 row["next_functions"]=parents
 return row
try:
 session=ht.TensorSession(native["path"],timeout=10,expected_sha256=native["sha256"],trace_directory=out/"native-transport")
 for item in obs["observations"]:
  try:row=observe(item)
  except BaseException as e:
   row=dict(id=item["id"],status="NATIVE_DIAGNOSTIC_EXCEPTION",error=dict(type=type(e).__module__+"."+type(e).__qualname__,text=str(e),traceback=traceback.format_exc()))
   check(item["id"]+"/diagnostic-completed",False,row["error"])
  rows.append(row);put("progress/%02d.json"%len(rows),row)
  if session.closed:break
 session.close()
except BaseException as e:
 failure=dict(type=type(e).__module__+"."+type(e).__qualname__,text=str(e),traceback=traceback.format_exc())
finally:
 if session is not None and not session.closed:
  try:session.close()
  except BaseException as e:
   failure=dict(type=type(e).__module__+"."+type(e).__qualname__,text=str(e),traceback=traceback.format_exc())
check("all44-executed",len(rows)==44,len(rows),44)
check("forty-returns-four-errors",sum(r["status"]=="NATIVE_RESULT" for r in rows)==40 and sum(r["status"]=="NATIVE_API_EXCEPTION" for r in rows)==4)
assert "torch" not in sys.modules
tracep=out/"native-transport/transport.json";trace=json.loads(tracep.read_bytes()) if tracep.exists() else None
check("native-clean-terminal",trace is not None and trace["exit_code"]==0 and trace["clean_eof"] and trace["process_stopped"] and trace["cleanup_errors"]==[] and trace["stderr"]["bytes"]==0 and trace["stdout_after_responses"]["bytes"]==0,trace)
frames=pathlib.Path(out/"native-transport/requests.frames.bin").read_bytes() if (out/"native-transport/requests.frames.bin").exists() else b""
offset=0;commands=[];frame_count=0
while offset<len(frames):
 assert frames[offset:offset+8]==b"HTOWNR01";length=struct.unpack_from("<Q",frames,offset+8)[0];body=frames[offset+16:offset+16+length];assert len(body)==length
 app,n,end,version=struct.unpack_from("<8s3Q",body);assert app in (b"HTORCH03",b"HTINSP01") and end==length
 for i in range(n):commands.append(list(struct.unpack_from("<8Q",body,32+64*i)))
 frame_count+=1;offset+=16+length
check("actual-forty-mean-wire-commands",sum(c[0]==20 and c[1]==1296384334 for c in commands)==40)
check("one-actual-native-process",len(children)==1,len(children),1)
for e in inputs.values():read(e)
read(native)
rowpin=put("NATIVE_OBSERVATIONS.json",rows);checkpin=put("ALL_CHECKS.json",checks);tracefiles={}
for p in sorted((out/"native-transport").glob("*")):
 if p.is_file():tracefiles[p.name]=dict(path=str(p),**fp(p))
bad=[c for c in checks if not c["pass_"]]
report=dict(schema="mean44-actual-native-diagnostic-v1",status="PASS_NATIVE44_DIAGNOSTIC_ONLY" if not bad and failure is None else "FAIL_NATIVE44_DIAGNOSTIC",calls=len(rows),checks=len(checks),failed_checks=len(bad),failure=failure,
 native=native,link_report=q["link_report"],static_index=q["static_index"],client_repair=q["client_repair"],client14=inputs,observed_Torch=q["observations"],observed_Torch_git="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",source_inventory_git="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457",
 observations=rowpin,all_checks=checkpin,raw_transport=tracefiles,actual_children=children,frames=frame_count,commands=len(commands),mean_commands=sum(c[0]==20 and c[1]==1296384334 for c in commands),
 python=dict(path=sys.executable,**fp(sys.executable)),controller=dict(path=__file__,**fp(__file__)),actual_argv=sys.orig_argv,
 mock_transport=False,Torch_executed=False,native_executed=True,compiler_source_cold_executed=False,full65_qualification=False,reference_ready=False,upstream_test_score=0,
 comparison="Exact observed values/saved metadata/parent semantics/error strings. Backend object module prefixes and nondeterministic repr addresses are recorded, not required identical.",
 limitations=["44 diagnostic observations only; not original test-suite scores.","No backward numerical, full Owner table audit, GC/alias/version qualification or source/cold admission.","Raw actual owned protocol frames retained; no fabricated graph or response."])
rp=put("REPORT.json",report);print(json.dumps(dict(report=rp,status=report["status"],calls=len(rows),checks=len(checks),failed_checks=len(bad),failure=failure),sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PASS_NATIVE44_DIAGNOSTIC_ONLY" else 1)
