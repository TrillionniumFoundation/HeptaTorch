#!/usr/bin/env python3
"""Create Saved noise before its RReLU consumer, preserving all audit checks."""
import hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;RUNTIME=HERE.parent;ROOT=RUNTIME.parents[1]
PARENT_DIRECTORY="integrated_activation1177_view_saved"
PARENT="9e65a4c25fd460a340ff76867eb41c07ae8d00bc1a04f8c4c5bd77ad73d6fe36"
PARENT_PROJECT="fa3cc56c3e8ca9e1feba882d4cdede3d91a377299bbaedaa4c455f81e50716a6"
PARENT_CONTRACT="f37219bd7cb657f474692f99ba3ef1c103ceca7314653877a7fd2bcfc88668fc"
SOURCE="8f45be4f6194ed03ea720bd9555b0b9481eb7a0b846816a829fd27a18984d166";FUNCTIONS=1177
ORIGINAL_BODY="654e3537876d81ed5a816fff080a3b0b97d30472f2053d20d6822e163ac13a94";CURRENT_BODY="44b8796fd2adff88d29baa1daa90d307cb53c2d45d7d4393dee0a865e574411c"
CHANGED={"native_f32_rrelu"};ADDED=set()
LOCAL=("project.py","original-native_f32_rrelu.hepta","native_f32_rrelu.hepta","changes.json","model.py","model-origin.json","fixture-inputs.json","source_controls.py","preflight.py","README.md")
_BASE=None
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError("RReLU Saved order: "+message)
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical single-link input")
 raw=path.read_bytes();b=path.lstat();key=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(key(a)==key(b) and len(raw)==a.st_size and (pin is None or sha(raw)==pin),"stable complete input "+str(path));return raw
def base():
 global _BASE
 path=RUNTIME/PARENT_DIRECTORY;read(path/"source-contract.json",PARENT_CONTRACT);raw=read(path/"project.py",PARENT_PROJECT)
 if _BASE is None:
  spec=importlib.util.spec_from_file_location("rrelu_order_frozen_view_saved1177",path/"project.py");m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m
  exec(compile(raw,str(path/"project.py"),"exec",dont_inherit=True,optimize=0),m.__dict__);_BASE=m
 return _BASE
def parent_module():return base()
def component(kind):return base().component(kind)
def prelu_component():return base().prelu_component()
def nan_component():return base().nan_component()
def mish_component():return base().mish_component()
def builder():return base().builder()
def alpha():return base().alpha()
def signatures(rows,watched=None):return base().signatures(rows,watched)
def bodies(raw,aggregate=True):return base().bodies(raw,aggregate)
def functions(raw):return bodies(raw)
def function_count():return FUNCTIONS
def patch():
 old=read(HERE/"original-native_f32_rrelu.hepta",ORIGINAL_BODY);new=read(HERE/"native_f32_rrelu.hepta",CURRENT_BODY)
 row=json.loads(read(HERE/"changes.json"));need(set(row)=={"schema","parent_source_sha256","source_sha256","functions","changed_functions","added_functions","before_body_sha256","after_body_sha256","replacement"},"exact source change fields")
 need(row["schema"]=="heptatorch.rrelu-saved-order1177.source-change.v1" and row["parent_source_sha256"]==PARENT and row["source_sha256"]==SOURCE and row["functions"]==FUNCTIONS and row["changed_functions"]==sorted(CHANGED) and row["added_functions"]==[] and row["before_body_sha256"]==ORIGINAL_BODY and row["after_body_sha256"]==CURRENT_BODY,"exact one-function change identity")
 c=row["replacement"];need(set(c)=={"function","before","after","before_sha256","after_sha256","whole_inverse"} and c["function"]=="native_f32_rrelu" and c["before_sha256"]==ORIGINAL_BODY and c["after_sha256"]==CURRENT_BODY and c["whole_inverse"] is True,"complete creation-order change")
 a=c["before"].encode();b=c["after"].encode();need(a!=b and old.count(a)==new.count(b)==1 and old.replace(a,b,1)==new and new.replace(b,a,1)==old,"entire body inverse")
 need(old.splitlines()[0]==new.splitlines()[0],"complete function ABI unchanged");return old,new
def construct(parent):
 need(sha(parent)==PARENT,"entire actual final1177 parent");old,new=patch();need(parent.count(old)==1,"one complete original body")
 candidate=parent.replace(old,new,1);a=bodies(parent);b=bodies(candidate)
 need(len(a)==len(b)==FUNCTIONS and list(a)==list(b) and {n for n in a if a[n]!=b[n]}==CHANGED,"all1176 other functions and complete order unchanged")
 need(candidate.replace(new,old,1)==parent and sha(candidate)==SOURCE,"entire source identity and inverse");return candidate
def recover_parent(candidate):
 need(sha(candidate)==SOURCE,"entire repaired candidate");old,new=patch();need(candidate.count(new)==1,"unique repaired body")
 parent=candidate.replace(new,old,1);need(sha(parent)==PARENT and construct(parent)==candidate,"entire parent inverse and reconstruction");return parent
