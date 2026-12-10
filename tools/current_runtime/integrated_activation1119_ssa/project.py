#!/usr/bin/env python3
"""Apply lossless function-wide SSA naming to the complete frozen actual1119 source."""
import argparse,hashlib,importlib.util,json,re,stat,subprocess,sys
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
PARENT="a34c68c178956dab15d130ace1fae98b6465c6548ab255b6a80409e48e3d2a17"
BASE_PROJECT="133597d8e6b774081b44d72bc9b7631991539a7c833ec7d4c8b78e40bca97bf0"
BASE_CONTRACT="027193c3e00baaf07470d8e9b0ec78eb7d1fa103940d2c84c5c1e12686be839a"
PARENT_DIRECTORY="integrated_activation1119"
FIXED858="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
BUILDER="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
PARTITION="72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4"
COMPILER="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
PARENT_BUILD="52f8fca36ac32f742b94baf16904b232bcb2299227652f255a27748faeaa729d"
PARENT_PREFLIGHT="ab9320d6e6a22d94332c1243d06cf6abc40ef172c22a449f4b9257c9dd2c04dd"
ALPHA="0ca374eb37a893313e7127d73d9934f47ad5e5b9ec648853bd59e1eac147bc80"
DERIVATION="1254a207e9bf595acbe79402f33461bfaf4877fceaae7fd25b2676c46ba347e4"
FUNCTIONS=1119
ADDED=set()
CHANGED=set(["to_original_incoming_describe","native_f32_prelu_input_gradient_word",
"native_f32_prelu_weight_gradient_word","native_prelu_reduce_inner","native_prelu_weight_gradient",
"native_prelu_weight_index","native_f32_prelu_word","native_prelu_weight_stride",
"native_f32_prelu","native_f32_nan_to_num","native_parameterized_elu_unary"])
LOCAL=("project.py","alpha.py","source-derivation.json","source_controls.py","seal.py",
       "preflight.py","build_pair.py","build-driver-derivation.json")
BUILD_REPLACEMENTS=[
("integrated_activation1119_cold_projection","integrated_activation1119_ssa_cold_projection"),
("integrated_activation1119_original_build_admission","integrated_activation1119_ssa_original_build_admission"),
("heptatorch.integrated-activation1119.two-cold.v1","heptatorch.integrated-activation1119-ssa.two-cold.v1")]
_MODULES={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError(message)
def read(path,expected=None):
 path=Path(path);a=path.lstat()
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical single-link whole source")
 raw=path.read_bytes();b=path.lstat();key=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(key(a)==key(b) and (expected is None or sha(raw)==expected),"stable full source SHA256: "+str(path));return raw
def module(path,pin,name):
 raw=read(path,pin);key=(str(path),pin,name)
 if key in _MODULES:return _MODULES[key]
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);_MODULES[key]=m;return m
def replace(raw,a,b):
 need(a and a!=b and raw.count(a)==1,"one complete exact function replacement");return raw.replace(a,b,1)
def base():
 d=RUNTIME/PARENT_DIRECTORY;read(d/"source-contract.json",BASE_CONTRACT)
 return module(d/"project.py",BASE_PROJECT,"ssa_frozen_actual1119_parent")
def parent_module():return base()
def component(kind):return base().component(kind)
def prelu_component():return base().prelu_component()
def nan_component():return base().nan_component()
def mish_component():return base().mish_component()
def bodies(raw,aggregate=True):return base().bodies(raw,aggregate)
def functions(raw):return bodies(raw)
def calls(raw):return base().calls(raw)
def function_count():return FUNCTIONS
def declared_sets():return CHANGED,ADDED
def source_sha256():return contract()["candidate_source_sha256"]
def alpha():return module(HERE/"alpha.py",ALPHA,"exact_whole_function_ssa_alpha")
def builder():return module(RUNTIME/"build.py",BUILDER,"ssa_frozen_generic_builder")
def signatures(rows,watched=None):
 result=alpha().signature_table(rows);build=builder()
 for name,pin in build.SUPPORT.items():
  path=RUNTIME/"source/units"/(name+".hepta");raw=read(path,pin)
  if watched is not None:watched[path]=raw
  for n,(params,results,effects) in build.parse_source(raw,unit=True)["signatures"].items():
   value=(tuple(x.decode() for x in params),tuple(x.decode() for x in results));need(n not in result or result[n]==value,"full fixed support and core call ABI")
   result[n]=value
 return result
def record():
 v=json.loads(read(HERE/"source-derivation.json",DERIVATION))
 need(v["schema"]=="heptatorch.integrated-activation1119-ssa.derivation.v1" and
 v["parent_source_sha256"]==PARENT and v["functions"]==FUNCTIONS and v["alpha_source_sha256"]==ALPHA and
 set(v["changed_functions"])==CHANGED and v["unchanged_functions"]==1108 and
 v["complete_parent_byte_inverse"] and v["all_instruction_literals_targets_ABI_and_block_order_preserved"],
 "complete deterministic alpha derivation")
 return v
