#!/usr/bin/env python3
"""Source-only original35 exact1247 checks, requiring actual completed source inputs."""
import argparse,ast,copy,hashlib,importlib.util,json,stat,sys,traceback
from pathlib import Path
HERE=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/original35_activation1247_exact_binding_v6")
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
BASIS="c686ab056d0df99d3c6711bf73f58a4ae978ef5f3bd401ffe74ddf34ee4abcd3"
PREPARER="abd26af86418690451ea949ffec3276e31c97b8bec9a82628ab353977689ad34"
WATCH={}
def need(ok,message):
 if not ok:raise AssertionError("exact1247 source checks: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,pin=None):
 path=Path(path);a=path.lstat()
 need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1,"canonical regular single-link source")
 raw=path.read_bytes();z=path.lstat();keys=("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")
 need(tuple(getattr(a,k)for k in keys)==tuple(getattr(z,k)for k in keys)and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"whole stable source "+str(path))
 row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode))
 need(str(path)not in WATCH or WATCH[str(path)]==row,"one unchanged physical identity")
 WATCH[str(path)]=row;return raw
def load(path,pin,name):
 raw=read(path,pin);sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def dump(path,value):
 with path.open("xb")as stream:stream.write(enc(value))
 path.chmod(0o600)
def restore(raw,edits,parent):
 text=raw.decode()
 for item in reversed(edits):
  need(text.count(item["after"])==item["count"],"whole inverse anchor population")
  text=text.replace(item["after"],item["before"],item["count"])
 need(text.encode()==parent,"entire original source recovered")
 return len(edits)
def functions(raw):
 text=raw.decode();return{n.name:ast.get_source_segment(text,n)for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
def setup(a):
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and Path.cwd()==R,"fixed isolated unoptimized source interpreter")
 read(Path(__file__).resolve(),a.expected_self_sha256);read(HERE/"prepare.py",PREPARER)
 producer=load(HERE/"prepare.py",PREPARER,"original35_exact1247_recovery_source_producer")
 for path,raw in producer.framework_inputs().items():need(read(path,sha(raw))==raw,"complete new and prior preparation sources captured")
 basis=json.loads(read(HERE/"basis.json",BASIS))
 report=json.loads(read(a.preparation/"report.json",a.expected_preparation_report_sha256))
 proof=json.loads(read(a.preparation/"whole-identity-derivation.json",a.expected_derivation_sha256))
 need(report["status"]=="PREPARED_EXACT1247_ALL56_ORIGINAL35_MODE_SOURCES_AND_COMPLETE_INVERSES_ONLY"
  and report["production_files"]==report["whole_original_files_recovered"]==56
  and report["directories"]==basis["directories"]and report["complete_identity_derivation_sha256"]==a.expected_derivation_sha256
  and report["source_controls_executed"]is report["actual_cold_admission_executed"]is report["native_executed"]is report["Torch_executed"]is False,"one actual source-only generation, no execution credit")
 need(proof["schema"]=="heptatorch.exact1247.original35-all-source-byte-inverse.v1"
  and proof["basis_sha256"]==BASIS and proof["source_sha256"]==report["source_sha256"]==basis["source_sha256"]
  and proof["functions"]==report["functions"]==1247 and proof["compiler_units"]==report["compiler_units"]
  and proof["mathematical_project_sha256"]==basis["math_project_sha256"]
  and proof["mathematical_contract_sha256"]==basis["math_contract_sha256"]
  and proof["verifier_project_sha256"]==basis["bridge_project_sha256"]
  and proof["verifier_contract_sha256"]==a.expected_bridge_contract_sha256
  and proof["all_original_denominators"]==basis["unchanged_denominators"],"complete distinct producer and verifier identities")
 bp=T/basis["bridge_directory"]
 bridge=load(bp/"project.py",basis["bridge_project_sha256"],"original35_exact1247_source_checker_bridge")
 raw=read(bp/"source-contract.json",a.expected_bridge_contract_sha256)
 need(json.loads(raw)==bridge.contract(),"whole exact actual proof bridge")
 values=bridge.local_inputs();completed=bridge.completion(values,bind=read)
 need(completed["report"]["compiler_units"]==report["compiler_units"]
  and bridge.encoded(completed["report"])==read(bridge.SOURCE_OUT/"report.json",a.expected_math_report_sha256)
  and proof["actual_source_report_sha256"]==report["actual_math_source_report_sha256"]==a.expected_math_report_sha256
  and proof["actual_source_job_id"]==basis["source_job_id"]==bridge.SOURCE_JOB,"one actual complete source before any source-control output")
 originals={};current={}
 for relative,pin in basis["original_files"].items():
  originals[relative]=read(T/relative,pin)
  old,name=relative.split("/",1);new=basis["directories"][old]+"/"+name
  row=proof["files"][new]
  need(row["original_path"]==str(T/relative)and row["original_sha256"]==pin
   and row["original_bytes"]==len(originals[relative])and row["whole_file_byte_inverse"]is True,"one exact original identity per derived file")
  current[new]=read(T/new,row["derived_sha256"])
  need(len(current[new])==row["derived_bytes"]and stat.S_IMODE((T/new).stat().st_mode)==row["derived_mode"],"complete new source bytes and mode")
 need(set(current)==set(proof["files"]),"all and only 56 production roles")
 return dict(basis=basis,preparation=report,proof=proof,bridge=bridge,originals=originals,current=current)
