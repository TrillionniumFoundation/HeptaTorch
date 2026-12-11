#!/usr/bin/env python3
"""Restore sealed1177 after explicit owned-view incoming provenance."""
import argparse,hashlib,importlib.util,json,re,stat,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
PARENT_DIRECTORY="integrated_activation1173_prelu_layout"
PARENT="52bfc273abc353858d3296c434ce4add065803f777e01c656e65b14ca654c1a5"
PARENT_PROJECT="a784bae80713c73a948ee0f2f4ce2c66dc340a16f0a7c36735c72ec2e88ead86"
PARENT_CONTRACT="a254b819fff9744a85b4be807c0c90f6210672104221747326cf70ebcf3f8c15"
SOURCE="3d93d169de26d3727d8b6477ecb98c516437d0df5d2c59fa26d7f4f24f244861"
FUNCTIONS=1177
FIXED858="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
BUILDER="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
PARTITION="72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4"
COMPILER="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
CHANGED={"dview_construct_incoming","incoming_bind","incoming_describe_alias","gradient_accumulate","history_accumulate_source"}
ADDED=set()
ORIGINAL={
 "dview_construct_incoming":"169412081972fc1be7d52de631edc4224138c137fa8fc1223dc09346a2a2785a",
 "incoming_bind":"9f307befc462c3ff1c7ea0ef8cacaf7e8f480a98e7ab95d8f4172ccf300d3eb9",
 "incoming_describe_alias":"8b9a2a702f911a912ac6386166884aaac3554afa7bcf59455f1807517eb2298d",
 "gradient_accumulate":"973c9f447f466967366995fcd924acd04eba3300a98c3499f946b0c857395f69",
 "history_accumulate_source":"3d9b1e5db28b88a85150bcb4195d1e1f99232afba5332ce030f73cead6c640bb"}
UNCHANGED={
 "incoming_can_accumulate":"5fe77938dc646585556c5b639de10e04ce79548f7d6691fc930a29158348f06f",
 "incoming_drop_value":"010d2a829265be5f33876c53d24ac02edc2cadacdd8cfe150a3272e0fb171446"}
LOCAL=("project.py",*(n+".hepta" for n in sorted(CHANGED)),*("original-"+n+".hepta" for n in sorted(CHANGED)),
 "changes.json","source_controls.py","ownership_model.py","phase_model.py","generic_preflight.py","preflight.py",
 "seal.py","build_pair.py","framework-derivation.json","model-derivation.json","fixed-reference-probe-report.json")
ENVELOPE=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
MODEL="a1aef532945aef9f43ae09e8099fd6d1c005a2dafe1c6fc8c5545699e499a374"
INTERPRETER="6c586a52a5897962bcdc1b8107e04bba3d2977cb4c62f58eb8044b337663a6b9"
REFERENCE_REPORT="4e6b4bdf373b8276d1ccbcf8d81facab825d3f8cf37479984cd5ee4b0f613fc9"
_MODULES={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
 if not value:raise ValueError("Owned-view incoming source: "+message)
def read(path,expected=None):
 path=Path(path);a=path.lstat()
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical complete single-link input")
 raw=path.read_bytes();b=path.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(b) and (expected is None or sha(raw)==expected),"stable entire input identity: "+str(path))
 return raw
def module(path,pin,name):
 raw=read(path,pin);key=(str(path),pin,name)
 if key not in _MODULES:
  spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
  sys.modules[name]=m;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);_MODULES[key]=m
 return _MODULES[key]
def base():
 path=RUNTIME/PARENT_DIRECTORY;read(path/"source-contract.json",PARENT_CONTRACT)
 return module(path/"project.py",PARENT_PROJECT,"owned_view1177_frozen_complete_layout1177")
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
def calls(raw):return set(x.decode() for x in re.findall(rb'"function":"([^"]+)"',raw))
def once(raw,before,after):
 need(before and before!=after and raw.count(before)==1,"one explicit complete source splice")
 return raw.replace(before,after,1)
