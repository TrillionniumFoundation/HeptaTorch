#!/usr/bin/env python3
"""Complete original206, two source bindings and12570 inputs for one admitted exact1247 pair."""
import argparse,copy,hashlib,json,os,re,stat,subprocess,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
SOURCE="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
PROJECT="0b5622b96e1f3444e5c2e0196dac11296532797bd532844b50e325ca7c558d6e"
CONTRACT="44726b8272aa5edeaae4c399438649240b953b3e59a14549919f3eb89f5a51b9"
VERIFIER_PROJECT="7eef8e432ae04f0907de12a750afe4f16e1859f3f32757ec3007de9d89a6536a"
VERIFIER_CONTRACT="03386b40ba681a7387c1f3cbb2fa8766c79f1ac87b7e3d1199bfd3d7e62baa99"
CORE=T/"original35_activation1247_exact_v2"
REPAIR=Path(__file__).resolve().parent
CORE_CONTRACT="ab9cf81401f5edfda687c21579f3cfbf23b0fa2b46753bae42db4d6a4f236721"
TEMPLATES={"dtype":(T/"original35_activation1247_exact_dtype_templates_v2","d7959324e52d86db4df8bf54f644bc8eec3048ba3f0120426c2735f13eec2115"),
 "resources":(T/"original35_activation1247_exact_resources_templates_v2","3c01e3a8e0470bd28f28573cd2344507f28fbfc12467a20dbeb891d1c155f5c1")}
ORACLE=Path("/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/oracle/bin/python")
ENV={"PATH":"/bin:/usr/bin","LANG":"C.UTF-8","LC_ALL":"C.UTF-8","ATEN_CPU_CAPABILITY":"avx2","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1","PYTHONDONTWRITEBYTECODE":"1"}
SENTINEL="__EXACT1247_UNIQUE_COLD_JOB_REQUIRED__"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,h=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"regular single-link complete input")
 b=p.read_bytes();z=p.lstat();keys=("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")
 need(tuple(getattr(a,k)for k in keys)==tuple(getattr(z,k)for k in keys)and len(b)==a.st_size and(h is None or sha(b)==h),"stable full input "+str(p));return b
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(0o600)
def save(p,v):write(p,enc(v))
def require_runtime_binding(v):
 need(v["source_sha256"]==SOURCE and v["project_sha256"]==PROJECT and v["source_contract_sha256"]==CONTRACT,"exact source identity")
 need(v["source_verifier_project_sha256"]==VERIFIER_PROJECT and v["source_verifier_contract_sha256"]==VERIFIER_CONTRACT,"exact separate source verifier identity")
 need(type(v["cold_job_id"])is str and re.fullmatch(r"[0-9a-f]+-[0-9a-f]+-[0-9a-f]+",v["cold_job_id"])is not None,"known unique actual job, never placeholder")
 need(type(v["source_variants"])is int and v["source_variants"]>0 and type(v["source_refusals"])is int and v["source_refusals"]==2*v["source_variants"],"explicit complete original control population")
 for k in ("cold_terminal_sha256","chain_sha256","native_sha256","admission_sha256"):
  need(type(v[k])is str and re.fullmatch("[0-9a-f]{64}",v[k])is not None,"exact actual complete hash "+k)
 need(type(v["build_sha256"])is list and len(v["build_sha256"])==2 and len(set(v["build_sha256"]))==2 and all(re.fullmatch("[0-9a-f]{64}",h)for h in v["build_sha256"]),"both distinct actual build receipts")
 return v
