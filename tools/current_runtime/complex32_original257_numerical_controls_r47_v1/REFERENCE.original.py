#!/usr/bin/env python3
"""Fixed PyTorch numerical observations only; never a native/HIA implementation."""
import pathlib,sys,json,hashlib,struct,math,runpy,operator,warnings,os,traceback
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=pathlib.Path(e["path"]);s=p.lstat();need(p.is_file()and not p.is_symlink()and s.st_nlink==1,"regular exact input")
 b=p.read_bytes();need(pin(b)=={k:e[k]for k in("bytes","sha256")},"complete input "+str(p));return b
raw=sys.stdin.buffer.read();q=json.loads(raw);O=pathlib.Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
def put(name,x):
 b=x if isinstance(x,bytes)else enc(x);p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 need(p.read_bytes()==b,"complete output")
 return {"path":str(p),**pin(b)}
put("REQUEST.raw.json",raw);read(q["controller"]);plan=json.loads(read(q["plan"]))
read(q["original680"])
for e in q["official_source_files"]:read(e)
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"explicit unchanged Python isolation")
read(q["python"]);need(pathlib.Path(sys.executable)==pathlib.Path(q["python"]["path"]),"fixed reference executable")
for e in q["original_request"]["inputs"].values():read(e)
oq=q["original_request"];need(pathlib.Path.cwd()==pathlib.Path(oq["reference_repository"]),"original reference cwd")
sys.path.insert(0,oq["site_packages"]);sys.path.insert(0,oq["expecttest_root"])
platform_probes=[]
def audit(event,args):
 if event=="subprocess.Popen"and args[0]=="uname"and list(args[1])==["uname","-p"]and args[2]is None and args[3]is None and not platform_probes:
  import shutil
  p=pathlib.Path(shutil.which("uname")).resolve();need({"path":str(p),**pin(p.read_bytes())}==oq["platform_probe"],"fixed platform probe")
  platform_probes.append({"executable":str(p),"argv":list(args[1]),"file":pin(p.read_bytes())});return
 if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):
  raise RuntimeError("reference numerical task forbids native children and network")
sys.addaudithook(audit)
oldargv=sys.argv
try:
 sys.argv=[oq["inputs"]["oracle"]["path"],oq["native"]["path"],str(O/"oracle-refusal.json"),oq["inputs"]["oracle_lock"]["path"]]
 oracle=runpy.run_path(oq["inputs"]["oracle"]["path"],run_name="remaining_dtype_original_provenance_only")
