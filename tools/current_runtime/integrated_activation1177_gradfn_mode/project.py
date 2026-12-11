#!/usr/bin/env python3
"""Explicit grad_fn getter mode; metadata remains read-only; owned1177 inverse."""
import hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
PARENT_DIRECTORY="integrated_activation1177_owned_view"
PARENT="3d93d169de26d3727d8b6477ecb98c516437d0df5d2c59fa26d7f4f24f244861"
PARENT_PROJECT="6c7bd9641810c2bc647323897928267073343c654f2fedc1b553297160d3022b"
PARENT_CONTRACT="5608f4b4a4d3aab5bea28203759783910a09ea68abccc91128281c5a7753fd4a"
SOURCE="bebd8739a83bedb538d27ced1a47e2afedfe647c70d6aa38bbcdfc63aa1dacfa"
FUNCTIONS=1177
CHANGED={"inspect_command"}
ADDED=set()
ORIGINAL_BODY="843b79f07dfa24020a616f7c0670db7410879007691393091b599fc7adb35c88"
CURRENT_BODY="dca08ad4b285edf407b6da7d1dd55523044654a7669b1ddaacf040f313595b59"
INTERPRETER="6c586a52a5897962bcdc1b8107e04bba3d2977cb4c62f58eb8044b337663a6b9"
LOCAL=("project.py","original-inspect_command.hepta","inspect_command.hepta","changes.json",
 "phase_model.py","history_model.py","case804_model.py","source_controls.py","preflight.py",
 "diagnosis.json","case804-inputs.json","observer_adapter.py","observer-inputs.json","mode-census.json","README.md")
_BASE=None
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError("View-history getter: "+message)
def read(path,pin=None):
 path=Path(path);a=path.lstat()
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"complete canonical single-link input")
 raw=path.read_bytes();b=path.lstat()
 key=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(key(a)==key(b) and (pin is None or sha(raw)==pin),"whole stable input "+str(path));return raw
def base():
 global _BASE
 path=RUNTIME/PARENT_DIRECTORY;read(path/"source-contract.json",PARENT_CONTRACT)
 raw=read(path/"project.py",PARENT_PROJECT)
 if _BASE is None:
  spec=importlib.util.spec_from_file_location("view_getter_frozen_owned1177",path/"project.py")
  _BASE=importlib.util.module_from_spec(spec);sys.modules[spec.name]=_BASE
  exec(compile(raw,str(path/"project.py"),"exec",dont_inherit=True,optimize=0),_BASE.__dict__)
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
 old=read(HERE/"original-inspect_command.hepta",ORIGINAL_BODY);new=read(HERE/"inspect_command.hepta",CURRENT_BODY)
 need(old.splitlines()[0]==new.splitlines()[0],"complete unchanged public function ABI")
 expected=dict(schema="heptatorch.gradfn-mode1177.source-change.v1",parent_source_sha256=PARENT,
  source_sha256=SOURCE,functions=FUNCTIONS,changed_functions=["inspect_command"],added_functions=[],
  before_body_sha256=ORIGINAL_BODY,after_body_sha256=CURRENT_BODY,
  opcode=13,mode_word_index=2,metadata_mode=0,grad_fn_mode=1,invalid_mode_status=4,
  error_priority=["existing_error","public_handle_validation","mode_validation","real_history_refresh","original_encoder"])
 need(json.loads(read(HERE/"changes.json"))==expected,"whole exact transformation declaration");return old,new
def construct(parent):
 need(sha(parent)==PARENT,"entire sealed parent")
 old,new=patch();need(parent.count(old)==1,"unique original getter")
 out=parent.replace(old,new,1);a=bodies(parent);b=bodies(out)
 need(len(a)==len(b)==FUNCTIONS and list(a)==list(b) and {n for n in a if a[n]!=b[n]}==CHANGED,"1176 whole unchanged bodies and original order")
 need(sha(out)==SOURCE,"entire candidate");return out
def recover_parent(candidate):
 need(sha(candidate)==SOURCE,"whole candidate before inverse")
 old,new=patch();need(candidate.count(new)==1,"one complete getter")
 parent=candidate.replace(new,old,1)
 need(sha(parent)==PARENT and construct(parent)==candidate,"full parent inverse and reconstruction");return parent
def generic_parse(candidate):
 parsed=base().generic_parse(candidate);sigs=signatures(parsed["definitions"],{})
 need(parsed["functions"]==FUNCTIONS and builder().LIMITS["parameters"]==16,"unchanged original parser limits")
 need(sigs["public_node"]==sigs["to_view_public"],"identical complete argument/return ABI");return parsed
