import sys,json,hashlib,stat,types,traceback
from pathlib import Path
q=json.load(sys.stdin);out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def facts(p):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),"ordinary complete file")
 a={k:str(getattr(s,k))for k in F};b=p.read_bytes();need(a=={k:str(getattr(p.lstat(),k))for k in F},"whole stable9")
 return b,dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(s.st_mode),physical=a)
bound={}
def read(p,pin=None):
 b,s=facts(p)
 if pin:need(all(s[k]==v for k,v in pin.items()if k in("bytes","sha256","mode")),"fixed entire input "+str(p))
 need(str(p)not in bound or bound[str(p)]==s,"repeat whole file9");bound[str(p)]=s;return b,s
def put(p,b,mode=420):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"full fresh write")
 p.chmod(mode);need(p.read_bytes()==b,"whole fresh readback")
 return facts(p)[1]
put(out/"controller.py",q["controller"].encode());put(out/"REQUEST.json",js(q))
result=dict(status="RUNNING",original35_qualified=False,full_pytorch_rewrite_complete=False,phases=[])
try:
 br,_=read(q["binding"]["path"],q["binding"]);binding=json.loads(br)
 need(binding["status"]=="PASS_SOURCE_COLD_BINDING_ONLY"and binding["whole62_inverse_rechecked"]and binding["whole14_inverse_rechecked"]and binding["complete4148_parent_functions_rechecked"]and binding["all_old_owners_and_ABIs_preserved"]and binding["all14limits_unchanged"]and binding["all_actual_cold_processes_rechecked"],"complete successor source and cold binding")
 bound_raw,_=read(binding["all_bound_inputs"]["path"],binding["all_bound_inputs"]);complete_bound=json.loads(bound_raw)
 for path,expected in complete_bound.items():
  _,actual=read(path,expected);need(actual["physical"]==expected["physical"],"entire successor source/cold physical9")
 sr,_=read(q["source"]["path"],q["source"]);source=json.loads(sr)
 need(binding["source"]==q["source"]and binding["build"]==q["cold"]and source["functions"]==binding["expected"]["functions"]and source["unit_count"]==binding["expected"]["units"]and source["external_calls_after"]==binding["expected"]["external_calls"],"exact predeclared successor identity")
 intake={"client_inputs":{Path(rel).name:pin for rel,pin in binding["client14_pins"].items()}}
 need(len(binding["cold_products"])==binding["expected"]["units"]+4,"all original source/manifest/link/object/image products")
 image=binding["native"];q["images"]={"candidate":{"binary":image["path"],"sha256":image["sha256"],"build":q["cold"]["path"],"build_pin":q["cold"],"source":source["runtime"]["path"],"source_sha256":source["runtime"]["sha256"]}}
 put(out/"ACTUAL_NATIVE_BINDING.json",js(q["images"]))
 need(len(intake["client_inputs"])==14,"entire current client module population")
 client_root=Path(q["client"]);need({p.name for p in(client_root/"heptatorch").glob("*.py")}==set(intake["client_inputs"]),"complete physical client membership")
 for name,pin in intake["client_inputs"].items():
  b,s=read(pin["path"],pin);put(out/"inputs/client/heptatorch"/name,b,s["mode"])
 for name,pin in q["helpers"].items():
  b,s=read(pin["path"],pin);put(out/"inputs"/name,b,s["mode"])
 put(out/"inputs/worker.py",q["worker"].encode());put(out/"inputs/CASES.json",js(q["cases"]))
 compile(q["worker"],str(out/"inputs/worker.py"),"exec",dont_inherit=True,optimize=0)
 for image,pin in q["images"].items():
  b,s=read(pin["binary"],dict(sha256=pin["sha256"]));read(pin["build"],pin["build_pin"]);read(pin["source"],dict(sha256=pin["source_sha256"]))
 raw,_=read(q["supervisor"]["path"],q["supervisor"]);P=types.ModuleType("complex_actual_matrix_supervisor");P.__file__=q["supervisor"]["path"];exec(compile(raw,P.__file__,"exec"),P.__dict__)
 for p in sorted((out/"inputs").rglob("*")):
  if p.is_file():read(p)
 input_before=dict(bound);put(out/"INPUTS_BEFORE.json",js(input_before))
 reports={}
 for label in("torch","baseline"):
  reference=q["frozen_reports"][label];rb,rp=read(reference["path"],reference);reports[label]=json.loads(rb)
  need(reports[label]["cases"]==len(q["cases"])and[r["case"]for r in reports[label]["results"]]==q["cases"],"whole original reference cases unchanged")
  result["phases"].append(dict(label=label,executed_here=False,kind="complete preserved actual reference",report=reference,cases=reports[label]["cases"],passed=reports[label]["passed"],failed=reports[label]["failed"]))
 for label in("candidate",):
  process=out/(label+"-process");process.mkdir();target=out/label
  argv=[q["torch_python"]if label=="torch"else q["python"],"-I","-B"]
  if label!="torch":argv.append("-S")
  argv+=[str(out/"inputs/worker.py"),"--backend","torch"if label=="torch"else"native","--cases",str(out/"inputs/CASES.json"),"--output",str(target)]
  if label!="torch":
   image=q["images"][label];argv+=["--client",str(out/"inputs/client"),"--binary",image["binary"],"--image",image["sha256"]]
  put(process/"request.json",js(dict(argv=argv,timeout_seconds=1200,cwd=str(out/"inputs"))))
  terminal=P.execute(argv,process,1200,cwd=out/"inputs",mirror_stderr=False);put(process/"terminal.json",js(terminal))
  need(terminal["started"]and terminal["exit_code"]in(0,1)and terminal["stdout_EOF"]and terminal["stderr_EOF"]and not any(terminal.get(k)for k in("timed_out","execution_error","forced_cleanup","cleanup_errors","running_descendants_after_cleanup")),"actual completed worker")
  rb,rp=read(target/"REPORT.json");report=json.loads(rb);reports[label]=report
  need(report["cases"]==len(q["cases"])and [r["case"]for r in report["results"]]==q["cases"],"complete declared input population")
  result["phases"].append(dict(label=label,terminal=terminal,report=dict(path=str(target/"REPORT.json"),bytes=rp["bytes"],sha256=rp["sha256"]),cases=report["cases"],passed=report["passed"],failed=report["failed"]))
  print(json.dumps(dict(phase=label,cases=report["cases"],passed=report["passed"],failed=report["failed"])),flush=True)
 need(reports["torch"]["status"]=="PASS","all actual independent Torch cases and lifetimes")
 comparison=[]
 for index,case in enumerate(q["cases"]):
  torch=reports["torch"]["results"][index];old=reports["baseline"]["results"][index];new=reports["candidate"]["results"][index]
  def semantic(row):
   return row["status"]=="PASS"and row["lifetime"]["status"]=="PASS"and row["observations"]==torch["observations"]
  comparison.append(dict(id=case["id"],case=case,baseline_matches_Torch=semantic(old),candidate_matches_Torch=semantic(new),baseline_status=old["status"],candidate_status=new["status"],baseline_error=old.get("error"),candidate_error=new.get("error"),whole_observation_equal=new["observations"]==torch["observations"],whole_owner_replay=new.get("replay",{}).get("all_owner_raw_equal",False)))
 for p,s in input_before.items():need(facts(p)[1]==s,"all complete source/build inputs unchanged9")
 need({p.name for p in(client_root/"heptatorch").glob("*.py")}==set(intake["client_inputs"]),"original whole client membership unchanged")
 put(out/"COMPARISON.json",js(comparison));put(out/"INPUTS_AFTER.json",js({p:facts(p)[1]for p in input_before}))
 passed=sum(r["candidate_matches_Torch"]for r in comparison)
 complex_plain=[r for r in comparison if r["case"]["dtype"].startswith("complex")and not r["case"]["requires_grad"]]
 view_ad=[r for r in comparison if r["case"]["mode"]=="view_ad"]
 result.update(complex_plain_query_cases=len(complex_plain),all21_complex_plain_queries_qualified=len(complex_plain)==21 and all(r["candidate_matches_Torch"]and r["whole_owner_replay"]for r in complex_plain),f32_f64_view_backward_cases=len(view_ad),both_actual_view_backward_qualified=len(view_ad)==2 and all(r["candidate_matches_Torch"]and r["whole_owner_replay"]for r in view_ad),old_failures_retained=True)
 result.update(status="PASS_ALL_DECLARED_QUERY_MATRIX"if passed==len(comparison)else"FAILURES_PRESERVED_ACTUAL_QUERY_MATRIX",cases=len(comparison),passed=passed,failed=len(comparison)-passed,comparison=comparison,all_input_bytes_and9fields_unchanged=True,torch_executed=False,actual_Torch35_frozen_reference_used=True,baseline_executed=False,native_executed=True)
except BaseException as e:result.update(status="FAIL",error=repr(e),traceback=traceback.format_exc())
rp=put(out/"REPORT.json",js(result));print(json.dumps({k:v for k,v in dict(**result,report=dict(path=str(out/"REPORT.json"),bytes=rp["bytes"],sha256=rp["sha256"])).items()if k not in("phases","comparison")}),flush=True)
raise SystemExit(0 if result["status"]=="PASS_ALL_DECLARED_QUERY_MATRIX"else 1)