def patches(parent):
 need(sha(parent)==PARENT,"whole immutable failed1119 source")
 rows=bodies(parent);sigs=signatures(rows);a=alpha();changes={};declared=record()
 for name,body in rows.items():
  transformed,mapping=a.normalize(body,sigs)
  if transformed!=body:
   actual=dict(before_sha256=sha(body),after_sha256=sha(transformed),mapping=mapping)
   need(name in CHANGED and declared["changed_functions"][name]==actual,"every complete body and alpha mapping")
   changes[name]=(body,transformed)
 need(set(changes)==CHANGED,"all and only eleven original compiler-refused functions")
 return changes
def construct(parent):
 changes=patches(parent);candidate=parent
 for name,(before,after) in changes.items():candidate=replace(candidate,before,after)
 old,new=bodies(parent),bodies(candidate)
 need(old.keys()==new.keys() and len(new)==FUNCTIONS and {n for n in old if old[n]!=new[n]}==CHANGED and
 calls(parent)==calls(candidate),"all1119 function names, calls and1108 complete bodies unchanged")
 inverse=candidate;sigs=signatures(new)
 for name,(before,after) in changes.items():
  restored=alpha().restore(after,record()["changed_functions"][name]["mapping"],sigs)
  need(restored==before,"entire function alpha inverse");inverse=replace(inverse,after,before)
 need(inverse==parent and sha(candidate)==record()["source_sha256"],"complete original1119 byte inverse and deterministic output")
 return candidate
def recover_parent(candidate):
 rows=bodies(candidate);need(len(rows)==FUNCTIONS and CHANGED<=rows.keys(),"complete actual1119 corrected source")
 sigs=signatures(rows);parent=candidate;declared=record()
 for name,body in rows.items():alpha().audit(body,sigs,True)
 for name in sorted(CHANGED):
  body=rows[name];row=declared["changed_functions"][name]
  need(sha(body)==row["after_sha256"],"complete corrected body identity")
  old=alpha().restore(body,row["mapping"],sigs)
  need(sha(old)==row["before_sha256"],"complete original compiler-refused body identity")
  parent=replace(parent,body,old)
 need(sha(parent)==PARENT and construct(parent)==candidate,"full old1119 source and independent reconstruction")
 return parent
def generic_parse(candidate):
 build=builder();read(RUNTIME/"partition.py",PARTITION);parsed=build.parse_source(candidate)
 need(build.LIMITS["parameters"]==16 and parsed["functions"]==FUNCTIONS,"unchanged full generic parser limits")
 sigs=signatures(parsed["definitions"])
 for body in parsed["definitions"].values():alpha().audit(body,sigs,True)
 return parsed
def contract():
 need(__debug__ and not sys.flags.optimize and sys.version_info[:2]==(3,12),"fixed unoptimized CPython3.12")
 v=json.loads(read(HERE/"source-contract.json"))
 need(v["schema"]=="heptatorch.integrated-activation1119-ssa.source-contract.v1" and
 v["parent_source_sha256"]==PARENT and v["parent_project_sha256"]==BASE_PROJECT and
 v["parent_contract_sha256"]==BASE_CONTRACT and v["parent_functions"]==FUNCTIONS and
 v["source_sha256"]==v["candidate_source_sha256"]==record()["source_sha256"] and
 v["functions"]==v["candidate_functions"]==FUNCTIONS and v["changed_functions"]==sorted(CHANGED) and
 v["added_functions"]==[] and set(v["local_inputs"])==set(LOCAL) and
 v["alpha_sha256"]==ALPHA and v["derivation_sha256"]==DERIVATION and
 v["original_builder_sha256"]==BUILDER and v["original_partition_sha256"]==PARTITION and
 v["original_compiler_sha256"]==COMPILER and v["original_parameter_limit"]==16,
 "complete immutable function-wide SSA source contract")
 return v
def verify_build_driver(watched):
 origin=RUNTIME/PARENT_DIRECTORY/"build_pair.py";before=read(origin,PARENT_BUILD);after=read(HERE/"build_pair.py")
 expected=before
 for old,new in BUILD_REPLACEMENTS:expected=replace(expected,old.encode(),new.encode())
 need(expected==after,"full original build driver with only three identity changes")
 restored=after
 for old,new in reversed(BUILD_REPLACEMENTS):restored=replace(restored,new.encode(),old.encode())
 need(restored==before,"whole original generic cold driver inverse")
 row=json.loads(read(HERE/"build-driver-derivation.json"))
 need(row==dict(schema="heptatorch.integrated-activation1119-ssa.build-driver-derivation.v1",
  before_sha256=PARENT_BUILD,after_sha256=sha(after),replacements=[list(x) for x in BUILD_REPLACEMENTS],
  complete_original_inverse=True,numerical_predicates_changed=False),"exact build driver derivation record")
 watched[origin]=before;watched[HERE/"build_pair.py"]=after
 return True