def expected_contract():
 patch()
 return dict(schema="heptatorch.gradfn-mode1177.source-contract.v1",parent_directory=PARENT_DIRECTORY,
  parent_source_sha256=PARENT,parent_project_sha256=PARENT_PROJECT,parent_contract_sha256=PARENT_CONTRACT,
  source_sha256=SOURCE,candidate_source_sha256=SOURCE,functions=FUNCTIONS,candidate_functions=FUNCTIONS,
  changed_functions=["inspect_command"],added_functions=[],local_inputs={n:sha(read(HERE/n)) for n in LOCAL},
  original_parameter_limit=16,interpreter_sha256=INTERPRETER,real_getter_calls_original_refresh=True,metadata_mode_preserves_complete_Owner=True,
  opcode=13,mode_word_index=2,metadata_mode=0,grad_fn_mode=1,invalid_mode_status=4,
  all_version_numerical_Saved_capture_and_release_bodies_unchanged=True,
  native_executed=False,compiler_executed=False,native_qualification_transferred=False,
  original76_requires_fresh_execution=True,full_pytorch_rewrite_complete=False)
def contract():
 need(sys.version_info[:2]==(3,12) and __debug__ and not sys.flags.optimize,"unoptimized CPython3.12")
 value=json.loads(read(HERE/"source-contract.json"));need(value==expected_contract(),"entire exact source contract");return value
def source_sha256():return contract()["source_sha256"]
def verify_inputs(repository=ROOT):
 need(repository==ROOT,"one actual repository");watched=dict(base().verify_inputs())
 for n,pin in (("project.py",PARENT_PROJECT),("source-contract.json",PARENT_CONTRACT)):
  path=RUNTIME/PARENT_DIRECTORY/n;watched[path]=read(path,pin)
 for n,pin in contract()["local_inputs"].items():
  path=HERE/n;watched[path]=read(path,pin)
 need(sha(watched[HERE/"phase_model.py"])==INTERPRETER,"whole frozen interpreter")
 for name in ("diagnosis.json","case804-inputs.json","observer-inputs.json"):
  for path,row in json.loads(watched[HERE/name])["fixture_inputs"].items():
   actual=Path(path);raw=read(actual,row["sha256"]);need(len(raw)==row["bytes"],"complete physical fixture bytes")
   watched[actual]=raw
 watched[HERE/"source-contract.json"]=read(HERE/"source-contract.json");return watched
def apply_extension(parent):
 raw=construct(parent);need(sha(raw)==source_sha256(),"sealed actual source");return raw
def verify_parent(parent,candidate):
 need(construct(parent)==candidate and recover_parent(candidate)==parent,"both complete source directions")
 parsed=generic_parse(candidate)
 return dict(status="PASS_SOURCE_ONLY",source_sha256=sha(candidate),functions=FUNCTIONS,blocks=parsed["blocks"],
  parent_source_sha256=PARENT,complete_parent_byte_inverse=True,original_functions_unchanged=1176,
  changed_functions=["inspect_command"],added_functions=[],same_argument_and_return_ABI=True,
  all_other_numerical_Version_Saved_history_and_release_bodies_unchanged=True,
  native_executed=False,compiler_executed=False,numerical_qualification_transferred=False)
def project(fixed858):return apply_extension(base().project(fixed858))
def verify_complete(fixed858,candidate):
 parent=recover_parent(candidate);old=base().verify_complete(fixed858,parent)
 need(old["complete_source_inverse_chain_verified"] and old["source_sha256"]==PARENT,"whole parent ancestry")
 proof=verify_parent(parent,candidate);proof.update(parent_source_proof=old,complete_source_inverse_chain_verified=True);return proof
def verify_source(candidate,bind):
 watched=verify_inputs()
 for path,raw in watched.items():need(bind(path,sha(raw))==raw,"complete physical source binding")
 parent=recover_parent(candidate);original,old=base().verify_source(parent,bind)
 need(old["whole_actual_to_original800_source_chain_verified"] and old["source_sha256"]==PARENT,"whole owned1177 to original800 inverse")
 for path,raw in watched.items():need(read(path)==bind(path,sha(raw))==raw,"all complete inputs unchanged")
 proof=verify_parent(parent,candidate);proof.update(parent_source_proof=old,
  whole_actual_to_original800_source_chain_verified=True,canonical800_source_sha256=sha(original))
 return original,proof