finally:sys.argv=oldargv
need(oracle["PROVENANCE"]["status"]=="PASS"and len(oracle["CHECKS"])==11 and all(oracle["CHECKS"].values())and oracle["ROWS"]==[],"eleven unchanged original predicates")
torch=oracle["torch"]
need(torch.__version__=="2.15.0+cpu"and torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","fixed actual wheel")
need(torch.get_num_threads()==1 and torch.backends.cpu.get_cpu_capability()=="AVX2","original single-thread AVX2")
torch.set_num_interop_threads(1)
need(torch.get_num_interop_threads()==1,"explicit single interop thread")
def atom(v):
 if type(v)is bool:return {"type":"bool","value":v}
 if type(v)is int:return {"type":"int","decimal":str(v)}
 if type(v)is float:
  bits=struct.pack(">d",v).hex()
  return {"type":"float","hex64":bits,"hex":v.hex(),"repr":repr(v),"signbit":bool(int(bits,16)>>63),"isnan":math.isnan(v),"isinf":math.isinf(v)}
 if type(v)is complex:return {"type":"complex","real":atom(v.real),"imag":atom(v.imag)}
 raise TypeError(type(v).__name__)
def scalar(v):
 if v["type"]=="float":return struct.unpack(">d",bytes.fromhex(v["hex64"]))[0]
 if v["type"]=="complex":return complex(scalar(v["real"]),scalar(v["imag"]))
 if v["type"]=="bool":return v["value"]
 if v["type"]=="int":return int(v["decimal"])
 raise ValueError(v)
def error(e):return {"type":type(e).__name__,"qualified_type":type(e).__module__+"."+type(e).__qualname__,"message":str(e)}
def warnrows(ws):return [{"type":w.category.__name__,"message":str(w.message)}for w in ws]
def raw_tensor(x):return bytes(x.detach().contiguous().reshape(-1).view(torch.uint8).tolist())
def observe(f):
 with warnings.catch_warnings(record=True)as ws:
  warnings.simplefilter("always")
  try:r={"kind":"value","value":atom(f())}
  except Exception as e:r={"kind":"error","error":error(e)}
 return {**r,"warnings":warnrows(ws)}
def snap(t):
 r={"dtype":str(t.dtype),"shape":list(t.shape),"strides":list(t.stride()),"requires_grad":t.requires_grad,"version":t._version,"raw_hex":raw_tensor(t).hex()}
 if t.numel()==1:r["item"]=observe(t.item)
 return r
def convert(c,op):
 dt=getattr(torch,c["dtype"]);v=scalar(c["input"]);t=None;before=None
 with warnings.catch_warnings(record=True)as ws:
  warnings.simplefilter("always")
  try:
   if op.startswith("fill"):
    shape={"fill1":(1,),"fill_empty":(0,),"fill_scalar":()}[op]
    t=torch.zeros(shape,dtype=dt,device="cpu");before=snap(t)
    y=t.fill_(v);need(y is t,"fill returns same object");after=snap(t)
   elif op=="construct":t=torch.tensor([v],dtype=dt,device="cpu");after=snap(t)
   else:
    src={"cast_f64":torch.float64,"cast_f32":torch.float32,"cast_c128":torch.complex128,"cast_c64":torch.complex64}[op]
    t=torch.tensor([v],dtype=src,device="cpu");before=snap(t);t=t.to(dt);after=snap(t)
   r={"operation":op,"kind":"value","before":before,"after":after}
  except Exception as e:
   r={"operation":op,"kind":"error","error":error(e),"before":before,"after_error":snap(t)if t is not None else None}
 r["warnings"]=warnrows(ws);return r
protocols={"item":lambda t:t.item(),"float":float,"int":int,"complex":complex,"bool":bool,"index":operator.index}
groups={}
counts={"scalar_inputs":0,"conversion_observations":0,"raw_float8_inputs":0,"scalar_protocol_observations":0,"complex_half_component_inputs":0}
R={"schema":"heptatorch.remaining-dtype-fixed-reference.r46.v1","status":"RUNNING","controller":q["controller"],"plan":q["plan"],"intake":q["intake"],"original680":q["original680"],"original680_reexecuted":False,"original200_preserved":True,"provenance":oracle["PROVENANCE"],"eleven_checks":oracle["CHECKS"],"cpu":{"capability":torch.backends.cpu.get_cpu_capability(),"num_threads":torch.get_num_threads(),"interop_threads":torch.get_num_interop_threads(),"deterministic":torch.are_deterministic_algorithms_enabled(),"mkldnn_enabled":torch.backends.mkldnn.enabled},"python":q["python"],"argv":sys.orig_argv,"environment":{k:os.environ.get(k)for k in q["required_environment"]},"groups":groups,"counts":counts,"native_executed":False,"source_or_cold_executed":False}
try:
 for dt,g in plan["groups"].items():
  observations=[]
  for c in g["cases"]:
   rows=[convert(c,op)for op in c["operations"]]
   observations.append({"case":c,"observations":rows})
   counts["scalar_inputs"]+=1;counts["conversion_observations"]+=len(rows)
  entry={"cases":put("observations/"+dt+".json",observations),"input_count":len(observations),"conversion_observations":sum(len(x["observations"])for x in observations),"operation_errors":sum(o["kind"]=="error"for x in observations for o in x["observations"])}
  dtype=getattr(torch,dt)
  if "all_raw_codes"in g:
   raw=bytes(g["all_raw_codes"]);t=torch.frombuffer(bytearray(raw),dtype=torch.uint8).view(dtype)
   decoded=t.to(torch.float32);back=decoded.to(dtype)
   entry["raw_code_binary"]={"input":put("raw-codes/"+dt+".u8",raw),"decoded_f32":put("raw-codes/"+dt+".f32",raw_tensor(decoded)),"roundtrip":put("raw-codes/"+dt+".roundtrip.u8",raw_tensor(back))}
   prs=[]
   for i in range(256):
    one=t[i];row={"code":i,"raw_hex":bytes([i]).hex(),"decoded_f32_hex":raw_tensor(decoded[i]).hex(),"roundtrip_code":raw_tensor(back[i]).hex(),"protocols":{name:observe(lambda f=f:f(one))for name,f in protocols.items()}}
    prs.append(row)
   entry["raw_code_protocols"]=put("protocols/"+dt+".json",prs);counts["raw_float8_inputs"]+=256;counts["scalar_protocol_observations"]+=256*len(protocols)
  else:
   components={}
   for axis in("real","imag"):
    b=b"".join(struct.pack("<HH",code,0)if axis=="real"else struct.pack("<HH",0,code)for code in range(65536))
    with warnings.catch_warnings(record=True)as ws:
     warnings.simplefilter("always")
     x=torch.frombuffer(bytearray(b),dtype=torch.uint8).view(torch.complex32);f=x.to(torch.complex64);d=x.to(torch.complex128);back=f.to(torch.complex32)
    components[axis]={"input":put("half-components/"+axis+".complex32",b),"complex64":put("half-components/"+axis+".complex64",raw_tensor(f)),"complex128":put("half-components/"+axis+".complex128",raw_tensor(d)),"roundtrip":put("half-components/"+axis+".roundtrip.complex32",raw_tensor(back)),"warnings":warnrows(ws)}
    counts["complex_half_component_inputs"]+=65536
   entry["all_component_codes"]=components
   prs=[]
   for re in g["protocol_raw_half_codes"]:
    for im in(0,0x8000,0x3c00,0x7c00,0x7e00):
     b=struct.pack("<HH",re,im);x=torch.frombuffer(bytearray(b),dtype=torch.uint8).view(torch.complex32)
     prs.append({"real_code":re,"imag_code":im,"raw_hex":b.hex(),"protocols":{name:observe(lambda f=f:f(x))for name,f in protocols.items()}})
   entry["raw_code_protocols"]=put("protocols/"+dt+".json",prs);counts["scalar_protocol_observations"]+=len(prs)*len(protocols)
  # Count/error precedence observations are independent of the scalar lattice.
  count_rows=[]
  for shape in((0,),(2,),(1,1)):
   x=torch.zeros(shape,dtype=dtype,device="cpu")
   count_rows.append({"shape":list(shape),"raw_hex":raw_tensor(x).hex(),"protocols":{name:observe(lambda f=f:f(x))for name,f in protocols.items()}})
  entry["count_protocols"]=put("protocols/"+dt+".counts.json",count_rows);counts["scalar_protocol_observations"]+=len(count_rows)*len(protocols)
  groups[dt]=entry
  print(json.dumps({"stage":"dtype_complete","dtype":dt,"inputs":entry["input_count"],"observations":entry["conversion_observations"],"expected_error_observations_recorded":entry["operation_errors"]},sort_keys=True),flush=True)
 need(counts["scalar_inputs"]==plan["counts"]["scalar_inputs"]and counts["conversion_observations"]==plan["counts"]["conversion_observations"],"all separate boundary populations")
 need(counts["raw_float8_inputs"]==1024 and counts["complex_half_component_inputs"]==131072,"complete code populations")
 for e in oq["inputs"].values():read(e)
 read(q["plan"]);read(q["controller"])
 R["status"]="PASS_FIXED_REFERENCE_CAPTURE"
except BaseException as e:
 R["status"]="FAIL_FIXED_REFERENCE_CAPTURE";R["failure"]={**error(e),"traceback":traceback.format_exc()}
R["platform_probes"]=platform_probes
rp=put("REPORT.json",R)
h=put("HANDOFF.json",{"schema":"heptatorch.remaining-dtype-reference-handoff.r46.v1","report":rp,"plan":q["plan"],"controller":q["controller"],"counts":counts,"status":R["status"],"original680":q["original680"],"new_observations_are_separate":True})
print(json.dumps({"status":R["status"],"report":rp,"handoff":h,"counts":counts,"failure":R.get("failure")},sort_keys=True),flush=True)
raise SystemExit(0 if R["status"]=="PASS_FIXED_REFERENCE_CAPTURE"else 1)
