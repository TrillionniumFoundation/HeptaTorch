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
ap=argparse.ArgumentParser(description="Execute grouped grad_fn 44 plus protocol43 and original protocol16.")
ap.add_argument("--cold",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args()
S=Path(__file__).absolute().parent.parent;C=a.cold.absolute();O=a.output.absolute()
need(not O.exists()and not any(p.is_symlink()for p in(O,*O.parents)),"fresh direct output")
I=json.loads(bind(S/"QUALIFICATION_INPUTS.json",a.inputs_sha256));need(I["schema"]=="heptatorch.f64-group-gradfn.qualification-inputs.r43.v1","qualification schema")
for n,p in I["files"].items():need(not Path(n).is_absolute()and ".."not in Path(n).parts,"relative member");bind(S/n,p)
source_index=json.loads(bind(S/"SOURCE_INPUTS.json",I["source_inputs"]))
for p in source_index["parts"]:bind(S/p["path"],p)
need(source_index["source_files"]==74 and len(source_index["members"])==74,"complete source74 capsule")
E=json.loads(bind(S/"EXPECTED.json"));cold=json.loads(bind(C/"REPORT.json"));need(cold["status"]=="PASS_SOURCE60_CLIENT14_AUTOMATIC_TOOLS_COLD43"and cold["all42_objects_and_complete_products_byte_identical"]and cold["external_calls"]==E["external_calls"]and cold["native_processes"]==43,"exact independent cumulative native cold")
artifacts=json.loads(bind(C/"ARTIFACTS.json",cold["artifacts"]));need(artifacts["binary_identity"]==E["native"]and artifacts["external_calls"]==E["external_calls"],"complete image binding")
image={"path":str(C/"cold-qualification-v1/cold1/heptatorch"),**E["native"]};bind(image["path"],image)
client=C/"client";need(members(client)==sorted(E["client14"]),"complete public14")
for n,p in E["client14"].items():bind(client/n,p)
candidate=C/"candidate";need(members(candidate)==sorted(E["source60"]),"complete source60")
for n,p in E["source60"].items():bind(candidate/n,p)
O.mkdir(parents=True,mode=0o700,exist_ok=False);os.umask(0o077)
def put(n,b):
 path=O/n;path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:need(f.write(b)==len(b),"whole write");f.flush();os.fsync(f.fileno())
 need(read(path)[0]==b,"whole output readback");return{"path":str(path),**pin(b)}
def bound(p):
 raw=bind(p);return{"path":str(p),**pin(raw)}
processes=[]
def process(argv,label,request=None):
 if request is not None:put(label+".request.json",enc(request))
 p=subprocess.run(argv,input=enc(request)if request is not None else None,capture_output=True,timeout=300,env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1","ATEN_CPU_CAPABILITY":"avx2","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1"})
 so=put(label+".stdout",p.stdout);se=put(label+".stderr",p.stderr)
 row={"argv":argv,"exit_code":p.returncode,"stdout_EOF":True,"stderr_EOF":True,"stdout":so,"stderr":se};put(label+".process.json",enc(row));processes.append(row)
 need(p.returncode==0 and not p.stderr,"actual process "+label+": "+p.stderr.decode()[-3000:]);return p
helpers=S/"tests/protocol16/helpers";owner=bound(helpers/"owner_observer.py");replay=bound(helpers/"run.py");owner_client=bound(helpers/"owner_client.py")
worker44=bind(S/"tests/worker44.py").decode();plans44=json.loads(bind(S/"tests/PLAN44.json"))
wq={"backend":"native","client":str(client),"client_pins":E["client14"],"image":image,"owner":owner,"replay":replay,"worker":worker44}
capture44=bind(S/"tests/capture44.py").decode()
process([sys.executable,"-I","-B","-S",str(S/"tests/capture44.py")],"capture44",{"root":str(O/"capture44"),"request":wq,"plans":plans44,"python":[sys.executable,"-S"],"controller":capture44})
captured=bound(O/"capture44/actual/REPORT.json")
reference=bound(S/"tests/reference44.json");baseline=bound(S/"tests/history/baseline44.json");oracle=json.loads(bind(reference["path"],reference))["torch"]
qualifier=bind(S/"tests/qualify44.py").decode()
qq={"root":str(O/"qualified44"),"reports":{"reference":reference,"baseline":baseline,"candidate":captured},"oracle":oracle,"source_proof":bound(S/"SOURCE_PROOF.json"),"candidate":str(candidate),"build":bound(C/"cold-qualification-v1/cold1/build.json"),"limits":E["limits"],"image":image,"client":str(client),"client14":E["client14"],"controller":qualifier}
process([sys.executable,"-I","-B","-S",str(S/"tests/qualify44.py")],"qualify44",qq)
qualified44=bound(O/"qualified44/REPORT.json");r44=json.loads(bind(qualified44["path"],qualified44));need(r44["status"]=="PASS_F64_GROUP_44"and r44["passed"]==44 and not r44["failed"],"complete exact44")
worker43=bind(S/"tests/protocol43/worker.py").decode();plans43=json.loads(bind(S/"tests/protocol43/PLAN.json"));capture43=bind(S/"tests/protocol43/capture.py").decode()
pq={"backend":"native","client":str(client),"client_pins":E["client14"],"image":image,"owner":owner,"owner_client":owner_client,"replay":replay,"worker":worker43,"feature_word":"5211864546506979315"}
process([sys.executable,"-I","-B","-S",str(S/"tests/protocol43/capture.py")],"protocol43",{"root":str(O/"protocol43"),"request":pq,"plans":plans43,"python":[sys.executable,"-S"],"controller":capture43})
p43=bound(O/"protocol43/actual/REPORT.json");r43=json.loads(bind(p43["path"],p43));need(r43["status"]=="PASS_F64_GROUP_PROTOCOL43"and r43["passed"]==43 and not r43["failed"],"complete protocol43")
need(all(x.get("ownership",{}).get("only_descriptor_pages_remain")and x.get("wire_owner_replay",{}).get("equal")and not x["cleanup_errors"]for x in r43["cases"]),"protocol43 exact lifetime/replay")
bad=[c for x in r43["cases"]for c in x["checks"]if c["label"].endswith("rejected-frame")]
need(len(bad)==78 and all(c["complete_owner_readonly"]and c["all8_tables_and84_words"]and c["pointer_required"]and c["pointer_unchanged"]and c["actual_status"]==c["expected_status"]for c in bad),"all78 atomic rejected frames")
protocol16=S/"tests/protocol16";pi=bound(protocol16/"INPUTS.json")
process([sys.executable,"-I","-B","-S",str(protocol16/"run.py"),"--client",str(client),"--binary",image["path"],"--expected-image-sha256",image["sha256"],"--output",str(O/"protocol16"),"--inputs-sha256",pi["sha256"]],"protocol16")
p16=bound(O/"protocol16/REPORT.json");r16=json.loads(bind(p16["path"],p16));need(r16["status"]=="PASS_PROTOCOL16_EXACT_CUMULATIVE_WORD_FULL_OWNER_AND_REPLAY"and all(r16[k]==16 for k in("cases","passed","life","replay","complete_owner_rollback"))and r16["failed"]==0 and r16["feature_word"]==5211864546506979315,"complete unchanged original16")
for path,v in watch.items():need(read(path)[1]==v,"all bound bytes and nine fields unchanged")
need(members(candidate)==sorted(E["source60"])and members(client)==sorted(E["client14"]),"unchanged full output populations")
result={"schema":"heptatorch.f64-group-gradfn.public-qualification.r43.v1","status":"PASS_F64_GROUP_PUBLIC103","count":103,"passed":103,"oracle":oracle,"native":image,"group44":qualified44,"protocol43":p43,"original_protocol16":p16,"actual_atomic_rejection_checks":94,"all_actual_103_lifetime_and_independent_wire_owner_replay":True,"all_bound_inputs_bytes_and_nine_fields_unchanged":True,"source_inputs":I["source_inputs"],"processes":processes,"inputs":watch,"full_pytorch_rewrite_complete":False,"default_promoted":False}
rp=put("REPORT.json",enc(result));print(json.dumps({k:v for k,v in result.items()if k not in("inputs","processes")}|{"report":rp},sort_keys=True),flush=True)
