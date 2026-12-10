#!/usr/bin/env python3
"""Create an isolated Mish qualification envelope with entire original source inverses and all gates."""
import copy,hashlib,importlib.util,json,pathlib,subprocess,sys,time,traceback
BASE=pathlib.Path("/home/qq/heptatorch-work/20261210-96be4b2d");ROOT=BASE/"HeptaTorch"
OWN=ROOT/"tools/current_runtime/integrated_activation1119_ssa_mish"
OUT=BASE/"integrated-activation1119-ssa/mish-source-v1"
SOURCE=BASE/"integrated-activation1119-ssa/source-only-v1/sealed/aggregate.hepta"
PAYLOAD=BASE/"continuation-inputs/integrated1119-ssa-mish-source-v1.json"
PURE=BASE/"native-activation-oracle-v1/python-base/bin/python3.12"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError(message)
def save(path,obj):
 with path.open("x") as f:json.dump(obj,f,sort_keys=True,indent=2);f.write("\n")
OUT.mkdir(parents=True,exist_ok=False);logs=OUT/"logs";logs.mkdir();processes=[]
def stage(name,argv,timeout):
 argv=[str(x) for x in argv];out=logs/(name+".stdout");err=logs/(name+".stderr");started=time.monotonic()
 print(json.dumps(dict(stage=name,status="RUNNING")),flush=True)
 with out.open("xb") as stdout,err.open("xb") as stderr:
  child=subprocess.run(argv,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,timeout=timeout,check=False)
 row=dict(name=name,argv=argv,cwd=str(ROOT),exit_code=child.returncode,seconds=time.monotonic()-started,
  stdout_EOF=True,stderr_EOF=True,stdout_bytes=out.stat().st_size,stderr_bytes=err.stat().st_size,
  stdout_sha256=sha(out.read_bytes()),stderr_sha256=sha(err.read_bytes()),timed_out=False,timeout_seconds=timeout)
 processes.append(row);save(logs/(name+".process.json"),row);print(json.dumps(row,sort_keys=True),flush=True)
 need(child.returncode==0,"actual Mish qualification source stage failed: "+name)