def rebind_sources(family,files,job,variants,refusals):
 need(family in ("dtype","resources"),"one original helper family")
 need(type(job)is str and re.fullmatch(r"[0-9a-f]+-[0-9a-f]+-[0-9a-f]+",job)is not None,"unique actual cold job")
 need(type(variants)is int and variants>0 and type(refusals)is int and refusals==2*variants,"actual complete cold population")
 original=dict(files);result=dict(files);old=result["bind.py"].decode()
 edits=[dict(before='COLD_JOB = "'+SENTINEL+'"',after='COLD_JOB = "'+job+'"',count=1)]
 if family=="resources":
  edits.extend([dict(before="COLD_VARIANTS = None",after="COLD_VARIANTS = "+str(variants),count=1),
   dict(before="COLD_REFUSALS = None",after="COLD_REFUSALS = "+str(refusals),count=1)])
 text=old
 for e in edits:
  need(text.count(e["before"])==1 and e["after"]not in text,"one explicit cold-only source role")
  text=text.replace(e["before"],e["after"],1)
 inverse=text
 for e in reversed(edits):
  need(inverse.count(e["after"])==1,"one cold-only inverse")
  inverse=inverse.replace(e["after"],e["before"],1)
 need(inverse==old,"entire frozen unbound binder restored")
 result["bind.py"]=text.encode();compile(result["bind.py"],"<exact-cold-bound-binder>","exec",dont_inherit=True,optimize=0)
 if family=="resources":
  proof=json.loads(result["bind.derivation.json"])
  need(proof["derived_sha256"]==sha(original["bind.py"]),"complete preceding original binder inverse")
  proof["edits"].extend(edits);proof["derived_sha256"]=sha(result["bind.py"])
  inverse=text
  for e in reversed(proof["edits"]):
   need(inverse.count(e["after"])==e["count"],"complete original binder inverse role")
   inverse=inverse.replace(e["after"],e["before"],e["count"])
  need(inverse.encode()==result["binder-parent.py"],"whole original actual206 binder inverse")
  result["bind.derivation.json"]=enc(proof)
 contract=json.loads(result["template-contract.json"])
 contract["inputs"]={n:sha(result[n])for n in contract["inputs"]}
 result["template-contract.json"]=enc(contract)
 changed={n for n in result if result[n]!=original[n]}
 need(changed==({"bind.py","template-contract.json"} if family=="dtype"else{"bind.py","bind.derivation.json","template-contract.json"}),"only declared cold metadata source changes")
 return result,dict(family=family,edits=edits,complete_unbound_binder_byte_inverse=True,changed_files=sorted(changed),
  original_sha256={n:sha(b)for n,b in original.items()},derived_sha256={n:sha(b)for n,b in result.items()},
  all_numeric_owner_resource_and_original206_predicates_unchanged=True)