def patches():
 record=json.loads(read(HERE/"changes.json"))
 need(set(record)=={"schema","parent_source_sha256","candidate_source_sha256","parent_functions","candidate_functions",
  "changed_functions","added_functions","replacements"},"all complete source change fields")
 need(record["schema"]=="heptatorch.owned-view1177.complete-source-changes.v1"
  and record["parent_source_sha256"]==PARENT and record["candidate_source_sha256"]==SOURCE
  and record["parent_functions"]==FUNCTIONS and record["candidate_functions"]==FUNCTIONS
  and record["changed_functions"]==sorted(CHANGED) and record["added_functions"]==[],
  "five changed whole functions without additions")
 need(isinstance(record["replacements"],list) and len(record["replacements"])==len(CHANGED)
  and [r["function"] for r in record["replacements"]]==sorted(CHANGED),"exact sorted five replacements")
 for row in record["replacements"]:
  need(set(row)=={"function","before_sha256","after_sha256","before_bytes","after_bytes","edits"},"complete function derivation")
  name=row["function"];before=read(HERE/("original-"+name+".hepta"),ORIGINAL[name]);after=read(HERE/(name+".hepta"))
  need(row["before_sha256"]==sha(before) and row["after_sha256"]==sha(after)
   and row["before_bytes"]==len(before) and row["after_bytes"]==len(after),"entire changed body identities")
  need(list(bodies(ENVELOPE+before))==list(bodies(ENVELOPE+after))==[name],"exact complete one-function envelope")
  value=before
  for edit in row["edits"]:
   need(set(edit)=={"before","after","count","label"} and edit["count"]==1
    and isinstance(edit["label"],str),"explicit one-site source transformation")
   value=once(value,edit["before"].encode(),edit["after"].encode())
  need(value==after,"whole original body plus exact declared ownership changes")
  value=after
  for edit in reversed(row["edits"]):value=once(value,edit["after"].encode(),edit["before"].encode())
  need(value==before,"complete changed-body inverse")
 return record
def construct(parent):
 need(sha(parent)==PARENT,"complete sealed1177 parent source")
 old=bodies(parent);need(len(old)==FUNCTIONS and ENVELOPE+b"".join(old.values())==parent,"all original ordered functions")
 record=patches();candidate=parent
 for row in record["replacements"]:
  name=row["function"];before=read(HERE/("original-"+name+".hepta"));after=read(HERE/(name+".hepta"))
  need(old[name]==before,"actual original whole function")
  candidate=once(candidate,before,after)
 actual=bodies(candidate)
 need(len(actual)==FUNCTIONS and list(actual)==list(old)
  and {n for n in old if old[n]!=actual[n]}==CHANGED,"1172 complete predecessor bodies and all function order unchanged")
 need(calls(candidate)-actual.keys()==calls(parent)-old.keys(),"unchanged external ABI domain")
 for name,pin in UNCHANGED.items():need(sha(actual[name])==sha(old[name])==pin,"original complete reuse/release function retained")
 need(sha(candidate)==SOURCE,"entire declared candidate source")
 return candidate
def recover_parent(candidate):
 need(sha(candidate)==SOURCE,"entire candidate SHA before inverse")
 parent=candidate
 for row in reversed(patches()["replacements"]):
  name=row["function"];parent=once(parent,read(HERE/(name+".hepta")),read(HERE/("original-"+name+".hepta")))
 need(sha(parent)==PARENT and construct(parent)==candidate,"entire sealed1177 recovered and rebuilt")
 return parent
def generic_parse(candidate):
 parsed=builder().parse_source(candidate)
 need(parsed["functions"]==FUNCTIONS and builder().LIMITS["parameters"]==16,"all1177 functions obey original frozen limits")
 sigs=signatures(parsed["definitions"],{})
 for body in parsed["definitions"].values():alpha().audit(body,sigs,True)
 return parsed