def verify_inputs(repository=ROOT):
 need(repository==ROOT,"one canonical complete repository");v=contract();watched=dict(base().verify_inputs())
 for path,pin in ((RUNTIME/PARENT_DIRECTORY/"project.py",BASE_PROJECT),
 (RUNTIME/PARENT_DIRECTORY/"source-contract.json",BASE_CONTRACT),(RUNTIME/"build.py",BUILDER),
 (RUNTIME/"partition.py",PARTITION),(RUNTIME/PARENT_DIRECTORY/"preflight.py",PARENT_PREFLIGHT)):
  raw=read(path,pin);need(path not in watched or watched[path]==raw,"one complete original input identity");watched[path]=raw
 for name,pin in v["local_inputs"].items():
  rel=PurePosixPath(name)
  need(str(rel)==name and not rel.is_absolute() and not {"",".",".."}&set(rel.parts) and "\\" not in name,"canonical local source path")
  path=HERE/name;raw=read(path,pin);need(path not in watched or watched[path]==raw,"same complete input role");watched[path]=raw
 watched[HERE/"source-contract.json"]=read(HERE/"source-contract.json")
 signatures({},watched);verify_build_driver(watched)
 need(watched[HERE/"alpha.py"]==read(HERE/"alpha.py",ALPHA) and
 watched[HERE/"source-derivation.json"]==read(HERE/"source-derivation.json",DERIVATION),"strict alpha and inverse identities")
 return watched
def apply_extension(parent):
 candidate=construct(parent);need(sha(candidate)==contract()["source_sha256"],"entire sealed alpha-corrected source");return candidate
def verify_parent(parent,candidate):
 need(apply_extension(parent)==candidate and recover_parent(candidate)==parent,"complete source forward and inverse")
 parsed=generic_parse(candidate)
 return dict(schema="heptatorch.integrated-activation1119-ssa.source-proof.v1",status="PASS_SOURCE_ONLY",
 source_sha256=sha(candidate),functions=FUNCTIONS,parent_source_sha256=PARENT,parent_functions=FUNCTIONS,
 parent_project_sha256=BASE_PROJECT,parent_contract_sha256=BASE_CONTRACT,changed_functions=sorted(CHANGED),
 added_functions=[],original_functions_unchanged=1108,complete_parent_byte_inverse=True,
 alpha_source_sha256=ALPHA,source_derivation_sha256=DERIVATION,
 all_function_ssa_definitions_unique=True,all_block_parameters_included=True,
 original_same_block_ambiguity_and_cross_block_free_references_rejected=True,
 literals_instructions_call_targets_branch_targets_ABI_and_block_order_preserved=True,
 original_builder_sha256=BUILDER,original_partition_sha256=PARTITION,original_parameter_limit=16,
 complete_original_parser_passed=True,parsed_blocks=parsed["blocks"],parsed_instructions=parsed["instructions"],
 source_contract_sha256=sha(read(HERE/"source-contract.json")),
 native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def project(fixed858):
 need(sha(fixed858)==FIXED858,"entire frozen858 source");return apply_extension(base().project(fixed858))
def verify_complete(fixed858,candidate):
 parent=recover_parent(candidate);inherited=base().verify_complete(fixed858,parent)
 need(inherited["complete_source_inverse_chain_verified"],"entire inherited858 to1119 source chain")
 result=verify_parent(parent,candidate);result.update(inherited1119_source_proof=inherited,
 complete_source_inverse_chain_verified=True);return result
def verify_source(candidate,bind):
 watched=verify_inputs()
 for path,raw in watched.items():need(bind(path,sha(raw))==raw,"every original and alpha input bound in full")
 parent=recover_parent(candidate);proof=verify_parent(parent,candidate);original,inherited=base().verify_source(parent,bind)
 need(inherited["whole_actual_to_original800_source_chain_verified"] and inherited["source_sha256"]==PARENT,
 "entire original1119 to original800 ancestry")
 for path,raw in watched.items():need(read(path)==bind(path,sha(raw))==raw,"all physical source inputs unchanged")
 proof.update(inherited1119_source_proof=inherited,whole_actual_to_original800_source_chain_verified=True,
 canonical800_source_sha256=sha(original),historical_native_PASS_transferred=False)
 return original,proof
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 for name in ("parent-source","fixed858-source","output"):parser.add_argument("--"+name,required=True,type=Path)
 args=parser.parse_args();watched=verify_inputs()
 parent=read(args.parent_source.resolve(strict=True),PARENT);fixed=read(args.fixed858_source.resolve(strict=True),FIXED858)
 candidate=apply_extension(parent);generic_parse(candidate);proof=verify_complete(fixed,candidate)
 args.output.mkdir(parents=True,exist_ok=False);(args.output/"aggregate.hepta").write_bytes(candidate)
 (args.output/"projection.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
 subprocess.run([sys.executable,"-I","-S","-B",str(RUNTIME/"partition.py"),"--runtime",str(args.output/"aggregate.hepta"),
 "--name","integrated-activation1119-ssa","--prefix","activation1119ssa","--output",str(args.output/"source")],check=True)
 need(all(read(path)==raw for path,raw in watched.items()),"all complete original and repaired projection inputs unchanged")
 print(json.dumps(dict(status=proof["status"],source_sha256=sha(candidate),functions=FUNCTIONS)),flush=True)
if __name__=="__main__":main()