def identity(c):
 basis=c["basis"];proof=c["proof"];changes=0
 for old,parent in c["originals"].items():
  directory,name=old.split("/",1);new=basis["directories"][directory]+"/"+name;raw=c["current"][new]
  changes+=restore(raw,proof["files"][new]["edits"],parent)
  if new.endswith(".py"):compile(raw,str(T/new),"exec",dont_inherit=True,optimize=0)
 for old in proof["original_reference_gate_files_unchanged"]:
  directory,name=old.split("/",1);new=basis["directories"][directory]+"/"+name
  need(c["current"][new]==c["originals"][old],"every whole unchanged gate and comparator")
 checker=proof["checker"];parent=read(Path(checker["original_path"]),checker["original_sha256"])
 child=read(HERE/"check_original76.py",checker["derived_sha256"])
 restore(child,checker["edits"],parent)
 # Verify every local declaration against actual full generated bytes; neither
 # candidate producer identity is inferred from the other role.
 contracts={}
 for relative,pin in c["preparation"]["source_contracts"].items():
  raw=read(T/relative,pin);value=json.loads(raw);directory=(T/relative).parent
  for name,digest in value["inputs"].items():read(directory/name,digest)
  contracts[relative]=pin
 core=basis["directories"]["original35_activation1217_common_v1"]
 prep76=basis["directories"]["original76_activation1217_common_v1"]
 mode=basis["directories"]["integrated_activation1217_common_gradfn_native_v1"]
 for directory,key in((core,"project_sha256"),(prep76,"project_sha256"),(mode,"candidate_project_sha256")):
  v=json.loads(c["current"][directory+"/source-contract.json"])
  need(v[key]==basis["bridge_project_sha256"]and v["candidate_contract_sha256"]==c["proof"]["verifier_contract_sha256"],"verifier-only source declaration")
 execution=basis["directories"]["original35_activation1217_common_execution_v1"]
 v=json.loads(c["current"][execution+"/source-contract.json"])
 need(v["project_sha256"]==basis["math_project_sha256"]and v["candidate_contract_sha256"]==basis["math_contract_sha256"]
  and v["source_verifier_project_sha256"]==basis["bridge_project_sha256"]
  and v["source_verifier_contract_sha256"]==proof["verifier_contract_sha256"]
  and v["actual_source_refusals"]is None and v["source_controls_execution_required"]is True,"controller does not borrow old source-control results")
 return dict(status="PASS_WHOLE56_FILE_AND_CHECKER_INVERSES_AND_DECLARATION_ROLES_ONLY",
  original_files=56,whole_file_inverse_edits=changes,unchanged_whole_gate_files=len(proof["original_reference_gate_files_unchanged"]),source_contracts=contracts)
