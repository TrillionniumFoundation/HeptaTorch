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
ap=argparse.ArgumentParser(description="Run the unchanged actual Torch/native 35-case query matrix and preserve four open Complex AD factories.")
ap.add_argument("--cold",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--torch-python",type=Path,required=True);ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args()
S=Path(__file__).absolute().parent.parent.parent;C=a.cold.absolute();O=a.output.absolute();P=S/"tests/matrix35"
need(not O.exists(),"fresh output");index=json.loads(bind(S/"QUALIFICATION_INPUTS.json",a.inputs_sha256))
for n,e in index["files"].items():bind(S/n,e)
source=json.loads(bind(S/"SOURCE_INPUTS.json",index["source_inputs"]))
for n,e in source["files"].items():bind(S/n,e)
E=json.loads(bind(S/"EXPECTED.json"));cold=json.loads(bind(C/"REPORT.json"))
need(cold["status"]=="PASS_PORTABLE_COLD"and cold["native"]==E["native"]and cold["all42_objects_match_original_qualified_cold"],"same independently rebuilt native")
client=C/"source/client14";candidate=C/"source/candidate";image=C/"native/heptatorch"
need(members(client)==sorted(E["client14"])and members(candidate)==sorted(E["source60"]),"exact source60 and client14")
for n,e in E["source60"].items():bind(candidate/n,e)
for n,e in E["client14"].items():bind(client/n,e)
bind(image,E["native"]);cases=json.loads(bind(P/"CASES.json"));frozen=json.loads(bind(P/"REFERENCE.json"));baseline=json.loads(bind(P/"BASELINE.json"))
need(len(cases)==35 and frozen["cases"]==baseline["cases"]==35 and [x["case"]for x in frozen["results"]]==[x["case"]for x in baseline["results"]]==cases,"exact original35 and full frozen reference")
O.mkdir(parents=True,mode=0o700,exist_ok=False)
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole write");f.flush();os.fsync(f.fileno())
 need(read(p)[0]==b,"whole readback");return dict(path=str(p),**pin(b))
for n in("worker.py","CASES.json","owner_client.py","owner_observer.py"):put("inputs/"+n,bind(P/n))
for n,e in E["client14"].items():put("inputs/client/"+n,bind(client/n,e))
supervisor=types.ModuleType("original_supervisor");supervisor.__file__=str(P/"supervisor.py");exec(compile(bind(P/"supervisor.py"),supervisor.__file__,"exec"),supervisor.__dict__)
q={"cases":cases};reports={"baseline":baseline};phases=[]
for label in("torch","candidate"):
 process=O/(label+"-process");process.mkdir();target=O/label
 argv=[str(a.torch_python.absolute())if label=="torch"else sys.executable,"-I","-B"]
 if label!="torch":argv.append("-S")
 argv+=[str(O/"inputs/worker.py"),"--backend","torch"if label=="torch"else"native","--cases",str(O/"inputs/CASES.json"),"--output",str(target)]
 if label!="torch":argv+=["--client",str(O/"inputs/client"),"--binary",str(image),"--image",E["native"]["sha256"]]
 put(label+"-process/request.json",enc(dict(argv=argv,timeout_seconds=1200,cwd=str(O/"inputs"))))
 terminal=supervisor.execute(argv,process,1200,cwd=O/"inputs",mirror_stderr=False);put(label+"-process/terminal.json",enc(terminal))
 need(terminal["started"]and terminal["exit_code"]in(0,1)and terminal["stdout_EOF"]and terminal["stderr_EOF"]and not any(terminal.get(k)for k in("timed_out","execution_error","forced_cleanup","cleanup_errors","running_descendants_after_cleanup")),"actual completed original worker")
 rb=bind(target/"REPORT.json");report=json.loads(rb);reports[label]=report
 need(report["cases"]==35 and [r["case"]for r in report["results"]]==cases,"all original input cases")
 phases.append(dict(label=label,terminal=terminal,report=dict(path=str(target/"REPORT.json"),**pin(rb)),cases=report["cases"],passed=report["passed"],failed=report["failed"]))
 print(json.dumps(dict(phase=label,passed=report["passed"],failed=report["failed"])),flush=True)
need(reports["torch"]["status"]=="PASS","actual independent Torch all35")
for r,f in zip(reports["torch"]["results"],frozen["results"]):
 need(r["status"]==f["status"]=="PASS"and r["observations"]==f["observations"]and r["lifetime"]["status"]==f["lifetime"]["status"]=="PASS","fixed whole Torch observation and lifetime")
comparison=[]
for index,case in enumerate(q["cases"]):
 torch=reports["torch"]["results"][index];old=reports["baseline"]["results"][index];new=reports["candidate"]["results"][index]
 def semantic(row):
  return row["status"]=="PASS"and row["lifetime"]["status"]=="PASS"and row["observations"]==torch["observations"]
 comparison.append(dict(id=case["id"],case=case,baseline_matches_Torch=semantic(old),candidate_matches_Torch=semantic(new),baseline_status=old["status"],candidate_status=new["status"],baseline_error=old.get("error"),candidate_error=new.get("error"),whole_observation_equal=new["observations"]==torch["observations"],whole_owner_replay=new.get("replay",{}).get("all_owner_raw_equal",False)))

failed=[r for r in comparison if not r["candidate_matches_Torch"]];passed=sum(r["candidate_matches_Torch"]for r in comparison)
need(passed==31 and len(failed)==4 and [r["id"]for r in failed]==E["matrix35"]["open_ids"],"exact retained four Complex AD failures")
need(all(r["case"]["requires_grad"]and r["case"]["dtype"]in("complex64","complex128")for r in failed),"only original Complex AD factory gaps")
need(all(r["whole_owner_replay"]for r in comparison),"all original full-owner raw replay")
plain=[r for r in comparison if r["case"]["dtype"].startswith("complex")and not r["case"]["requires_grad"]]
view_ad=[r for r in comparison if r["case"]["mode"]=="view_ad"]
need(len(plain)==21 and all(r["candidate_matches_Torch"]for r in plain)and len(view_ad)==2 and all(r["candidate_matches_Torch"]for r in view_ad),"all original plain complex and actual view AD cases")
for p,v in watch.items():need(read(p)[1]==v,"all whole bound bytes and nine fields unchanged")
put("COMPARISON.json",enc(comparison))
result={"schema":"heptatorch.complex-plain-query.public-matrix35.r44.v1","status":"PASS_31_QUERY_CASES_WITH_FOUR_COMPLEX_AD_FAILURES_PRESERVED","original_matrix_status":"FAILURES_PRESERVED_ACTUAL_QUERY_MATRIX","cases":35,"passed":31,"failed":4,"open_ids":[r["id"]for r in failed],"comparison":comparison,"phases":phases,"baseline_is_exact_preserved_parent_execution":True,"baseline_rerun":False,"all21_plain_complex_queries":True,"both_view_ad_full_gradients":True,"torch_executed":True,"native_executed":True,"all35_full_owner_raw_replay":True,"all_bound_input_bytes_and_nine_fields_unchanged":True,"original35_qualified":False,"full_pytorch_rewrite_complete":False,"inputs":watch}
rp=put("REPORT.json",enc(result));print(json.dumps({k:v for k,v in result.items()if k not in("inputs","comparison","phases")}|{"report":rp},sort_keys=True),flush=True)
