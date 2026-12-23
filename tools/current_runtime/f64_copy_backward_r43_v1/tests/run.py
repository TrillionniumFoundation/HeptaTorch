import argparse,hashlib,io,json,os,stat,subprocess,sys,types
from pathlib import Path
q={};F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"direct path")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single regular file");ph={k:str(getattr(st,k))for k in F};b=f.read();need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F},"open stable")
 need(ph=={k:str(getattr(p.lstat(),k))for k in F}and len(b)==st.st_size,"path stable")
 return b,{**pin(b),"physical":ph}
def bind(p,expected=None):
 b,v=read(p)
 if expected is not None:need(v["sha256"]==expected if isinstance(expected,str)else pin(b)=={k:expected[k]for k in("bytes","sha256")},"bound input "+str(p))
 if str(p)in watch:need(watch[str(p)]==v,"bound identity stable")
 watch[str(p)]=v;return b
def members(p):
 out=[]
 for d,ds,fs in os.walk(p,followlinks=False):
  for n in ds:need(not(Path(d)/n).is_symlink(),"direct directory")
  out.extend(str((Path(d)/n).relative_to(p))for n in fs)
 return sorted(out)
ap=argparse.ArgumentParser(description="Run all three fixed Copy qualification suites against the exact independently cold-built public image.")
for name in ("build","output"):ap.add_argument("--"+name,type=Path,required=True)
ap.add_argument("--inputs-sha256",required=True)
a=ap.parse_args();S=Path(__file__).absolute().parents[1];B=a.build.absolute();O=a.output.absolute()
need(not O.exists()and B not in O.parents and O not in B.parents,"fresh independent test output")
I=json.loads(bind(S/"QUALIFICATION_INPUTS.json",a.inputs_sha256))
need(I["schema"]=="heptatorch.f64-copy-backward.public-qualification-inputs.r43.v1","qualification schema")
for name,want in I["files"].items():
 need(not Path(name).is_absolute()and ".."not in Path(name).parts,"relative test input");bind(S/name,want)
SI=json.loads(bind(S/"SOURCE_INPUTS.json",I["source_inputs"]))
for name,want in SI["files"].items():bind(S/name,want)
E=json.loads(bind(S/"EXPECTED.json"))
coldraw=bind(B/"REPORT.json");cold=json.loads(coldraw)
need(cold["status"]=="PASS_PORTABLE_COLD"and cold["native"]==E["native"]and cold["native_processes"]==43 and cold["objects_reused"]is False and cold["all42_objects_match_original_qualified_cold"],"actual independent cold image")
C=B/"source/candidate";CP=B/"source/client/heptatorch"
need(members(C)==sorted(E["source60"])and members(CP)==sorted(E["client13"]),"complete source and client")
for name,want in E["source60"].items():bind(C/name,want)
for name,want in E["client13"].items():bind(CP/name,want)
proofraw=bind(B/"source/SOURCE_PROOF.json");proof=json.loads(proofraw)
need(proof["after"]==E["source60"]and proof["complete60_inverse"]and proof["external_calls_after"]==E["external_calls"],"complete source derivation")
bind(B/"native/heptatorch",E["native"])
O.mkdir(parents=True,mode=0o700,exist_ok=False);os.umask(0o077)
def put(name,raw):
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(raw)==len(raw),"whole output");f.flush();os.fsync(f.fileno())
 need(read(p)[0]==raw,"whole output readback");return {"path":str(p),**pin(raw)}
result={"schema":"heptatorch.f64-copy-backward.public-qualification.r43.v1","status":"RUNNING","native":E["native"],"functions":3984,"units":42,"external_calls":E["external_calls"],"suites":[],"full_copy_contract_complete":False,"full_pytorch_rewrite_complete":False,"default_promoted":False}
try:
 for name,count in (("original52",52),("f32_original22",22),("extended14",14)):
  P=S/"tests"/name;case=json.loads(bind(P/"CASES.json"));reference=bind(P/"reference.json")
  controller=bind(P/"controller.py").decode();before=bind(P/"controller.before.py").decode();deriv=json.loads(bind(P/"CONTROLLER_DERIVATION.json"))
  need(pin(before.encode())==deriv["before"]and pin(controller.encode())==deriv["after"],"whole controller binding")
  restored=controller
  for edit in reversed(deriv["edits"]):
   need(restored.count(edit["after"])==1,"one controller inverse site");restored=restored.replace(edit["after"],edit["before"],1)
  need(restored==before,"complete original controller inverse")
  helpers=[]
  for helper in ("owner_observer.py","owner_client.py","run.py"):
   path=S/"tests/controls"/helper;raw=bind(path);helpers.append({"path":str(path),**pin(raw)})
  q={"output":str(O/name),"basis":str(C),"producer":{"path":str(B/"source/SOURCE_PROOF.json"),**pin(proofraw)},"cold":{"path":str(B/"REPORT.json"),**pin(coldraw)},"image":str(B/"native/heptatorch"),"image_pin":E["native"],"reference":{"path":str(P/"reference.json"),**pin(reference)},"original_request":str(P/"CASES.json"),"helpers":helpers,"cases":case["cases"],"program":bind(P/"probe.py").decode(),"derivation":json.loads(bind(P/"PROBE_DERIVATION.json")),"controller":controller,"controller_derivation":deriv,"client":str(B/"source/client"),"client_pins":E["client13"]}
  put(name+".request.json",enc(q));argv=[sys.executable,"-I","-B","-S",str(P/"controller.py")]
  p=subprocess.run(argv,input=enc(q),capture_output=True,timeout=240,cwd=O,env={"PATH":"/usr/bin:/bin","PYTHONDONTWRITEBYTECODE":"1"})
  put(name+".stdout",p.stdout);put(name+".stderr",p.stderr)
  process={"argv":argv,"exit_code":p.returncode,"stdout_EOF":True,"stderr_EOF":True,"stdout":pin(p.stdout),"stderr":pin(p.stderr)}
  put(name+".process.json",enc(process));need(p.returncode==0 and not p.stderr,"suite subprocess "+name)
  raw=bind(O/name/"REPORT.json");r=json.loads(raw)
  need(r["status"]=="PASS"+str(count)and r["cases"]==count and r["passed"]==count and not r["failed"]and len(r["comparisons"])==count and all(x["pass"]for x in r["comparisons"])and r["source_and_reference_unchanged"],"all original assertions "+name)
  result["suites"].append({"name":name,"cases":count,"passed":count,"report":{"path":str(O/name/"REPORT.json"),**pin(raw)},"process":process})
 for path,want in watch.items():need(read(path)[1]==want,"all full input bytes and nine fields unchanged")
 result.update(status="PASS_PUBLIC_F64_COPY_88",cases=88,passed=88,all_bound_inputs_bytes_and_nine_fields_unchanged=True,inputs=watch)
except BaseException as e:
 result.update(status="FAIL",error={"type":type(e).__name__,"message":str(e)})
report=put("REPORT.json",enc(result))
print(json.dumps({"status":result["status"],"native":result["native"],"report":report,"suites":result["suites"],"full_copy_contract_complete":False,"full_pytorch_rewrite_complete":False,"default_promoted":False}),flush=True)
sys.exit(result["status"]!="PASS_PUBLIC_F64_COPY_88")