def generic_parse(candidate):
 parsed=base().generic_parse(candidate);need(parsed["functions"]==FUNCTIONS and builder().LIMITS["parameters"]==16,"original parser and ABI limits");return parsed
def expected_contract():
 patch()
 return dict(schema="heptatorch.rrelu-saved-order1177.source-contract.v1",parent_directory=PARENT_DIRECTORY,parent_source_sha256=PARENT,parent_project_sha256=PARENT_PROJECT,parent_contract_sha256=PARENT_CONTRACT,
  source_sha256=SOURCE,candidate_source_sha256=SOURCE,functions=FUNCTIONS,candidate_functions=FUNCTIONS,changed_functions=sorted(CHANGED),added_functions=[],
  local_inputs={n:sha(read(HERE/n)) for n in LOCAL},unchanged_complete_functions=1176,all_saved_audit_and_generation_checks_unchanged=True,
  all_allocator_collector_reference_version_and_transaction_bodies_unchanged=True,numeric_loop_and_RNG_body_bytes_unchanged=True,
  noise_allocated_before_output=True,noise_requires_grad=False,output_inherits_input_requires_grad=True,
  source_model_executes_actual_HIA_allocator=True,source_model_OS_allocator_or_growth=False,source_model_original_native_frames=7,
  native_execution_performed=False,native_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def contract():
 need(sys.version_info[:2]==(3,12) and __debug__ and not sys.flags.optimize,"unoptimized CPython3.12")
 row=json.loads(read(HERE/"source-contract.json"));need(row==expected_contract(),"complete bound source contract");return row
def source_sha256():return contract()["source_sha256"]
def verify_inputs(repository=ROOT):
 need(repository==ROOT,"one source repository");watched=dict(base().verify_inputs())
 for n,pin in (("project.py",PARENT_PROJECT),("source-contract.json",PARENT_CONTRACT)):
  path=RUNTIME/PARENT_DIRECTORY/n;watched[path]=read(path,pin)
 for n,pin in contract()["local_inputs"].items():watched[HERE/n]=read(HERE/n,pin)
 fixture=json.loads(watched[HERE/"fixture-inputs.json"]);need(set(fixture)=={"schema","inputs"} and fixture["schema"]=="heptatorch.rrelu-order.complete-original-fixtures.v1","fixture declaration")
 for path,row in fixture["inputs"].items():
  actual=Path(path);raw=read(actual,row["sha256"]);need(len(raw)==row["bytes"],"whole physical fixture")
  need(actual not in watched or watched[actual]==raw,"same complete shared input");watched[actual]=raw
 origin=json.loads(watched[HERE/"model-origin.json"]);path=Path(origin["original_path"]);raw=read(path,origin["sha256"])
 need(raw==watched[HERE/"model.py"],"unchanged complete previously checked real-entry model");watched[path]=raw
 watched[HERE/"source-contract.json"]=read(HERE/"source-contract.json");return watched
def apply_extension(parent):
 candidate=construct(parent);need(sha(candidate)==source_sha256(),"bound candidate");return candidate
def verify_parent(parent,candidate):
 need(construct(parent)==candidate and recover_parent(candidate)==parent and sha(candidate)==source_sha256(),"both whole source directions")
 parsed=generic_parse(candidate)
 return dict(status="PASS_SOURCE_ONLY",source_sha256=SOURCE,parent_source_sha256=PARENT,functions=FUNCTIONS,blocks=parsed["blocks"],changed_functions=sorted(CHANGED),added_functions=[],original_functions_unchanged=1176,complete_parent_byte_inverse=True,all_original_audit_generation_and_saved_lifetime_predicates_unchanged=True,native_execution_performed=False)
def project(fixed858):return apply_extension(base().project(fixed858))
def verify_complete(fixed858,candidate):
 parent=recover_parent(candidate);inherited=base().verify_complete(fixed858,parent)
 need(inherited["complete_source_inverse_chain_verified"] and inherited["source_sha256"]==PARENT,"whole parent ancestry")
 proof=verify_parent(parent,candidate);proof.update(parent_source_proof=inherited,complete_source_inverse_chain_verified=True);return proof
def verify_source(candidate,bind):
 watched=verify_inputs()
 for path,raw in watched.items():need(bind(path,sha(raw))==raw,"complete physical input binding")
 parent=recover_parent(candidate);original,inherited=base().verify_source(parent,bind)
 need(inherited["whole_actual_to_original800_source_chain_verified"] and inherited["source_sha256"]==PARENT,"complete original800 inverse")
 for path,raw in watched.items():need(read(path)==bind(path,sha(raw))==raw,"all complete inputs unchanged")
 proof=verify_parent(parent,candidate);proof.update(parent_source_proof=inherited,whole_actual_to_original800_source_chain_verified=True,canonical800_source_sha256=sha(original));return original,proof