def source_callback(c):
 b=c["basis"];bridge=c["bridge"];core=b["directories"]["original35_activation1217_common_v1"]
 pin=c["proof"]["files"][core+"/source_callback.py"]["derived_sha256"]
 callback=load(T/core/"source_callback.py",pin,"original35_exact1247_actual_source_callback")
 actual=read(bridge.SOURCE_OUT/"sealed/aggregate.hepta",b["source_sha256"])
 result=callback.verify(actual,read)
 need(type(result)is tuple and len(result)==2 and type(result[0])is bytes and sha(result[0])==bridge.CANONICAL,"actual complete original800 tuple")
 controls_pin=bridge.contract()["local_inputs"]["adapter_controls.py"]
 controls=load(T/b["bridge_directory"]/"adapter_controls.py",controls_pin,"original35_exact1247_proof_controls")
 checks=controls.check(bridge,result[0],result[1])
 need(checks["proof_refusals"]==26 and checks["contract_refusals"]==14
  and len(checks["original_tuple_controls"]["refusals"])==11,"all fixed original tuple and explicit bridge refusal predicates")
 return dict(status="PASS_ACTUAL_NEW_SOURCE_CALLBACK_AND_EXPLICIT_PROOF_CONTROLS_ONLY",
  source_sha256=b["source_sha256"],functions=1247,canonical800_sha256=sha(result[0]),
  actual_proof_sha256=sha(enc(result[1])),proof_controls=checks,original_tuple_refusals=11,explicit_bridge_refusals=40)
def resources(c):
 b=c["basis"];directory=b["directories"]["original35_activation1217_common_resources_templates_v1"]
 own=json.loads(c["current"][directory+"/template-contract.json"])
 def module(name,role):return load(T/directory/name,own["inputs"][name],role)
 binder=module("bind.py","original35_exact1247_resource_binder")
 marker,contract,raw,captured=binder.source_contract(sha(c["current"][directory+"/template-contract.json"]))
 need(contract==own and raw==c["current"][directory+"/template-contract.json"],"entire real resource declaration and inverse")
 bridge=c["bridge"]
 actual=marker.functions(read(bridge.SOURCE_OUT/"sealed/aggregate.hepta",b["source_sha256"]))
 canonical=marker.functions(read(bridge.SOURCE_OUT/"sealed/canonical800.hepta",bridge.CANONICAL))
 source=module("source_controls.py","original35_exact1247_original_marker_controls")
 extra=module("marker_controls.py","original35_exact1247_full_marker_domain_controls")
 physical=module("physical_controls.py","original35_exact1247_complete_owner_controls")
 first=source.run(marker,actual[marker.ALIAS],canonical[marker.ALIAS])
 second=extra.run(marker,actual,canonical)
 third=physical.run(marker,read(T/directory/"original-owner-state.py",own["inputs"]["original-owner-state.py"]))
 need(len(first["controls"])==10 and second["refusal_count"]==52 and third["refusal_count"]==32,"all unchanged 10/52/32 source refusal roles")
 for name,value in captured.items():
  path=name if isinstance(name,Path)else Path(name)
  if path.is_absolute():need(read(path)==value,"all binder-complete source reads")
 return dict(status="PASS_ALL_ORIGINAL_RESOURCE94_SOURCE_REFUSALS_AND_COMPLETE_BINDER_INVERSE_ONLY",
  source=first,marker_domain=second,complete_owner=third,refusals=94,
  actual_seven_resource_execution_performed=False)
def main(a):
 c=setup(a)
 need(not a.output.exists(),"fresh source-control report directory")
 a.output.mkdir(parents=True)
 try:
  result={"identity":identity,"source-callback":source_callback,"resources":resources}[a.stage](c)
  need(not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"no Torch")
  for name,row in list(WATCH.items()):need(len(read(Path(name),row["sha256"]))==row["bytes"],"all complete sources unchanged after execution")
  result.update(source_inputs=WATCH,all_inputs_unchanged=True,actual_cold_admission_executed=False,
   compiler_executed=False,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
  dump(a.output/"report.json",result)
  print(json.dumps({k:v for k,v in result.items()if k not in("source_inputs","proof_controls","source","marker_domain","complete_owner")},sort_keys=True),flush=True)
 except BaseException:
  dump(a.output/"failure.json",dict(status="FAIL_SOURCE_CHECKS",stage=a.stage,traceback=traceback.format_exc(),
   source_inputs=WATCH,native_executed=False,Torch_executed=False));raise
if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--stage",choices=("identity","source-callback","resources"),required=True)
 for name in("expected-self-sha256","expected-preparation-report-sha256","expected-derivation-sha256","expected-bridge-contract-sha256","expected-math-report-sha256"):p.add_argument("--"+name,required=True)
 p.add_argument("--preparation",type=Path,required=True);p.add_argument("--output",type=Path,required=True);main(p.parse_args())
