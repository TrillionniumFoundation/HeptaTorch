#!/usr/bin/env python3
"""Actual strict package, complete inverses and35 full-source route corruptions."""
import argparse,copy,hashlib,json,stat,subprocess,sys,time,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main(a):
 O=a.output.absolute();need(not O.exists()and not O.is_relative_to(HERE),"fresh separate control evidence");O.mkdir(parents=True);start=time.monotonic();watch={}
 def read(p,h=None):
  p=Path(p);x=p.lstat();need(stat.S_ISREG(x.st_mode)and x.st_nlink==1 and not p.is_symlink(),"regular single-link source")
  b=p.read_bytes();z=p.lstat();need((x.st_dev,x.st_ino,x.st_size,x.st_mode,x.st_mtime_ns,x.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mode,z.st_mtime_ns,z.st_ctime_ns)and len(b)==x.st_size and(h is None or sha(b)==h),"stable complete input")
  r=dict(bytes=len(b),sha256=sha(b));need(str(p)not in watch or watch[str(p)]==r,"one full source identity");watch[str(p)]=r;return b
 def save(p,x):
  with p.open("xb")as f:f.write(enc(x))
 try:
  c_raw=read(HERE/"source-contract.json",a.expected_contract_sha256);c=json.loads(c_raw)
  raw=read(HERE/"admission.py",c["local_inputs"]["admission.py"]);m=types.ModuleType("wrapped_preparation_controls_admission");m.__file__=str(HERE/"admission.py")
  exec(compile(raw,m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__)
  positive=m.verify(HERE,a.expected_contract_sha256,read);save(O/"positive-package-admission.json",positive)
  bad=[]
  def add(label,edit):
   v=copy.deepcopy(c);edit(v);bad.append((label,v))
  add("unknown-contract-field",lambda v:v.update(extra=True))
  for key in c:add("missing-"+key,lambda v,k=key:v.pop(k))
  for key in("source_sha256","native_sha256"):add("changed-"+key,lambda v,k=key:v.update({k:"0"*64}))
  add("boolean-functions",lambda v:v.update(functions=True))
  add("wrong-unit-count",lambda v:v.update(units=24))
  add("missing-source-input",lambda v:v["local_inputs"].pop("routes_adapter.py"))
  add("unknown-source-input",lambda v:v["local_inputs"].update({"unknown.py":"0"*64}))
  for key in m.DERIVED:add("changed-complete-derived-"+key,lambda v,k=key:v["local_inputs"].update({k:"0"*64}))
  add("changed-previous-live-source",lambda v:v["originals"]["run.py"].update(sha256="0"*64))
  add("changed-original-prefix",lambda v:v["dependencies"].update({str(Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/original35_activation1247_after_mode_readback_v1/prefix_admission.py")):"0"*64}))
  add("reduced-original206",lambda v:v["original_counts"].update(source_files=205))
  add("reduced-original35",lambda v:v["original_counts"].update(cases=16364))
  add("reduced-F64",lambda v:v["original_counts"].update(F64_cases=1123))
  add("raised-original-budget",lambda v:v["stage_budgets"].update(preparation_each=7201))
  add("lost-previous-failure",lambda v:v["previous_failure"].update(preserved=False))
  for key in("original_callback_unchanged","original_completed_prefix_unchanged"):add("not-"+key,lambda v,k=key:v.update({k:False}))
  for key in("native_executed","qualification_transferred"):add("false-credit-"+key,lambda v,k=key:v.update({k:True}))
  add("changed-original-rewrite",lambda v:v["declaration_domain"]["original_rewrite"].update(sha256="0"*64))
  add("lost-b13a-failure",lambda v:v["declaration_domain"].update(old_failure_preserved=False))
  add("changed-b13a-job",lambda v:v["declaration_domain"].update(preserved_failure_job_id="wrong"))
  add("added-original-declaration",lambda v:v["declaration_domain"].update(derived_declarations=25))
  add("removed-original206-and800",lambda v:v["declaration_domain"].update(original800_and206_still_required=False))
  add("declaration-source-false-native-credit",lambda v:v["declaration_domain"].update(source_gate_grants_numerical_qualification=True))
  results=[]
  for label,v in bad:
   refused=False
   try:m.validate_contract(v)
   except (AssertionError,ValueError,KeyError,TypeError):refused=True
   need(refused,"real contract predicate rejects "+label);results.append(dict(label=label,rejected=True,sha256=sha(enc(v))))
  route=O/"routes";argv=[sys.executable,"-I","-S","-B",str(HERE/"route_controls.py"),"--output",str(route)]
  with(O/"routes.stdout").open("xb")as so,(O/"routes.stderr").open("xb")as se:
   rc=subprocess.run(argv,cwd="/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch",stdin=subprocess.DEVNULL,stdout=so,stderr=se,timeout=60,check=False).returncode
  need(rc==0 and not(O/"routes.stderr").read_bytes(),"all35 actual complete-source route corruptions")
  proof=json.loads(read(route/"report.json"));need(proof["negative_controls"]==35 and proof["whole_original_module_inverse"]is True and proof["source_sha256"]==c["source_sha256"]and proof["native_executed"]is False,"entire route proof report")
  need(proof["actual_original_rewrite"]is True and proof["old_b13a_failure_reproduced"]is True and proof["whole_old_new_positive_proofs_equal"]is True and proof["declaration_refusals"]==8 and len(proof["declaration_controls"])==8 and all(x["rejected"]is True for x in proof["declaration_controls"]),"actual complete declaration and original rewrite gate")
  for path,row in list(watch.items()):read(path,row["sha256"])
  result=dict(status="PASS_WRAPPED_DISPATCH_PREPARATION_COMPLETE_INVERSES_AND_CONTROLS_ONLY",source_contract_sha256=a.expected_contract_sha256,
   source_sha256=c["source_sha256"],native_sha256=c["native_sha256"],contract_refusals=len(results),route_source_refusals=35,declaration_source_refusals=8,actual_original_rewrite=True,preserved_b13a_failure=True,
   contract_controls=results,whole_original_module_inverses=positive["whole_original_module_inverses"],
   whole_preceding_package_inverses=positive["whole_preceding_package_inverses"],
   original_rewrite_sha256=m.DECLARATION_DOMAIN["original_rewrite"]["sha256"],
   route_report_sha256=sha((route/"report.json").read_bytes()),positive_package_sha256=sha((O/"positive-package-admission.json").read_bytes()),
   original_counts=c["original_counts"],original_stage_budgets=c["stage_budgets"],inputs=watch,
   native_executed=False,Torch_executed=False,complete800_reexecuted=False,original206_executed=False,qualification_transferred=False,
   seconds=time.monotonic()-start)
  save(O/"report.json",result);print(json.dumps({k:result[k]for k in("status","contract_refusals","route_source_refusals","source_contract_sha256","seconds")}),flush=True)
 except BaseException:
  save(O/"failure.json",dict(traceback=traceback.format_exc(),inputs=watch,native_executed=False));raise
if __name__=="__main__":
 ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);ap.add_argument("--expected-contract-sha256",required=True);main(ap.parse_args())
