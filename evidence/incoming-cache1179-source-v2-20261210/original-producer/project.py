#!/usr/bin/env python3
"""Replace only an occupied incoming preserve cache, retaining the complete final1177 ancestry."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
PARENT_DIRECTORY="integrated_activation1177_view_saved"
PARENT="9e65a4c25fd460a340ff76867eb41c07ae8d00bc1a04f8c4c5bd77ad73d6fe36"
PARENT_PROJECT="fa3cc56c3e8ca9e1feba882d4cdede3d91a377299bbaedaa4c455f81e50716a6"
PARENT_CONTRACT="f37219bd7cb657f474692f99ba3ef1c103ceca7314653877a7fd2bcfc88668fc"
SOURCE="2f97263d65a3766dbcd6a5035d0fe6074e31287b7105ba1839999720b119a4bc"
FUNCTIONS=1179
PARENT_FUNCTIONS=1177
FIXED858="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
COMPILER="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
BUILDER="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
PARTITION="72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4"
CHANGED={"incoming_construct"}
ADDED={"native_incoming_preserve_prepare","native_incoming_preserve_replace"}
ORDER=("native_incoming_preserve_prepare","native_incoming_preserve_replace")
ORIGINAL={"incoming_construct":"d146f7ed934c8ba40e7c3b5c392e9522a10fc885b83eb23a4a20f85f2836e77a"}
REPAIRED={"incoming_construct":"19b55e38af135935913fc7dbfa19207832c8b277bd0e3a2bede878a304031392"}
ADDITION_PINS={
 "native_incoming_preserve_prepare":"709f4e753edc5feb23c1b888c236a62817d27412104b5126584e6b36ad879007",
 "native_incoming_preserve_replace":"41596c11a82c1db713737c687331b908a7ef8a6b71de906795e66cc92d55c963"}
UNCHANGED={
 "dview_trim_preserve":"6e29eddb18e7bf965118415176c0ba5252a80fd395805beef62ba1dcce9a4573",
 "incoming_bind":"e550bfc75f8d8b8d9b84dcb903b93630fb3f8a44406a572ffe0594f9947ba3c0",
 "incoming_drop_value":"010d2a829265be5f33876c53d24ac02edc2cadacdd8cfe150a3272e0fb171446",
 "incoming_drop_cache":"166f2578ea3e7453eaa4c692dbca0da37e54fe7cee790878babde4301d23e9d4",
 "alloc":"5faf663af54408412185027cb6ef47814a0fdd526acb28cedc52e72afdf21621",
 "storage_capacity":"78cc8cc6b058ab735e518883dfdd51638966c849e9cb5fa4b171567bac494ac9",
 "hold_release":"8ae4ae84a2c3fa360cc680a90ff028564c2ddb104f834baef7c961ee54a9816f",
 "so_version_release":"a30683203146f14de2127897f27adbcea0cda69d60a541af655a0530d7ce7ac3"}
LOCAL=("project.py","incoming_construct.hepta","original-incoming_construct.hepta",
 "native_incoming_preserve_prepare.hepta","native_incoming_preserve_replace.hepta",
 "changes.json","source_controls.py","generic_preflight.py","preflight.py","seal.py",
 "framework-derivation.json","README.md")
ENVELOPE=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
_MODULES={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(v,msg):
 if not v:raise ValueError("Incoming-cache1179 source: "+msg)
def read(path,pin=None):
 path=Path(path);a=path.lstat()
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical complete single-link input")
 raw=path.read_bytes();b=path.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(b) and (pin is None or sha(raw)==pin),"whole stable physical input: "+str(path));return raw
def module(path,pin,name):
 raw=read(path,pin);key=(str(path),pin,name)
 if key not in _MODULES:
  spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
  exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);_MODULES[key]=m
 return _MODULES[key]
def base():
 path=RUNTIME/PARENT_DIRECTORY;read(path/"source-contract.json",PARENT_CONTRACT)
 return module(path/"project.py",PARENT_PROJECT,"incoming_cache1179_frozen_final1177")
def parent_module():return base()
def builder():return base().builder()
def alpha():return base().alpha()
def signatures(rows,watched=None):return base().signatures(rows,watched)
def bodies(raw,aggregate=True):return base().bodies(raw,aggregate)
def functions(raw):return bodies(raw)
def function_count():return FUNCTIONS
def calls(raw):return set(x.decode() for x in re.findall(rb'"function":"([^"]+)"',raw))
def once(raw,before,after):
 need(before and before!=after and raw.count(before)==1,"one exact whole source splice")
 return raw.replace(before,after,1)
def patches():
 expected=dict(schema="heptatorch.incoming-cache1179.complete-source-changes.v1",
  parent_source_sha256=PARENT,candidate_source_sha256=SOURCE,parent_functions=PARENT_FUNCTIONS,
  candidate_functions=FUNCTIONS,changed_functions=sorted(CHANGED),added_functions=list(ORDER),
  original_function_sha256=ORIGINAL,changed_function_sha256=REPAIRED,added_function_sha256=ADDITION_PINS,
  unchanged_lifetime_function_sha256=UNCHANGED,
  only_call_replacement=dict(function="incoming_construct",before="dview_trim_preserve",after="native_incoming_preserve_prepare"))
 need(json.loads(read(HERE/"changes.json"))==expected,"all complete declared source edits")
 old=read(HERE/"original-incoming_construct.hepta",ORIGINAL["incoming_construct"])
 new=read(HERE/"incoming_construct.hepta",REPAIRED["incoming_construct"])
 before=b'{"function":"dview_trim_preserve"}';after=b'{"function":"native_incoming_preserve_prepare"}'
 need(old.count(before)==1 and old.replace(before,after)==new,"only one original preserve-construction call changed")
 for n in ORDER:
  body=read(HERE/(n+".hepta"),ADDITION_PINS[n])
  need(list(bodies(ENVELOPE+body))==[n],"one complete declared helper")
 return expected
def construct(parent):
 need(sha(parent)==PARENT,"entire frozen final1177 source")
 old=bodies(parent);need(len(old)==PARENT_FUNCTIONS and ENVELOPE+b"".join(old.values())==parent,"all original ordered source bytes")
 patches();before=read(HERE/"original-incoming_construct.hepta");after=read(HERE/"incoming_construct.hepta")
 need(old["incoming_construct"]==before,"entire old incoming constructor")
 candidate=once(parent,before,after)+b"".join(read(HERE/(n+".hepta")) for n in ORDER)
 actual=bodies(candidate)
 need(len(actual)==FUNCTIONS and list(actual)==list(old)+list(ORDER),"exact two added functions and complete original order")
 need({n for n in old if actual[n]!=old[n]}==CHANGED,"only declared original constructor changed")
 need(calls(candidate)-actual.keys()==calls(parent)-old.keys(),"unchanged complete external ABI")
 for n,pin in UNCHANGED.items():need(sha(actual[n])==sha(old[n])==pin,"original complete lifetime, allocator and trim function unchanged")
 need(sha(candidate)==SOURCE,"whole declared candidate source");return candidate
def recover_parent(candidate):
 need(sha(candidate)==SOURCE,"whole candidate before inverse")
 patches();tail=b"".join(read(HERE/(n+".hepta")) for n in ORDER)
 need(candidate.endswith(tail),"exact helper suffix without inserted separators")
 parent=once(candidate[:-len(tail)],read(HERE/"incoming_construct.hepta"),read(HERE/"original-incoming_construct.hepta"))
 need(sha(parent)==PARENT and construct(parent)==candidate,"entire final1177 inverse and reconstruction");return parent
def generic_parse(candidate):
 parsed=builder().parse_source(candidate)
 need(parsed["functions"]==FUNCTIONS and builder().LIMITS["parameters"]==16,"all functions obey frozen parser and block bounds")
 sigs=signatures(parsed["definitions"],{})
 for body in parsed["definitions"].values():alpha().audit(body,sigs,True)
 need(sigs["dview_trim_preserve"]==sigs["native_incoming_preserve_prepare"],"unchanged constructor call ABI")
 return parsed
def verify_framework(watched):
 record=json.loads(read(HERE/"framework-derivation.json"))
 need(set(record)=={"schema","files"} and record["schema"]=="heptatorch.incoming-cache1179.complete-framework-inverse.v1","whole framework inverse schema")
 need(set(record["files"])=={"generic_preflight.py","preflight.py","seal.py"},"all three original physical source gates")
 for name,row in record["files"].items():
  need(set(row)=={"origin","original_sha256","derived_sha256","edits"},"complete original framework identity")
  path=RUNTIME/row["origin"];before=read(path,row["original_sha256"]);after=read(HERE/name,row["derived_sha256"]);value=before
  for edit in row["edits"]:
   need(set(edit)=={"before","after","count"} and edit["count"]>0,"exact framework seam")
   a,b=edit["before"].encode(),edit["after"].encode()
   need(value.count(a)==edit["count"],"all declared original framework sites");value=value.replace(a,b)
  need(value==after,"complete original gate plus declared identity changes")
  value=after
  for edit in reversed(row["edits"]):
   a,b=edit["before"].encode(),edit["after"].encode();need(value.count(b)==edit["count"],"all inverse sites");value=value.replace(b,a)
  need(value==before,"entire original framework inverse")
  watched[path]=before;watched[HERE/name]=after
 return record
def expected_contract():
 patches()
 return dict(schema="heptatorch.incoming-cache1179.source-contract.v1",
  parent_directory=PARENT_DIRECTORY,parent_source_sha256=PARENT,parent_project_sha256=PARENT_PROJECT,
  parent_contract_sha256=PARENT_CONTRACT,parent_functions=PARENT_FUNCTIONS,
  source_sha256=SOURCE,candidate_source_sha256=SOURCE,functions=FUNCTIONS,candidate_functions=FUNCTIONS,
  changed_functions=sorted(CHANGED),added_functions=list(ORDER),
  local_inputs={n:sha(read(HERE/n)) for n in LOCAL},source_changes=patches(),
  original_lifetime_and_allocation_function_sha256=UNCHANGED,
  occupied_cache_requires_same_live_incoming_storage_and_version=True,
  allocate_complete_replacement_before_publishing=True,
  allocator_failure_preserves_all_old_incoming_cache_and_data=True,
  release_old_cache_hold_then_version_after_new_pair_is_ready=True,
  original_incoming_bind_and_drop_paths_release_old_value=True,
  original_version_counters_not_rewritten=True,
  original_builder_sha256=BUILDER,original_compiler_sha256=COMPILER,original_parameter_limit=16,
  complete_actual_to_original800_source_inverse_required=True,
  source_model_OS_allocation_or_growth_executed=False,native_execution_performed=False,
  numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def contract():
 need(__debug__ and not sys.flags.optimize and sys.version_info[:2]==(3,12),"fixed unoptimized CPython3.12")
 raw=read(HERE/"source-contract.json");value=json.loads(raw);expected=expected_contract()
 need(value==expected and raw==(json.dumps(expected,sort_keys=True,indent=2,allow_nan=False)+"\n").encode(),"exact canonical complete source contract");return value
def source_sha256():return contract()["source_sha256"]
def verify_inputs(repository=ROOT):
 need(repository==ROOT,"one complete source repository")
 watched=dict(base().verify_inputs())
 for name,pin in (("project.py",PARENT_PROJECT),("source-contract.json",PARENT_CONTRACT)):
  path=RUNTIME/PARENT_DIRECTORY/name;raw=read(path,pin);need(path not in watched or watched[path]==raw,"one parent input identity");watched[path]=raw
 for name,pin in contract()["local_inputs"].items():
  path=HERE/name;watched[path]=read(path,pin)
 watched[HERE/"source-contract.json"]=read(HERE/"source-contract.json")
 verify_framework(watched);return watched
def verify_parent(parent,candidate):
 need(construct(parent)==candidate and recover_parent(candidate)==parent,"both complete source directions")
 need(sha(candidate)==source_sha256(),"whole candidate identity");parsed=generic_parse(candidate)
 return dict(schema="heptatorch.incoming-cache1179.complete-source-proof.v1",status="PASS_SOURCE_ONLY",
  source_sha256=SOURCE,functions=FUNCTIONS,blocks=parsed["blocks"],parent_source_sha256=PARENT,
  parent_functions=PARENT_FUNCTIONS,original_functions_unchanged=1176,changed_functions=sorted(CHANGED),
  added_functions=list(ORDER),complete_parent_byte_inverse=True,all_original_order_preserved=True,
  original_trim_and_reference_version_assertions_unchanged=True,
  original_allocator_and_release_and_bind_bodies_unchanged=True,
  all_original_numerical_kernel_and_reduction_bodies_unchanged=True,
  all_function_SSA_and_complete_original_support_ABI_verified=True,
  native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def apply_extension(parent):return construct(parent)
def project(fixed858):
 need(sha(fixed858)==FIXED858,"whole fixed858 source")
 return construct(base().project(fixed858))
def verify_complete(fixed858,candidate):
 parent=recover_parent(candidate);old=base().verify_complete(fixed858,parent)
 need(old["complete_source_inverse_chain_verified"] and old["source_sha256"]==PARENT,"whole final1177 source ancestry")
 proof=verify_parent(parent,candidate);proof.update(parent_source_proof=old,complete_source_inverse_chain_verified=True);return proof
def verify_source(candidate,bind):
 parent=recover_parent(candidate);watched=verify_inputs()
 for path,raw in watched.items():need(bind(path,sha(raw))==raw,"all complete physical source inputs")
 original,old=base().verify_source(parent,bind)
 need(old["whole_actual_to_original800_source_chain_verified"] and old["source_sha256"]==PARENT,"complete final1177 to original800 inverse")
 proof=verify_parent(parent,candidate)
 for path,raw in watched.items():need(read(path)==bind(path,sha(raw))==raw,"every complete physical input unchanged")
 proof.update(parent_source_proof=old,whole_actual_to_original800_source_chain_verified=True,canonical800_source_sha256=sha(original))
 return original,proof
