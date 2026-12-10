#!/usr/bin/env python3
"""Resolve the public PReLU weight handle before its native Tensor node checks."""
import argparse,hashlib,importlib.util,json,re,stat,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
PARENT_DIRECTORY="integrated_activation1154"
COMPILER="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
FIX_DIRECTORY="integrated_activation1119_prelu_handle"
FIX_PROJECT="675792d3acc0d2729a69ea55790bd1c1c3ff0ea2d7411edf2891002085d4a3f0"
FIX_CONTRACT="4c067cafb9df6cd64abf834548faded52af5e0bb7e0f88a096cbfc2ac1e18d6f"
FIX_SOURCE="4402c63e4dbc5b0cf1bf9ec7898c3a149098065890eff1cd21916992989e0b3b"
PARENT="51aca4680290a7ca08c352b1d141bc2d239de06b8f15dccd09c395ee1ad6e7e5"
PARENT_PROJECT="f4693264540cc1ab33647807de705315c905bc86091df484062ac0558bf37579"
PARENT_CONTRACT="7a13089da6d5dd569c6fda4308fba73238418e5948a8725da0034e44dcf5b893"
FIXED858="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
CHANGES="f41412bf3f619be5bceec7b4c2a3ddd98dfdf46543938a02aa79f2d662f78db0"
FORWARD="05661c6bf6ea6e2cc528478cbfa889f0b3c91b00290376857e8ba4be45824c76"
FUNCTIONS=1154
CHANGED={"nan_to_num_previous_parameterized_unary"}
ADDED=()
LOCAL=("project.py","source_controls.py","seal.py","changes.json","forward.hepta","generic_preflight.py","preflight.py","build_pair.py","framework-derivation.json")
ENVELOPE=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
_MODULE=None
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
 if not value:raise ValueError("native PReLU public weight source: "+message)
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
  spec=importlib.util.spec_from_file_location("prelu_handle1154_frozen_complete_parent",path)
  value=importlib.util.module_from_spec(spec);sys.modules[spec.name]=value
  exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__);_MODULE=value
 return _MODULE
def base():return parent_module()
def fix_component():
 directory=RUNTIME/FIX_DIRECTORY;read(directory/"source-contract.json",FIX_CONTRACT)
 return module(directory/"project.py",FIX_PROJECT,"frozen1119_public_weight_fix")
def module(path,pin,name):return base().module(path,pin,name)
def component(kind):return base().component(kind)
def prelu_component():return base().prelu_component()
def nan_component():return base().nan_component()
def mish_component():return base().mish_component()
def builder():return base().builder()
def alpha():return base().alpha()
def signatures(rows,watched=None):return base().signatures(rows,watched)
def generic_parse(raw):return base().generic_parse(raw)
def bodies(raw):return parent_module().bodies(raw)
def functions(raw):return bodies(raw)
def function_count():return FUNCTIONS
def calls(raw):return set(x.decode() for x in re.findall(rb'"function":"([^"]+)"',raw))
def once(raw,before,after):
 need(before and before!=after and raw.count(before)==1,"one complete declared source splice")
 return raw.replace(before,after,1)
def patches():
 record=json.loads(read(HERE/"changes.json",CHANGES))
 need(record["schema"]=="heptatorch.integrated1154-prelu-handle.complete-function-splices.v1"
      and record["parent_source_sha256"]==PARENT and record["parent_functions"]==FUNCTIONS
      and record["candidate_functions"]==FUNCTIONS and record["added_functions"]==[]
      and set(record["changed_functions"])==CHANGED
      and len(record["splices"])==len(CHANGED)
      and {x["function"] for x in record["splices"]}==CHANGED
      and record["forward_file_sha256"]==FORWARD,"the one fixed complete native body splice")
 need(record["splices"]==fix_component().patches(),"same exact previously sealed single call fix")
 return record["splices"]
def forward_bodies():
 raw=read(HERE/"forward.hepta",FORWARD);rows=bodies(ENVELOPE+raw)
 need(set(rows)==CHANGED and b"".join(rows.values())==raw,"only one complete native function replacement")
 need(rows==fix_component().forward_bodies(),"entire corrected dispatcher identical to fixed1119 component")
 return rows
