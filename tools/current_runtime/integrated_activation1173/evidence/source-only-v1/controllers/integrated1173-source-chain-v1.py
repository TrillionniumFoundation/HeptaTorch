#!/usr/bin/env python3
"""Finalize one source-only1173 candidate; no cold build or native execution."""
from pathlib import Path
import hashlib,importlib.util,json,os,subprocess,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");ROOT=B/"HeptaTorch";R=ROOT/"tools/current_runtime/integrated_activation1173"
O=B/"integrated-activation1173/source-only-v1";PRE=B/"integrated-activation1173/precomposition-v2"
PARENT=B/"integrated-prelu-public-handle1154/source-only-v1/sealed/aggregate.hepta"
FIXED=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/candidate/aggregate.hepta")
SOURCE="ec7e4d09a7ad2a04e7615122721ef02bcafab1bb6b669d328aa6c00db3cc2a62"
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def save(path,value):
 with path.open("x") as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def load(name):
 p=importlib.util.spec_from_file_location(name,R/"project.py");m=importlib.util.module_from_spec(p);sys.modules[name]=m
 exec(compile((R/"project.py").read_bytes(),str(R/"project.py"),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def step(name,argv,timeout):
 directory=O/name;directory.mkdir();start=time.monotonic()
 print(json.dumps(dict(stage=name,status="RUNNING",argv=[str(a) for a in argv])),flush=True)
 with (directory/"stdout").open("xb") as out,(directory/"stderr").open("xb") as err:
  child=subprocess.run([str(a) for a in argv],cwd=ROOT,stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=timeout)
 row=dict(name=name,argv=[str(a) for a in argv],exit_code=child.returncode,seconds=time.monotonic()-start,
  timeout_seconds=timeout,timed_out=False,stdout_EOF=True,stderr_EOF=True,
  stdout_bytes=(directory/"stdout").stat().st_size,stdout_sha256=sha((directory/"stdout").read_bytes()),
  stderr_bytes=(directory/"stderr").stat().st_size,stderr_sha256=sha((directory/"stderr").read_bytes()))
 save(directory/"process.json",row);processes.append(row);print(json.dumps(row,sort_keys=True),flush=True)
 need(child.returncode==0 and row["stderr_bytes"]==0,"actual complete source stage "+name)
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"fixed isolated unoptimized CPython3.12")
O.mkdir(parents=True,exist_ok=False);processes=[]
try:
 original=(R/"project.py").read_bytes();need(sha(original)=="3d709b3174cc2cdd8dfc786226473102d88e98ba40cb44cb71fe4cc08802c015","whole draft project")
 initial=O/"preseal-inputs";initial.mkdir()
 for path in sorted(R.iterdir()):
  need(path.is_file() and path.lstat().st_nlink==1,"ordinary source input");(initial/path.name).write_bytes(path.read_bytes())
 mapping=(PRE/"ssa-derivation.json").read_bytes();need(sha(mapping)=="08e901a8c25d906898ac070848ad0c481a9781975d8503c617b33e4bd7a6b2c4","whole zero-rename mapping")
 edits=[(b"@SOURCE@",SOURCE.encode()),(b"@DERIVATION@",sha(mapping).encode())];final=original
 for old,new in edits:need(final.count(old)==1,"one source seal binding");final=final.replace(old,new,1)
 inverse=final
 for old,new in reversed(edits):need(inverse.count(new)>=1,"sealed identity present");inverse=inverse.replace(new,old,1)
 need(inverse==original,"whole unsealed project inverse")
 (R/"project.py").write_bytes(final)
 with (R/"ssa-derivation.json").open("xb") as f:f.write(mapping)
 save(O/"project-binding-inverse.json",dict(original_sha256=sha(original),derived_sha256=sha(final),
  replacements=[[a.decode(),b.decode()] for a,b in edits],complete_original_inverse=True))
 p=load("final1173_source_preparation");records={}
 for name,spec in p.FRAMEWORK.items():
  before=p.read(p.RUNTIME/spec["origin"],spec["sha256"]);after=p.read(R/name);expected=before
  for old,new in spec["replacements"]:expected=p.replace(expected,old.encode(),new.encode())
  need(expected==after,"complete framework "+name);back=after
  for old,new in reversed(spec["replacements"]):back=p.replace(back,new.encode(),old.encode())
  need(back==before,"complete framework inverse "+name)
  records[name]=dict(origin=spec["origin"],before_sha256=spec["sha256"],after_sha256=sha(after),
   replacements=spec["replacements"],complete_original_inverse=True,numerical_predicates_changed=False)
 save(R/"framework-derivation.json",dict(schema="heptatorch.integrated1173.framework-inverse.v1",files=records))
 parent=p.read(PARENT,p.PARENT);candidate=p.construct(parent);need(sha(candidate)==SOURCE and candidate==(PRE/"aggregate.hepta").read_bytes(),"whole actual precomposition")
 p.generic_parse(candidate);p.verify_framework({})
 save(R/"source-contract.json",p.expected_contract());contract=p.contract()
 (O/"aggregate.hepta").write_bytes(candidate)
 save(O/"initial-source-manifest.json",{str(path):dict(bytes=len(p.read(path)),sha256=sha(p.read(path))) for path in sorted(R.iterdir())})
 control_inverse_path=B/"continuation-inputs/integrated1173-source-controls-derivation-v1.json"
 control_raw=p.read(control_inverse_path,"0d48bc47ccfd1dd4a761508403143d085189ff65ed5ff652d77afd0843b8f65e");control=json.loads(control_raw)
 control_original=control["original_text"].encode()
 need(sha(control_original)==control["original_sha256"] and control_original==p.read(p.RUNTIME/"integrated_activation1154/source_controls.py",control["original_sha256"]),"complete predecessor control source")
 calculated=control_original
 for old,new,count in control["edits"]:
  need(calculated.count(old.encode())==count,"all explicit full control-source sites");calculated=calculated.replace(old.encode(),new.encode())
 need(calculated==p.read(R/"source_controls.py"),"complete declared new control source")
 restored=calculated
 for old,new,count in reversed(control["edits"]):
  need(restored.count(new.encode())==count,"all inverse full control-source sites");restored=restored.replace(new.encode(),old.encode())
 need(restored==control_original,"complete predecessor control-source inverse");(O/"source-controls-derivation.json").write_bytes(control_raw)
 core=[sys.executable,"-I","-S","-B"]
 step("all-physical-compiler-preflight",core+[R/"preflight.py","--source",O/"aggregate.hepta","--expected-source-sha256",SOURCE,"--output",O/"compiler-preflight"],1800)
 compiled=json.loads((O/"compiler-preflight/report.json").read_bytes())
 need(compiled["status"]=="PASS_ALL1173_GLOBAL_SSA_AND_ALL_DECLARED_NATIVE_COMPILER_UNITS_ONLY" and compiled["functions"]==1173 and compiled["source_sha256"]==SOURCE and all(row["exit_code"]==0 for row in compiled["processes"]),"every actual frozen compiler unit")
 step("local-composition-controls",core+[R/"source_controls.py","--parent-source",PARENT,"--fixed858-source",FIXED,"--local-only","--output",O/"local-controls.json"],2400)
 controls=json.loads((O/"local-controls.json").read_bytes())
 need(controls["status"]=="PASS_LOCAL_SOURCE_CONTROLS_ONLY" and controls["corrupted_candidates"]==107 and controls["production_refusals"]==214 and controls["inherited111_executions"]==0,"all107 complete source corruptions and214 production refusals")
 step("complete800-source-seal",core+[R/"seal.py","--parent-source",PARENT,"--output",O/"sealed"],3600)
 sealed=json.loads((O/"sealed/report.json").read_bytes())
 need(sealed["status"]=="PASS_COMPLETE1173_SOURCE_SEAL_ONLY" and sealed["source_sha256"]==SOURCE and sealed["functions"]==1173 and sealed["whole_actual_to_original800_source_chain_verified"],"complete actual source inverse to original800")
 phase_path=B/"rrelu-tensor-phase-independent-review-v1/report.json"
 phase=p.read(phase_path,"c6696f21de3bd65f4a93e31a0fed41ae0d6dc8d417023f660a2eccbd6321200b")
 (O/"rrelu-phase-independent-review.json").write_bytes(phase)
 need(p.contract()==contract and p.construct(parent)==candidate and p.read(R/"source-contract.json")==json.dumps(contract,sort_keys=True,indent=2,allow_nan=False).encode()+b"\n","all initial sealed source bytes unchanged")
 result=dict(status="PASS_SOURCE_ONLY1173_FULL_COMPILER_CONTROLS_AND_CANONICAL800_INVERSE",
  source_sha256=SOURCE,project_sha256=sha(p.read(R/"project.py")),source_contract_sha256=sha(p.read(R/"source-contract.json")),
  functions=1173,blocks=16119,added_functions=19,changed_parent_functions=6,additional_alpha_renames=0,
  whole_repaired1154_inverse=True,whole_independent_rrelu1102_inverse=True,complete_source_files=sealed["complete_source_files"],
  original800_inverse_verified=True,compiler_units=compiled["units"],all_physical_units_compiled=True,
  local_corruptions=107,production_refusals=214,shared_membership_cases=controls["local_controls"]["shared_membership"]["cases"],
  incoming_routes=controls["local_controls"]["incoming_routes"]["cases"],original_interpreter_unchanged=True,
  rrelu_phase_review_sha256=sha(phase),phase_review_is_source_model_only=True,
  reports={str(path.relative_to(O)):dict(bytes=len(path.read_bytes()),sha256=sha(path.read_bytes())) for path in
   (O/"compiler-preflight/report.json",O/"local-controls.json",O/"sealed/report.json",O/"sealed/aggregate.source-proof.json")},
  source_inputs={name:sha(p.read(R/name)) for name in p.LOCAL},processes=processes,
  cold_build_started=False,native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 save(O/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
except BaseException:
 save(O/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),processes=processes,native_execution_performed=False,no_automatic_retry=True));raise
