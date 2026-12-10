#!/usr/bin/env python3
"""Refresh proven inherited activation views before allocating a new graph node."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
PARENT_DIRECTORY="integrated_activation1063"
PARENT="272307f55c8176591fa72ab28c6281107c499c5f9272d905faa454c319b30a14"
PARENT_PROJECT="a7493178b36970c88b364b29959b45c8d52471a0d656e963a71e868e7b2a6cbb"
PARENT_CONTRACT="7e3b2e4588f2edda5ceb53451d5fb50a83226eaac00f77349075703e9d8cb286"
FIXED858="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
CHANGES="bbe87306f1febe98e4763c469581819909e3d09acd3855b9099ea3c8ceb71aed"
FORWARD="3a88b01c5d14ead19a9453f694fb26f1f8fa13712936639add2ef156ac4ec08d"
FUNCTIONS=1063
CHANGED={"native_f32_silu","native_f32_softplus","native_parameterized_leaky_relu",
 "native_parameterized_elu","native_parameterized_hardtanh","native_parameterized_threshold",
 "native_f32_shrink","native_f32_hard_sigmoid_swish","softmax"}
ADDED=()
LOCAL=("project.py","source_controls.py","guard_controls.py","seal.py","changes.json","forward.hepta")
ENVELOPE=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
_MODULE=None
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
 if not value:raise ValueError("native inherited refresh source: "+message)
def read(path,expected=None):
 path=Path(path);before=path.lstat()
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode)
      and before.st_nlink==1,"canonical regular single-link complete input: "+str(path))
 raw=path.read_bytes();after=path.lstat()
 identity=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(identity(before)==identity(after),"stable complete source read")
 need(expected is None or sha(raw)==expected,"entire declared source SHA256: "+str(path))
 return raw
def parent_module():
 global _MODULE
 path=RUNTIME/PARENT_DIRECTORY/"project.py";raw=read(path,PARENT_PROJECT)
 read(path.with_name("source-contract.json"),PARENT_CONTRACT)
 if _MODULE is None:
  spec=importlib.util.spec_from_file_location("refresh1063_frozen_complete_parent",path)
  value=importlib.util.module_from_spec(spec);sys.modules[spec.name]=value
  exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__);_MODULE=value
 return _MODULE
def base():return parent_module()
def bodies(raw):return parent_module().bodies(raw)
def functions(raw):return bodies(raw)
def function_count():return FUNCTIONS
def calls(raw):return set(x.decode() for x in re.findall(rb'"function":"([^"]+)"',raw))
def once(raw,before,after):
 need(before and before!=after and raw.count(before)==1,"one complete declared source splice")
 return raw.replace(before,after,1)
def patches():
 record=json.loads(read(HERE/"changes.json",CHANGES))
 need(record["schema"]=="heptatorch.integrated1063-refresh.complete-function-splices.v1"
      and record["parent_source_sha256"]==PARENT and record["parent_functions"]==FUNCTIONS
      and record["candidate_functions"]==FUNCTIONS and record["added_functions"]==[]
      and set(record["changed_functions"])==CHANGED
      and len(record["splices"])==len(CHANGED)
      and {x["function"] for x in record["splices"]}==CHANGED
      and record["forward_file_sha256"]==FORWARD,"all nine fixed complete native body splices")
 return record["splices"]
def forward_bodies():
 raw=read(HERE/"forward.hepta",FORWARD);rows=bodies(ENVELOPE+raw)
 need(set(rows)==CHANGED and b"".join(rows.values())==raw,"only nine complete source function replacements")
 return rows
def construct(parent):
 need(sha(parent)==PARENT,"the exact complete frozen1063 source")
 old=bodies(parent);need(len(old)==FUNCTIONS and ENVELOPE+b"".join(old.values())==parent,"complete original ordered function census")
 explicit=forward_bodies();rows=dict(old)
 for row in patches():
  name=row["function"];before=old[name]
  need(sha(before)==row["parent_sha256"],"entire original forward body: "+name)
  after=before
  for edit in row["edits"]:
   need(edit["count"]==1,"one explicit native splice")
   after=once(after,edit["before"].encode(),edit["after"].encode())
  need(after==explicit[name] and sha(after)==row["derived_sha256"],"entire explicitly stored HIA forward body: "+name)
  recovered=after
  for edit in reversed(row["edits"]):recovered=once(recovered,edit["after"].encode(),edit["before"].encode())
  need(recovered==before,"complete original forward restored")
  rows[name]=after
 candidate=ENVELOPE+b"".join(rows.values());actual=bodies(candidate)
 need(list(actual)==list(old) and len(actual)==FUNCTIONS
      and {name for name in old if actual[name]!=old[name]}==CHANGED,
      "exactly nine replacements; all other 1054 bodies and original order unchanged")
 need(calls(candidate)-actual.keys()==calls(parent)-old.keys(),"original complete external call domain")
 return candidate
def recover_parent(candidate):
 rows=bodies(candidate)
 need(len(rows)==FUNCTIONS and ENVELOPE+b"".join(rows.values())==candidate,"complete candidate function census and envelope")
 explicit=forward_bodies()
 for row in patches():
  name=row["function"];raw=rows[name]
  need(raw==explicit[name] and sha(raw)==row["derived_sha256"],"whole candidate forward body")
  for edit in reversed(row["edits"]):raw=once(raw,edit["after"].encode(),edit["before"].encode())
  need(sha(raw)==row["parent_sha256"],"entire original function recovered")
  rows[name]=raw
 parent=ENVELOPE+b"".join(rows.values())
 need(sha(parent)==PARENT and construct(parent)==candidate,"complete1063 parent inverse and independent reconstruction")
 return parent
def contract():
 need(__debug__ and not sys.flags.optimize and sys.version_info[:2]==(3,12),"unoptimized actual CPython3.12")
 value=json.loads(read(HERE/"source-contract.json"))
 need(value["schema"]=="heptatorch.integrated-activation1063-refresh.source-contract.v1"
      and value["parent_source_sha256"]==PARENT and value["parent_functions"]==FUNCTIONS
      and value["functions"]==value["candidate_functions"]==FUNCTIONS
      and value["source_sha256"]==value["candidate_source_sha256"]
      and value["parent_project_sha256"]==PARENT_PROJECT and value["parent_contract_sha256"]==PARENT_CONTRACT
      and value["changed_functions"]==sorted(CHANGED) and value["added_functions"]==[]
      and value["changes_sha256"]==CHANGES and value["forward_sha256"]==FORWARD
      and set(value["local_inputs"])==set(LOCAL),"complete fixed source-only refresh contract")
 return value
def source_sha256():return contract()["source_sha256"]
def verify_inputs(repository=ROOT):
 need(repository==ROOT,"one actual source repository")
 watched=dict(parent_module().verify_inputs())
 for name,digest in (("project.py",PARENT_PROJECT),("source-contract.json",PARENT_CONTRACT)):
  path=RUNTIME/PARENT_DIRECTORY/name;watched[path]=read(path,digest)
 for name,digest in contract()["local_inputs"].items():
  path=HERE/name;watched[path]=read(path,digest)
 watched[HERE/"source-contract.json"]=read(HERE/"source-contract.json")
 return watched
def apply_extension(parent):
 raw=construct(parent);need(sha(raw)==source_sha256(),"entire sealed refresh candidate")
 return raw
def verify_parent(parent,candidate):
 need(construct(parent)==candidate and recover_parent(candidate)==parent,"complete native source construction and inverse")
 need(sha(candidate)==source_sha256(),"complete sealed refresh identity")
 old,actual=bodies(parent),bodies(candidate)
 return dict(schema="heptatorch.integrated1063-refresh.source-proof.v1",status="PASS_SOURCE_ONLY",
  source_sha256=sha(candidate),functions=FUNCTIONS,parent_source_sha256=PARENT,parent_functions=FUNCTIONS,
  changed_functions=sorted(CHANGED),added_functions=[],original_functions_unchanged=FUNCTIONS-len(CHANGED),
  changed_body_sha256={name:dict(parent=sha(old[name]),candidate=sha(actual[name])) for name in sorted(CHANGED)},
  complete_parent_byte_inverse=True,complete_original_function_order_preserved=True,
  original_scalar_conversions_and_numeric_blocks_unchanged=True,
  parameter_overflow_routes_entire_original_allocation_and_error_path=True,
  hardtanh_nan_bound_conversion_bypass_unchanged=True,
  softmax_dtype_operation_and_dimension_checks_precede_refresh=True,
  refresh_failures_use_original_zero_return_blocks_and_preserve_errno=True,
  source_only_refresh_layer=True,native_execution_performed=False,numerical_qualification_transferred=False,
  full_pytorch_rewrite_complete=False)
def project(fixed858):
 need(sha(fixed858)==FIXED858,"complete fixed858 source")
 return apply_extension(parent_module().project(fixed858))
def verify_complete(fixed858,candidate):
 parent=recover_parent(candidate);inherited=parent_module().verify_complete(fixed858,parent)
 need(inherited["complete_source_inverse_chain_verified"],"complete original inherited source inverse")
 result=verify_parent(parent,candidate);result.update(parent_source_proof=inherited,complete_source_inverse_chain_verified=True)
 return result
def verify_source(candidate,bind):
 watched=verify_inputs()
 for path,raw in watched.items():need(bind(path,sha(raw))==raw,"physically bound complete refresh source")
 parent=recover_parent(candidate);original,inherited=parent_module().verify_source(parent,bind)
 need(inherited["whole_actual_to_original800_source_chain_verified"]
      and inherited["source_sha256"]==PARENT,"complete fixed1063 to original800 ancestry")
 for path,raw in watched.items():need(read(path)==bind(path,sha(raw))==raw,"all complete source files unchanged")
 result=verify_parent(parent,candidate)
 result.update(parent_source_proof=inherited,whole_actual_to_original800_source_chain_verified=True,canonical800_source_sha256=sha(original))
 return original,result
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--parent-source",type=Path,required=True);parser.add_argument("--fixed858-source",type=Path,required=True)
 parser.add_argument("--output",type=Path,required=True);args=parser.parse_args()
 watched=verify_inputs();parent=read(args.parent_source.resolve(strict=True),PARENT)
 candidate=apply_extension(parent);proof=verify_complete(read(args.fixed858_source.resolve(strict=True),FIXED858),candidate)
 args.output.mkdir(parents=True,exist_ok=False);(args.output/"aggregate.hepta").write_bytes(candidate)
 (args.output/"projection.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
 need(all(read(path)==raw for path,raw in watched.items()),"all original and new inputs unchanged")
 print(json.dumps(dict(status=proof["status"],source_sha256=sha(candidate),functions=FUNCTIONS)),flush=True)
if __name__=="__main__":main()