def construct(parent):
 need(sha(parent)==PARENT,"the exact complete frozen1154 SSA source")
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
      "exactly one replacement; all other 1153 bodies and original order unchanged")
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
 need(sha(parent)==PARENT and construct(parent)==candidate,"complete1154 SSA parent inverse and independent reconstruction")
 return parent
def expected_contract():
 record=json.loads(read(HERE/"changes.json",CHANGES))
 return dict(schema="heptatorch.integrated-activation1154-prelu-handle.source-contract.v1",
  parent_source_sha256=PARENT,parent_functions=FUNCTIONS,source_sha256=record["candidate_source_sha256"],
  candidate_source_sha256=record["candidate_source_sha256"],functions=FUNCTIONS,candidate_functions=FUNCTIONS,
  parent_project_sha256=PARENT_PROJECT,parent_contract_sha256=PARENT_CONTRACT,
  fix_component=dict(directory=FIX_DIRECTORY,project_sha256=FIX_PROJECT,contract_sha256=FIX_CONTRACT,source_sha256=FIX_SOURCE),
  changed_functions=sorted(CHANGED),added_functions=[],changes_sha256=CHANGES,forward_sha256=FORWARD,
  local_inputs={name:sha(read(HERE/name)) for name in LOCAL},
  original_body_byte_inverse_required=True,all_original_numeric_layout_autograd_bodies_preserved=True,
  native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def contract():
 need(__debug__ and not sys.flags.optimize and sys.version_info[:2]==(3,12),"unoptimized actual CPython3.12")
 value=json.loads(read(HERE/"source-contract.json"))
 need(value==expected_contract(),"complete exact public weight source contract; unknown or absent fields rejected")
 return value
def source_sha256():return contract()["source_sha256"]
FRAMEWORK=json.loads("{\"generic_preflight.py\":{\"origin\":\"integrated_activation1154/generic_preflight.py\",\"sha256\":\"6439278cac282af4a93ae092efe2c9f4a5178fda16b0b85a97db856300cbc823\",\"replacements\":[[\"\\\"integrated-activation1154\\\"\",\"\\\"integrated-activation1154-prelu-handle\\\"\"],[\"\\\"activation1154\\\"\",\"\\\"activation1154preluhandle\\\"\"]]},\"preflight.py\":{\"origin\":\"integrated_activation1154/preflight.py\",\"sha256\":\"2bd499e3259be9d3393a6d58c999d81d9f30089b42f1784fad786f4178e0138e\",\"replacements\":[[\"actual1154_native_compiler_preflight_project\",\"actual1154_prelu_handle_native_compiler_preflight_project\"],[\"actual1154_original_generic_preflight\",\"actual1154_prelu_handle_original_generic_preflight\"],[\"PASS_ALL1154_GLOBAL_SSA_AND_ALL23_NATIVE_COMPILER_PREFLIGHT_ONLY\",\"PASS_FIXED1154_HANDLE_GLOBAL_SSA_AND_ALL23_NATIVE_COMPILER_PREFLIGHT_ONLY\"]]},\"build_pair.py\":{\"origin\":\"integrated_activation1154/build_pair.py\",\"sha256\":\"43dbac01b6b78e22f4409d27fd657ffe6e9ac1a39b58951b4e098e2daaf0b06a\",\"replacements\":[[\"integrated_activation1154_cold_projection\",\"integrated_activation1154_prelu_handle_cold_projection\"],[\"integrated_activation1154_original_build_admission\",\"integrated_activation1154_prelu_handle_original_build_admission\"],[\"heptatorch.integrated-activation1154.two-cold.v1\",\"heptatorch.integrated-activation1154-prelu-handle.two-cold.v1\"]]}}")
def verify_framework(watched):
 records={}
 for name,spec in FRAMEWORK.items():
  path=RUNTIME/spec["origin"];before=read(path,spec["sha256"]);after=read(HERE/name);expected=before
  for old,new in spec["replacements"]:expected=once(expected,old.encode(),new.encode())
  need(expected==after,"whole original1154 framework with explicit identity-only changes")
  inverse=after
  for old,new in reversed(spec["replacements"]):inverse=once(inverse,new.encode(),old.encode())
  need(inverse==before,"whole original1154 framework byte inverse")
  records[name]=dict(origin=spec["origin"],before_sha256=spec["sha256"],after_sha256=sha(after),
   replacements=spec["replacements"],complete_original_inverse=True,numerical_predicates_changed=False)
  watched[path]=before;watched[HERE/name]=after
 expected=dict(schema="heptatorch.integrated1154-prelu-handle.framework-inverse.v1",files=records)
 need(json.loads(read(HERE/"framework-derivation.json"))==expected,"all exact framework derivation fields")
 return expected
def verify_inputs(repository=ROOT):
 need(repository==ROOT,"one actual source repository")
 watched=dict(parent_module().verify_inputs())
 for path,raw in fix_component().verify_inputs().items():
  need(path not in watched or watched[path]==raw,"same physical complete ancestry input")
  watched[path]=raw
 for name,digest in (("project.py",PARENT_PROJECT),("source-contract.json",PARENT_CONTRACT)):
  path=RUNTIME/PARENT_DIRECTORY/name;watched[path]=read(path,digest)
 for name,digest in contract()["local_inputs"].items():
  path=HERE/name;watched[path]=read(path,digest)
 watched[HERE/"source-contract.json"]=read(HERE/"source-contract.json")
 verify_framework(watched)
 return watched
def apply_extension(parent):
 raw=construct(parent);need(sha(raw)==source_sha256(),"entire sealed PReLU weight handle candidate")
 return raw
def verify_parent(parent,candidate):
 need(construct(parent)==candidate and recover_parent(candidate)==parent,"complete native source construction and inverse")
 need(sha(candidate)==source_sha256(),"complete sealed PReLU weight handle identity")
 old,actual=bodies(parent),bodies(candidate)
 parsed=generic_parse(candidate)
 fix=fix_component();fix_parent=base().recover_parent(parent)
 need(sha(fix_parent)==fix.PARENT,"whole common SSA1119 parent of both component and integration")
 fix_candidate=fix.apply_extension(fix_parent)
 fix_proof=fix.verify_parent(fix_parent,fix_candidate)
 need(sha(fix_candidate)==FIX_SOURCE,"whole fixed1119 single-call component")
 return dict(schema="heptatorch.integrated1154-prelu-handle.source-proof.v1",status="PASS_SOURCE_ONLY",
  source_sha256=sha(candidate),functions=FUNCTIONS,parent_source_sha256=PARENT,parent_functions=FUNCTIONS,
  changed_functions=sorted(CHANGED),added_functions=[],original_functions_unchanged=FUNCTIONS-len(CHANGED),
  changed_body_sha256={name:dict(parent=sha(old[name]),candidate=sha(actual[name])) for name in sorted(CHANGED)},
  complete_parent_byte_inverse=True,complete_original_function_order_preserved=True,
  public_weight_handle_resolved_through_original_public_node=True,
  packet_backreference_and_tensor_generation_checks_preserved=True,
  original_native_prelu_numerical_layout_and_autograd_bodies_unchanged=True,
  original_native_prelu_input_then_weight_dtype_checks_preserved=True,
  full_function_SSA_and_fixed_builder_ABI_passed=True,parsed_blocks=parsed["blocks"],
  fixed1119_component_proof=fix_proof,whole_fix_component_inverse_verified=True,
  source_only_public_handle_layer=True,native_execution_performed=False,numerical_qualification_transferred=False,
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
 for path,raw in watched.items():need(bind(path,sha(raw))==raw,"physically bound complete PReLU public weight source")
 parent=recover_parent(candidate);original,inherited=parent_module().verify_source(parent,bind)
 need(inherited["whole_actual_to_original800_source_chain_verified"]
      and inherited["source_sha256"]==PARENT,"complete fixed1154 SSA to original800 ancestry")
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
 subprocess.run([sys.executable,"-I","-S","-B",str(RUNTIME/"partition.py"),"--runtime",str(args.output/"aggregate.hepta"),
  "--name","integrated-activation1154-prelu-handle","--prefix","activation1154preluhandle","--output",str(args.output/"source")],check=True)
 need(all(read(path)==raw for path,raw in watched.items()),"all original and new inputs unchanged")
 print(json.dumps(dict(status=proof["status"],source_sha256=sha(candidate),functions=FUNCTIONS)),flush=True)
if __name__=="__main__":main()