def expected_contract():
 record=patches()
 return dict(schema="heptatorch.integrated1177-owned-view.source-contract.v1",
  parent_directory=PARENT_DIRECTORY,parent_source_sha256=PARENT,parent_functions=FUNCTIONS,
  parent_project_sha256=PARENT_PROJECT,parent_contract_sha256=PARENT_CONTRACT,
  source_sha256=SOURCE,candidate_source_sha256=SOURCE,functions=FUNCTIONS,candidate_functions=FUNCTIONS,
  changed_functions=sorted(CHANGED),added_functions=[],incoming_kinds={"borrowed":1,"owned":2,"owned_view":3},
  original_builder_sha256=BUILDER,original_compiler_sha256=COMPILER,original_parameter_limit=16,
  local_inputs={n:sha(read(HERE/n)) for n in LOCAL},source_changes=record,
  original_reuse_and_release_functions=UNCHANGED,original_storage_version_operations_preserved=True,
  first_gradient_steal_preserved=True,temporary_owned_view_inplace_reuse_refused=True,
  fixed_reference_report_sha256=REFERENCE_REPORT,source_model_sha256=MODEL,
  source_model_uses_explicit_synthetic_primitive_boundaries=True,source_model_observes_no_instantaneous_native_state=True,
  all_original_numerical_kernel_bodies_unchanged=True,native_execution_performed=False,
  numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def contract():
 need(__debug__ and not sys.flags.optimize and sys.version_info[:2]==(3,12),"unoptimized fixed CPython3.12")
 value=json.loads(read(HERE/"source-contract.json"))
 need(value==expected_contract(),"exact whole production source contract, including all physical inputs")
 return value
def source_sha256():return contract()["source_sha256"]
def verify_framework(watched):
 record=json.loads(read(HERE/"framework-derivation.json"))
 need(set(record)=={"schema","files"} and record["schema"]=="heptatorch.owned-view1177.complete-framework-inverse.v1",
  "complete framework inverse schema")
 need(set(record["files"])=={"generic_preflight.py","preflight.py","seal.py","build_pair.py"},"all four original framework programs")
 for name,row in record["files"].items():
  need(set(row)=={"origin","original_sha256","derived_sha256","edits"},"all framework provenance fields")
  path=RUNTIME/row["origin"];before=read(path,row["original_sha256"]);after=read(HERE/name,row["derived_sha256"])
  expected=before
  for edit in row["edits"]:
   need(set(edit)=={"before","after","count"} and edit["count"]==1,"one framework identity-only substitution")
   expected=once(expected,edit["before"].encode(),edit["after"].encode())
  need(expected==after,"whole unchanged frozen framework and exact declared metadata")
  inverse=after
  for edit in reversed(row["edits"]):inverse=once(inverse,edit["after"].encode(),edit["before"].encode())
  need(inverse==before,"complete original framework inverse")
  watched[path]=before;watched[HERE/name]=after
 return record
def verify_inputs(repository=ROOT):
 need(repository==ROOT,"one exact source repository")
 watched=dict(base().verify_inputs())
 for n,pin in (("project.py",PARENT_PROJECT),("source-contract.json",PARENT_CONTRACT)):
  path=RUNTIME/PARENT_DIRECTORY/n;watched[path]=read(path,pin)
 for n,pin in contract()["local_inputs"].items():
  path=HERE/n;watched[path]=read(path,pin)
 need(sha(watched[HERE/"phase_model.py"])==INTERPRETER and sha(watched[HERE/"ownership_model.py"])==MODEL,
  "unchanged frozen integer interpreter and complete source decision model")
 need(sha(watched[HERE/"fixed-reference-probe-report.json"])==REFERENCE_REPORT,"whole actual fixed Torch reference observation report")
 derivation=json.loads(watched[HERE/"model-derivation.json"])
 need(derivation==dict(schema="heptatorch.owned-view1177.source-model-custody.v1",
  ownership_model_sha256=MODEL,phase_model_sha256=INTERPRETER,complete_original_files_unchanged=True,
  native_executed=False,Torch_executed=False,whole_Owner_allocator_executed=False,
  instantaneous_native_state_observed=False),"explicit whole unchanged model custody and limits")
 watched[HERE/"source-contract.json"]=read(HERE/"source-contract.json")
 verify_framework(watched)
 return watched
def apply_extension(parent):
 raw=construct(parent);need(sha(raw)==source_sha256(),"sealed complete repaired source");return raw
def verify_parent(parent,candidate):
 need(construct(parent)==candidate and recover_parent(candidate)==parent,"both complete actual source directions")
 need(sha(candidate)==source_sha256(),"entire bound candidate identity")
 parsed=generic_parse(candidate)
 return dict(schema="heptatorch.owned-view1177.complete-source-proof.v1",status="PASS_SOURCE_ONLY",
  source_sha256=sha(candidate),functions=FUNCTIONS,blocks=parsed["blocks"],parent_source_sha256=PARENT,
  parent_functions=FUNCTIONS,original_functions_unchanged=1172,changed_functions=sorted(CHANGED),
  added_functions=[],original_order_preserved=True,complete_parent_byte_inverse=True,
  owned_view_provenance_survives_alias_edges=True,original_TensorImpl_origin_preserved=True,
  first_gradient_steal_preserved=True,temporary_owned_view_merge_allocates_original_fresh_result=True,
  original_reuse_and_release_function_bytes_unchanged=True,all_existing_reference_and_Version_actions_preserved=True,
  all_original_numeric_and_reduction_body_bytes_unchanged=True,
  all_function_SSA_and_original_ABI_verified=True,native_execution_performed=False,
  numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def project(fixed858):
 need(sha(fixed858)==FIXED858,"complete fixed858 source");return apply_extension(base().project(fixed858))
def verify_complete(fixed858,candidate):
 parent=recover_parent(candidate);inherited=base().verify_complete(fixed858,parent)
 need(inherited["complete_source_inverse_chain_verified"] and inherited["source_sha256"]==PARENT,"complete fixed layout1177 source ancestry")
 proof=verify_parent(parent,candidate);proof.update(parent_source_proof=inherited,complete_source_inverse_chain_verified=True)
 return proof
def verify_source(candidate,bind):
 watched=verify_inputs()
 for path,raw in watched.items():need(bind(path,sha(raw))==raw,"complete physical source binding")
 parent=recover_parent(candidate);original,inherited=base().verify_source(parent,bind)
 need(inherited["whole_actual_to_original800_source_chain_verified"] and inherited["source_sha256"]==PARENT,"entire layout1177 to original800 inverse")
 for path,raw in watched.items():need(read(path)==bind(path,sha(raw))==raw,"all complete production inputs unchanged")
 proof=verify_parent(parent,candidate);proof.update(parent_source_proof=inherited,
  whole_actual_to_original800_source_chain_verified=True,canonical800_source_sha256=sha(original))
 return original,proof
def main():
 a=argparse.ArgumentParser(description=__doc__)
 for n in ("parent-source","fixed858-source","output"):a.add_argument("--"+n,type=Path,required=True)
 args=a.parse_args();watched=verify_inputs();parent=read(args.parent_source.resolve(strict=True),PARENT)
 candidate=apply_extension(parent);proof=verify_complete(read(args.fixed858_source.resolve(strict=True),FIXED858),candidate)
 args.output.mkdir(parents=True,exist_ok=False);(args.output/"aggregate.hepta").write_bytes(candidate)
 (args.output/"projection.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
 subprocess.run([sys.executable,"-I","-S","-B",str(RUNTIME/"partition.py"),"--runtime",str(args.output/"aggregate.hepta"),
  "--name","integrated-activation1177-owned-view","--prefix","activation1177ownedview","--output",str(args.output/"source")],check=True)
 need(all(read(path)==raw for path,raw in watched.items()),"every complete source input unchanged")
 print(json.dumps(dict(status=proof["status"],source_sha256=sha(candidate),functions=FUNCTIONS)),flush=True)
if __name__=="__main__":main()
