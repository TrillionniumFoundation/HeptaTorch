#!/usr/bin/env python3
"""Run all new original35 exact1247 source-only gates; never build or run an image."""
import argparse,hashlib,importlib.util,json,os,stat,subprocess,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
PY=B/"native-activation-oracle-v1/python-base/bin/python3.12"
CHECKS="875b3d0b73f9ef570478ae826078e6a1902c5ce1c40337a048f982153bbe0eb7"
WATCH={}
def need(ok,message):
 if not ok:raise AssertionError("original35 exact1247 source chain: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,pin=None):
 path=Path(path);a=path.lstat()
 need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1,"canonical regular single-link source")
 raw=path.read_bytes();z=path.lstat();keys=("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")
 need(tuple(getattr(a,k)for k in keys)==tuple(getattr(z,k)for k in keys)and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"whole source "+str(path))
 row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode))
 need(str(path)not in WATCH or WATCH[str(path)]==row,"one immutable whole source")
 WATCH[str(path)]=row;return raw
def load(path,pin,name):
 raw=read(path,pin);sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def dump(path,value):
 with path.open("xb")as f:f.write(enc(value))
 path.chmod(0o600)
def main(a):
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and Path.cwd()==R,"fixed source-only interpreter")
 read(Path(__file__).resolve(),a.expected_self_sha256)
 checker=load(HERE/"source_checks.py",CHECKS,"original35_exact1247_actual_source_checks")
 ca=argparse.Namespace(**vars(a));ca.expected_self_sha256=CHECKS
 state=checker.setup(ca)
 prep=state["preparation"];basis=state["basis"];dirs=basis["directories"]
 execdir=dirs["original35_activation1217_common_execution_v1"]
 # The original76 preparer source check is an independent actual H job because
 # the eventual execution binder must admit its own exact terminal and stdout.
 # A parent subprocess summary cannot replace that original H receipt.
 controller=load(T/execdir/"run.py",state["proof"]["files"][execdir+"/run.py"]["derived_sha256"],"original35_exact1247_source_only_execution_controller")
 prepdir=B/"exact1247-original76-preparation-source-controls-v2"
 prior=json.loads(read(prepdir/"report.json",a.expected_original76_source_report_sha256))
 receipt=json.loads(read(prepdir/"authoritative-terminal-and-output.json",a.expected_original76_source_terminal_sha256))
 controller.EXECUTION_BINDING=dict(preparation_source_job_id=a.original76_source_job_id)
 controller.preparation_source_admission(prior,receipt)
 need(not a.output.exists(),"new full source-control chain");a.output.mkdir(parents=True)
 logs=a.output/"logs";logs.mkdir()
 stages=[]
 def stage(label,argv,budget,out):
  need(all(type(x)is str for x in argv)and argv[:4]==[str(PY),"-I","-S","-B"],"all children use fixed isolated Python; no native image")
  source=Path(argv[4]);read(source)
  intent=dict(stage=label,argv=argv,cwd=str(R),timeout_seconds=budget,native_executed=False,Torch_executed=False)
  dump(logs/(label+".intent.json"),intent);print(json.dumps(dict(stage=label,status="starting",timeout_seconds=budget),sort_keys=True),flush=True)
  start=time.monotonic()
  with (logs/(label+".stdout")).open("xb")as stdout,(logs/(label+".stderr")).open("xb")as stderr:
   proc=subprocess.run(argv,cwd=R,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,timeout=budget,check=False)
  rawout=read(logs/(label+".stdout"));rawerr=read(logs/(label+".stderr"))
  item=dict(**intent,exit_code=proc.returncode,seconds=time.monotonic()-start,
   stdout_bytes=len(rawout),stdout_sha256=sha(rawout),stderr_bytes=len(rawerr),stderr_sha256=sha(rawerr))
  stages.append(item);dump(logs/(label+".result.json"),item)
  need(proc.returncode==0 and not rawerr,"actual source-control stage failed: "+label)
  report=json.loads(read(out/"report.json"));item["report_sha256"]=sha(read(out/"report.json"))
  return report
 common=["--expected-self-sha256",CHECKS,"--preparation",str(a.preparation),
  "--expected-preparation-report-sha256",a.expected_preparation_report_sha256,
  "--expected-derivation-sha256",a.expected_derivation_sha256,
  "--expected-bridge-contract-sha256",a.expected_bridge_contract_sha256,
  "--expected-math-report-sha256",a.expected_math_report_sha256]
 try:
  inverse=stage("all56-complete-source-inverses",[str(PY),"-I","-S","-B",str(HERE/"source_checks.py"),"--stage","identity",*common,"--output",str(a.output/"inverses")],1800,a.output/"inverses")
  need(inverse["original_files"]==56 and inverse["status"]=="PASS_WHOLE56_FILE_AND_CHECKER_INVERSES_AND_DECLARATION_ROLES_ONLY","all complete56 inverses")
  callback=stage("fresh-source-callback-original800",[str(PY),"-I","-S","-B",str(HERE/"source_checks.py"),"--stage","source-callback",*common,"--output",str(a.output/"source-callback")],5400,a.output/"source-callback")
  need(callback["original_tuple_refusals"]==11 and callback["explicit_bridge_refusals"]==40,"all fixed original11 and explicit40 proof controls")
  dd=dirs["original35_activation1217_common_dtype_templates_v1"]
  dtype=stage("all-original120-dtype-source-refusals",[str(PY),"-I","-S","-B",str(T/dd/"source_controls.py"),"--expected-template-contract-sha256",prep["source_contracts"][dd+"/template-contract.json"],"--output",str(a.output/"dtype")],1800,a.output/"dtype")
  need(dtype["status"]=="PASS_UNBOUND_TEMPLATE_AND_BINDING_REFUSAL_CONTROLS_ONLY"and dtype["refused"]==120
   and dtype["output_candidate_module_written"]is dtype["native_executed"]is dtype["Torch_executed"]is dtype["compiler_executed"]is dtype["numerical_qualification_transferred"]is False,"all original120 dtype refusals, no physical baseline or runtime qualification")
  rd=dirs["original35_activation1217_common_resources_templates_v1"]
  resource=stage("all-original94-resource-source-refusals",[str(PY),"-I","-S","-B",str(HERE/"source_checks.py"),"--stage","resources",*common,"--output",str(a.output/"resource")],1800,a.output/"resource")
  need(resource["refusals"]==94 and resource["actual_seven_resource_execution_performed"]is False,"all original resource controls without claiming OOM execution")
  pure=dirs["original35_activation1217_common_resource_readback_v1"]
  reader=stage("all-original-resource-reader96-source-refusals",[str(PY),"-I","-S","-B",str(T/pure/"source_controls.py"),"--output",str(a.output/"resource-reader")],1800,a.output/"resource-reader")
  need(reader["local_refusals"]==64 and reader["inherited_physical_refusals"]==32,"all original pure-reader controls")
  mode=dirs["integrated_activation1217_common_gradfn_native_v1"]
  explicit=stage("all-original33-mode-source-refusals",[str(PY),"-I","-S","-B",str(T/mode/"project.py"),"--output",str(a.output/"explicit-mode")],1800,a.output/"explicit-mode")
  need(explicit["status"]=="PASS_NATIVE_PROTOCOL_GATE_SOURCES_ONLY"and explicit["native_executed"]is explicit["compiler_executed"]is explicit["Torch_executed"]is False,"all original mode source predicates")
  need(explicit["controls"]["actual_production_refusals"]==23 and explicit["controls"]["malformed_or_changed_Owner_controls"]==10,"all original23 source and10 complete-Owner mode predicate refusals")
  execution=stage("all-original88-extra8-and-exact1-execution-source-refusals",[str(PY),"-I","-S","-B",str(T/execdir/"source_controls.py"),"--output",str(a.output/"execution")],1800,a.output/"execution")
  need(execution["refusals"]==97 and execution["symbolic_only_binding_witness"]is True
   and execution["actual_cold_admission_executed"]is execution["native_executed"]is execution["Torch_executed"]is False,"old88 source refusals plus8 explicit source roles and1 exact full cold population")
  # Import no Torch and recapture every unchanged source file after all children.
  for path,row in list(checker.WATCH.items()):read(Path(path),row["sha256"])
  for path,row in list(WATCH.items()):read(Path(path),row["sha256"])
  need(not any(x=="torch"or x.startswith("torch.")for x in sys.modules),"no Torch")
  report=dict(status="PASS_EXACT1247_ORIGINAL35_76_F64_RESOURCE_MODE_SOURCE_BINDINGS_ONLY",
   source_sha256=basis["source_sha256"],functions=1247,compiler_units=prep["compiler_units"],
   mathematical_project_sha256=basis["math_project_sha256"],mathematical_contract_sha256=basis["math_contract_sha256"],
   verifier_project_sha256=basis["bridge_project_sha256"],verifier_contract_sha256=a.expected_bridge_contract_sha256,
   actual_math_source_report_sha256=a.expected_math_report_sha256,
   actual_original76_source_job=a.original76_source_job_id,
   actual_original76_source_report_sha256=a.expected_original76_source_report_sha256,
   actual_original76_source_terminal_sha256=a.expected_original76_source_terminal_sha256,
   source_generation_report_sha256=a.expected_preparation_report_sha256,
   complete56_derivation_sha256=a.expected_derivation_sha256,source_inputs=WATCH,stages=stages,
   original_denominators=basis["unchanged_denominators"],actual_original76_source_controls=prior,
   dtype_source_controls=dtype,resource_source_controls=resource,
   original_source_tuple_and_bridge_controls=callback,
   resource_pure_source_controls=reader,mode_source_controls=explicit,execution_source_controls=execution,
   all_original_comparison_case_and_budget_files_preserved=True,all_inputs_unchanged=True,
   actual_cold_admission_executed=False,cold_started=False,compiler_executed=False,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
  dump(a.output/"report.json",report)
  print(json.dumps({k:v for k,v in report.items()if k not in("source_inputs","stages","actual_original76_source_controls","dtype_source_controls","resource_source_controls","original_source_tuple_and_bridge_controls","resource_pure_source_controls","mode_source_controls","execution_source_controls")},sort_keys=True),flush=True)
 except BaseException:
  dump(a.output/"failure.json",dict(status="FAIL_ORIGINAL35_EXACT1247_SOURCE_CHAIN",traceback=traceback.format_exc(),stages=stages,native_executed=False,cold_started=False));raise
if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__)
 for name in("expected-self-sha256","expected-preparation-report-sha256","expected-derivation-sha256","expected-bridge-contract-sha256","expected-math-report-sha256",
  "expected-original76-source-report-sha256","expected-original76-source-terminal-sha256","original76-source-job-id"):p.add_argument("--"+name,required=True)
 p.add_argument("--preparation",type=Path,required=True);p.add_argument("--output",type=Path,required=True);main(p.parse_args())