try:
 raw=PAYLOAD.read_bytes();need(sha(raw)=="51a9c894ad274d6daacd8667e5998300d07e4e4f78a0c39bd3768e96037ac08f","whole Mish envelope payload")
 prior_raw=(BASE/"integrated-activation1119-ssa/source-only-v1/report.json").read_bytes()
 need(sha(prior_raw)=="33f14d6dcce7db300d47c78db44f1957ec31c14375e2d1b5d0987eba4e0c827f","complete actual SSA source terminal report")
 prior=json.loads(prior_raw)
 prior_controls_raw=(BASE/"integrated-activation1119-ssa/source-only-v1/source-controls.json").read_bytes()
 need(sha(prior_controls_raw)=="12a49cd4858a95edfd32415a6683945a02a57f18a40c888d4fb17d9840928d6b","all original SSA local source refusal bytes")
 prior_controls=json.loads(prior_controls_raw)
 need(prior["status"]=="PASS_COMPLETE_SOURCE_SEAL_AND_LOCAL_CONTROLS_ONLY" and prior["source_sha256"]=="10b46f82f7a34641d0250c28812f70105190fe30ca95a0b9ab0e25164fd19d71"
  and prior["source_contract_sha256"]=="1010913e2193a082581e4b37dabc08ba0e14af361714bf19b18df7aba0d3282a"
  and prior["project_sha256"]=="94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53"
  and prior_controls["corrupted_candidates"]==61 and prior_controls["production_refusals"]==122 and
  prior["source_seal"]["whole_actual_to_original800_source_chain_verified"],"complete actual SSA1119 source prerequisite")
 OWN.mkdir(exist_ok=False)
 files=json.loads(raw)["files"]
 for name,text in files.items():
  if name.endswith(".py"):compile(text,str(OWN/name),"exec",dont_inherit=True,optimize=0)
  with (OWN/name).open("xb") as f:f.write(text.encode())
 path=OWN/"binding.py";spec=importlib.util.spec_from_file_location("mish1119_prepare_binding",path)
 binding=importlib.util.module_from_spec(spec);sys.modules[spec.name]=binding
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),binding.__dict__)
 derivation=binding.expected_derivation()
 need(binding.canonical(json.loads((OWN/"derivation.json").read_bytes()))==binding.canonical(derivation),"entire original2632 qualifier and reader inverse before source seal")
 save(OUT/"whole-original-derivation.json",derivation)
 record=binding.verify_immediate();inverse_controls=[]
 mutations=[
  ("unknown-field",lambda x:x.update(skip_numeric=True)),
  ("missing-source",lambda x:x["files"].pop("run.py")),
  ("unknown-source",lambda x:x["files"].update(extra=x["files"]["run.py"])),
  ("wrong-original-contract",lambda x:x.update(original_contract_sha256="0"*64)),
  ("changed-original-byte",lambda x:x["files"]["qualify_mish.py"].update(original_text=x["files"]["qualify_mish.py"]["original_text"]+"\n")),
  ("wrong-original-sha",lambda x:x["files"]["binding.py"].update(original_sha256="0"*64)),
  ("unknown-row-field",lambda x:x["files"]["binding.py"].update(allow_partial=True)),
  ("wrong-derived-sha",lambda x:x["files"]["read_mish_record.py"].update(derived_sha256="0"*64)),
  ("missing-edit",lambda x:x["files"]["binding.py"]["replacements"].pop()),
  ("wrong-edit-count",lambda x:x["files"]["run.py"]["replacements"][0].update(count=0)),
  ("changed-edit-target",lambda x:x["files"]["source_controls.py"]["replacements"][0].update(after="0"*64)),
 ]
 for label,mutate in mutations:
  value=copy.deepcopy(record);mutate(value)
  try:binding.verify_immediate(value)
  except ValueError:pass
  else:raise ValueError("damaged immediate1119 source inverse admitted: "+label)
  inverse_controls.append(dict(name=label,sha256=sha(binding.canonical(value).encode()),refused=True))
 need(len(inverse_controls)==11 and binding.verify_immediate()==record,"all11 immediate full-source inverse controls")
 save(OUT/"immediate-inverse-controls.json",dict(status="PASS_ALL11_IMMEDIATE_SOURCE_INVERSE_REFUSALS_ONLY",
  controls=inverse_controls,production_refusals=11,whole_immediate1119_byte_inverse=True,native_execution_performed=False))
 core=[PURE,"-I","-S","-B"]
 stage("entire1119-original800-source-binding",[*core,OWN/"seal.py","--source",SOURCE,"--output",OUT/"source-binding"],1800)
 stage("all27-source-refusals",[*core,OWN/"source_controls.py","--output",OUT/"source-controls.json"],600)
 source_report=json.loads((OUT/"source-binding/report.json").read_bytes());controls=json.loads((OUT/"source-controls.json").read_bytes())
 need(source_report["status"]=="PASS_QUALIFICATION_SOURCE_BINDING_ONLY" and source_report["whole_actual_to_original800_source_chain_verified"]
  and controls["status"]=="PASS_QUALIFICATION_SOURCE_CONTROLS_ONLY" and controls["total_refusals"]==27,
  "all complete source binding and mutation controls")
 need(all((OWN/name).read_bytes()==text.encode() for name,text in files.items()),"all actual qualification sources unchanged")
 result=dict(status="PASS_MISH1119_SSA_QUALIFICATION_SOURCE_ONLY",source_sha256=binding.SOURCE,
  candidate_project_sha256=binding.PROJECT,candidate_contract_sha256=binding.CONTRACT,functions=1119,
  qualification_contract_sha256=sha((OWN/"source-contract.json").read_bytes()),source_binding_report_sha256=sha((OUT/"source-binding/report.json").read_bytes()),
  source_controls_report_sha256=sha((OUT/"source-controls.json").read_bytes()),whole_original_byte_inverse=True,
  complete_original_numerical_predicates_unchanged=True,cases=2632,lifecycle_cases=26,native_processes=167,
  source_refusals=27,immediate_inverse_refusals=11,complete_immediate1119_qualification_source_inverse=True,
  immediate_inverse_report_sha256=sha((OUT/"immediate-inverse-controls.json").read_bytes()),
  processes=processes,native_execution_performed=False,numerical_qualification_transferred=False)
 save(OUT/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
except BaseException:
 save(OUT/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),processes=processes));raise