def main(a):
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and Path.cwd()==R,"original pure CPython3.12 source preparation")
 context=require_runtime_binding(json.loads(read(a.context,a.expected_context_sha256)))
 out=a.output.absolute();prepared=a.prepared.absolute()
 need(not out.exists()and not prepared.exists()and out!=prepared and not out.is_relative_to(R)and not prepared.is_relative_to(R),"fresh independent source preparation")
 out.mkdir(parents=True);inputs={};processes=[]
 def bind(p,h=None):
  p=Path(p).resolve(strict=True);raw=read(p,h);row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(p.stat().st_mode))
  need(str(p)not in inputs or inputs[str(p)]==row,"one immutable source input");inputs[str(p)]=row;return raw
 def stage(name,argv):
  start=time.monotonic();timed_out=False;code=None;error=None
  print(json.dumps(dict(stage=name,status="RUNNING",argv=list(map(str,argv)))),flush=True)
  with(out/(name+".stdout")).open("xb")as so,(out/(name+".stderr")).open("xb")as se:
   try:code=subprocess.run(list(map(str,argv)),cwd=R,env=ENV,stdin=subprocess.DEVNULL,stdout=so,stderr=se,timeout=7200,check=False).returncode
   except BaseException:error=traceback.format_exc();timed_out="TimeoutExpired"in error
  row=dict(name=name,argv=list(map(str,argv)),seconds=time.monotonic()-start,exit_code=code,timed_out=timed_out,timeout_seconds=7200,error=error,stdout_EOF=error is None,stderr_EOF=error is None)
  for channel in("stdout","stderr"):
   raw=read(out/(name+"."+channel));row[channel+"_bytes"]=len(raw);row[channel+"_sha256"]=sha(raw)
  processes.append(row);save(out/(name+".process.json"),row)
  need(code==0 and error is None and row["stderr_bytes"]==0,"complete unchanged-budget source stage "+name)
 try:
  bind(Path(__file__).resolve(),a.expected_self_sha256);bind(a.context,a.expected_context_sha256)
  repair_raw=bind(REPAIR/"admission.py")
  repair_ns={"__name__":"original35_wrapped_preparation_admission","__file__":str(REPAIR/"admission.py")}
  exec(compile(repair_raw,str(REPAIR/"admission.py"),"exec",dont_inherit=True,optimize=0),repair_ns)
  repair_proof=repair_ns["verify"](REPAIR,a.expected_repair_contract_sha256,bind)
  save(out/"wrapped-dispatch-package-admission.json",repair_proof)
  cold=Path(context["cold_root"]).resolve(strict=True);need(not(cold/"failure.json").exists(),"no unique cold failure")
  terminal=json.loads(bind(cold/"authoritative-terminal.json",context["cold_terminal_sha256"]))
  need(terminal["job_id"]==context["cold_job_id"]and terminal["state"]=="succeeded"and terminal["exit_code"]==0 and terminal["output_complete"]is terminal["output_durable"]is True and terminal["timed_out"]is terminal["cancelled"]is False,"actual unique cold terminal")
  chain=json.loads(bind(cold/"chain.json",context["chain_sha256"]))
  need(chain["source_sha256"]==SOURCE and chain["project_sha256"]==PROJECT and chain["source_contract_sha256"]==CONTRACT and chain["native_sha256"]==context["native_sha256"]and chain["build_sha256"]==context["build_sha256"],"one complete actual source and image")
  population=json.loads(bind(cold/"two-cold/source-controls.json",chain["source_controls_sha256"]))
  need(population["status"]=="PASS_SOURCE_CONTROLS_ONLY"and population["corrupted_candidates"]==context["source_variants"]and population["production_refusals"]==context["source_refusals"]and population["inherited111_executions"]==1,"complete exact original cold controls")
  admission=Path(context["admission"]).resolve(strict=True);admitted=json.loads(bind(admission,context["admission_sha256"]));ap=admitted["profile"]
  need(admitted["status"]=="PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY"and admitted["numerical_qualification_transferred"]is False and ap["source_sha256"]==SOURCE and ap["native_sha256"]==context["native_sha256"]and ap["functions"]==1247 and ap["units"]==25 and[ap["build_sha256"],ap["second_build_sha256"]]==context["build_sha256"],"full original76 admission reused with no old-image qualification")
  own=json.loads(bind(CORE/"source-contract.json",CORE_CONTRACT))
  for name,pin in own["inputs"].items():bind(CORE/name,pin)
  cb=admitted["source_inverse_implementation"];need(cb==dict(path=str(CORE/"source_callback.py"),sha256=own["inputs"]["source_callback.py"]),"exact complete common source callback")
  python=[sys.executable,"-I","-S","-B"];bound={}
  suffix=sha(str(prepared).encode())[:12]
  for family,(parent,pin)in TEMPLATES.items():
   contract=json.loads(bind(parent/"template-contract.json",pin))
   files={"template-contract.json":enc(contract)}
   need(files["template-contract.json"]==read(parent/"template-contract.json",pin),"canonical complete source contract bytes")
   for name,h in contract["inputs"].items():files[name]=bind(parent/name,h)
   need({p.relative_to(parent).as_posix()for p in parent.rglob("*")if p.is_file()}==set(files),"complete original helper directory")
   generated,proof=rebind_sources(family,files,context["cold_job_id"],context["source_variants"],context["source_refusals"])
   root=T/("original35_activation1247_exact_"+family+"_cold_templates_"+suffix);destination=T/("original35_activation1247_exact_"+family+"_bound_"+suffix)
   need(not root.exists()and not destination.exists(),"one fresh explicit cold template and future bound family")
   root.mkdir()
   for name,raw in generated.items():write(root/name,raw)
   save(out/(family+"-cold-source-derivation.json"),proof)
   bound[family]=dict(templates=str(root),template_contract_sha256=sha(generated["template-contract.json"]),directory=str(destination))
  stage("all206-original-inverses-and-full-validation-tree",python+[REPAIR/"prepare_execution.py","--admission",admission,"--expected-admission-sha256",context["admission_sha256"],"--output",prepared,"--validation-source","/home/qq/heptatorch-work/20261209-4aeb/fixed-validation-inputs-v1"])
  base_raw=bind(prepared/"preparation.json");base=json.loads(base_raw);base_sha=sha(base_raw)
  need(base["status"]=="PREPARED_ALL206_SOURCE_INVERSES_ONLY"and base["source_sha256"]==SOURCE and base["native_sha256"]==context["native_sha256"]and base["functions"]==1247 and base["units"]==25 and base["original_files"]==base["whole_file_inverse_files"]==206,"complete original206 baseline")
  need((base["original_groups"],base["original_cases"],base["additional_f64_cases"],base["additional_f64_sessions"])==(35,16365,1124,1175)and base["native_execution_performed"]is base["reference_execution_performed"]is base["numerical_qualification_transferred"]is False,"unchanged whole denominators")
  for family,row in bound.items():
   directory=Path(row["directory"]);stage("bind-"+family,python+[Path(row["templates"])/"bind.py","--expected-template-contract-sha256",row["template_contract_sha256"],"--prepared",prepared,"--expected-base-preparation-sha256",base_sha,"--expected-native-sha256",context["native_sha256"],"--cold-terminal",cold/"authoritative-terminal.json","--expected-cold-terminal-sha256",context["cold_terminal_sha256"],"--output",directory])
   receipt_raw=bind(directory/"binding.json");receipt=json.loads(receipt_raw)
   need(receipt["original_files_verified"]==206 and receipt["source_sha256"]==SOURCE and receipt["native_sha256"]==context["native_sha256"]and receipt["baseline_modified"]is receipt["native_executed"]is receipt["Torch_executed"]is receipt["numerical_qualification_transferred"]is False,"entire actual206 binding and no numerical credit")
   for name,file in receipt["outputs"].items():need(len(bind(directory/name,file["sha256"]))==file["bytes"],"whole bound source")
   row.update(binding_sha256=sha(receipt_raw),outputs=receipt["outputs"])
  need(bind(prepared/"preparation.json")==base_raw,"both bindings keep baseline unchanged")
  dt=Path(bound["dtype"]["directory"]);rs=Path(bound["resources"]["directory"])
  stage("unique12570-fixed-reference",[ORACLE,"-I","-B",dt/"prepare_unique_reference.py","--source-repository",R,"--prepared",prepared,"--expected-preparation-sha256",base_sha,"--output",prepared/"unique-reference-preparation.json"])
  physical_raw=bind(prepared/"unique-reference-preparation.json");physical=json.loads(physical_raw)
  need(physical["status"]=="PREPARED_COMPLETE_UNIQUE_FIXED_REFERENCE_INPUTS_ONLY"and physical["files"]==12570 and physical["all_destination_link_counts_one"]is True and physical["native_executed"]is physical["Torch_executed"]is False,"12570 complete independent original references")
  stage("complete-resource-source-extension",python+[rs/"prepare.py","--prepared",prepared,"--expected-base-preparation-sha256",base_sha])
  resource_raw=bind(prepared/"resource-preparation.json");resource=json.loads(resource_raw)
  need(resource["status"]=="PREPARED_ALL206_INVERSES_AND_ACTUAL_MARKER_SPECIALIZATION_ONLY"and resource["original_files"]==206 and resource["all206_complete_source_inverses_verified"]is True and resource["source_sha256"]==SOURCE and resource["native_sha256"]==context["native_sha256"]and resource["original7_runtime_PASS_granted"]is False,"same complete resource source extension")
  stage("exact-original87-F64-source-extension",python+[dt/"prepare_f64.py","--prepared",prepared,"--expected-base-preparation-sha256",base_sha])
  f64_raw=bind(prepared/"f64-successor-preparation.json");f64=json.loads(f64_raw)
  need(f64["status"]=="PREPARED_ALL206_AND_EXACT_ORIGINAL87_SQRT_SOURCE_ONLY"and f64["source_sha256"]==SOURCE and f64["native_sha256"]==context["native_sha256"],"complete original87 F64 source extension")
  stage("complete-unified206-source-seal",python+[dt/"prepare_original35.py","--prepared",prepared,"--expected-base-preparation-sha256",base_sha,"--expected-resource-preparation-sha256",sha(resource_raw),"--expected-f64-preparation-sha256",sha(f64_raw),"--expected-physical-preparation-sha256",sha(physical_raw)])
  final_raw=bind(prepared/"unified-preparation.json");final=json.loads(final_raw)
  need(final["status"]=="PREPARED_UNIFIED_ALL206_RESOURCE_F64_AND_UNIQUE_HALF_ONLY"and final["source_sha256"]==SOURCE and final["native_sha256"]==context["native_sha256"]and final["original_files"]==206 and final["all206_whole_file_inverses_verified"]is True and final["fixed_reference_unique_files"]==12570,"complete unified source seal")
  need((final["original35_groups"],final["original35_cases"],final["mandatory_F64_cases"],final["mandatory_F64_sessions"])==(35,16365,1124,1175)and final["numerical_qualification_granted"]is False,"all original denominators and no inherited PASS")
  for path,row in list(inputs.items()):need(sha(read(path))==row["sha256"]and stat.S_IMODE(Path(path).stat().st_mode)==row["mode"],"all complete source inputs unchanged")
  result=dict(status="PREPARED_EXACT1247_UNIFIED206_WITH_RESOURCE_F64_AND_UNIQUE12570_ONLY",source_sha256=SOURCE,project_sha256=PROJECT,source_contract_sha256=CONTRACT,native_sha256=context["native_sha256"],cold_job_id=context["cold_job_id"],prepared=str(prepared),base_preparation_sha256=base_sha,unified_preparation_sha256=sha(final_raw),resource_preparation_sha256=sha(resource_raw),f64_preparation_sha256=sha(f64_raw),physical_preparation_sha256=sha(physical_raw),dtype_implementation=str(dt),resource_implementation=str(rs),bindings=bound,original35_source_contract_sha256=bound["dtype"]["outputs"]["original35-source-contract.json"]["sha256"],resource_source_contract_sha256=bound["resources"]["outputs"]["source-contract.json"]["sha256"],original35_runner_sha256=bound["dtype"]["outputs"]["run_original35.py"]["sha256"],original_files=206,original_groups=35,original_cases=16365,F64_cases=1124,F64_sessions=1175,inputs=inputs,processes=processes,native_executed=False,Torch_executed=False,new_cold_started=False,numerical_qualification_transferred=False,original_deadlines_and_denominators_changed=False)
  save(out/"report.json",result);print(json.dumps({k:v for k,v in result.items()if k not in("inputs","processes","bindings")},sort_keys=True),flush=True)
 except BaseException:
  save(out/"failure.json",dict(status="FAIL_COMMON_SOURCE_PREPARATION",traceback=traceback.format_exc(),inputs=inputs,processes=processes,native_executed=False,new_cold_started=False,automatic_retry=False));raise
if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__)
 for n in("context","prepared","output"):p.add_argument("--"+n,type=Path,required=True)
 for n in("expected-context-sha256","expected-self-sha256","expected-repair-contract-sha256"):p.add_argument("--"+n,required=True)
 main(p.parse_args())
