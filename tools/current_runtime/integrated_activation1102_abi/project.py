#!/usr/bin/env python3
"""Repair one frozen PReLU HIA block ABI and retain the complete actual1102/original800 ancestry."""
import argparse,hashlib,importlib.util,json,re,stat,subprocess,sys
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
PARENT="f03ac441d2adc99a2ff21f32dc6c095ea540997165ce7aaf495e19dc176a0777"
BASE_PROJECT="02c6cd9849bf0f7c610c120b01e5522045ec0f6f818b4c25b3711720b0fb24a6"
BASE_CONTRACT="6e218368a22a3d58958f3b8597fd5b361d3b1c5e4ee91a5ae659e3f5590a602d"
PARENT_DIRECTORY="integrated_activation1102"
FIXED858="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
BUILDER="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
PARTITION="72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4"
ORIGINAL_PHASE="2b9f201b5657c970c95962aae1edfed10d0af69c305df7ffa12ee986715e923a"
CORRECTED_PHASE="25ae74e67387f9d12983658d9cfbf419c0cfad098f36c60fca47ee7a107f3258"
DERIVE="129523de2e2d3c94797ed0265c378650ac5a748949be69c39c27c708f627d94f"
FUNCTIONS=1102
ADDED=set()
CHANGED={"native_prelu_forward_phase"}
KERNELS=("phase.hepta",)
LOCAL=("project.py","derive_phase.py","source_controls.py","seal.py","preflight.py","source-derivation.json")
_MODULES={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError(message)
def read(path,expected=None):
 path=Path(path);a=path.lstat();need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical single-link complete source")
 raw=path.read_bytes();b=path.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(b) and (expected is None or sha(raw)==expected),"whole stable source: "+str(path));return raw
def module(path,pin,name):
 raw=read(path,pin);key=(str(path),pin,name)
 if key in _MODULES:return _MODULES[key]
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);_MODULES[key]=m;return m
def replace(raw,a,b):
 need(a and a!=b and raw.count(a)==1,"one complete declared HIA source replacement");return raw.replace(a,b,1)
def base():
 directory=RUNTIME/PARENT_DIRECTORY;read(directory/"source-contract.json",BASE_CONTRACT)
 return module(directory/"project.py",BASE_PROJECT,"prelu_abi_frozen_actual1102_parent")
def parent_module():return base()
def component(kind):return base().component(kind)
def prelu_component():return base().prelu_component()
def mish_component():return base().mish_component()
def bodies(raw,aggregate=True):return base().bodies(raw,aggregate)
def functions(raw):return bodies(raw)
def calls(raw):return base().calls(raw)
def function_count():return FUNCTIONS
def source_sha256():return contract()["candidate_source_sha256"]
def derivation():return module(HERE/"derive_phase.py",DERIVE,"prelu_abi_exact_phase_derivation")
def forward_bodies():return bodies(read(HERE/"phase.hepta",CORRECTED_PHASE),False)
def patches(parent):
 need(sha(parent)==PARENT,"whole original actual1102 parent");old=bodies(parent)
 before=old["native_prelu_forward_phase"];after=read(HERE/"phase.hepta",CORRECTED_PHASE);d=derivation()
 need(sha(before)==ORIGINAL_PHASE and d.derive(before)==after and d.inverse(after)==before,"complete original and corrected HIA phase bodies")
 return {"native_prelu_forward_phase":(before,after)}
def construct(parent):
 changes=patches(parent);candidate=parent
 for name,(before,after) in changes.items():candidate=replace(candidate,before,after)
 old,new=bodies(parent),bodies(candidate)
 need(len(old)==len(new)==FUNCTIONS and new.keys()==old.keys() and
      {n for n in old if old[n]!=new[n]}==CHANGED and calls(candidate)==calls(parent),"one entire phase body changed; all1101 other bodies and call domain preserved")
 inverse=candidate
 for name,(before,after) in changes.items():inverse=replace(inverse,after,before)
 need(inverse==parent,"entire original1102 byte inverse")
 return candidate
def recover_parent(candidate):
 rows=bodies(candidate);after=rows["native_prelu_forward_phase"];before=derivation().inverse(after)
 parent=replace(candidate,after,before)
 need(sha(parent)==PARENT and construct(parent)==candidate,"whole frozen1102 inverse and independent reconstruction")
 return parent
def generic_parse(candidate):
 build=module(RUNTIME/"build.py",BUILDER,"prelu_abi_unchanged_complete_build_parser")
 read(RUNTIME/"partition.py",PARTITION);result=build.parse_source(candidate)
 need(build.LIMITS["parameters"]==16 and result["functions"]==FUNCTIONS,"all actual aggregate functions parsed under unchanged original limits")
 return result
def contract():
 need(__debug__ and not sys.flags.optimize and sys.version_info[:2]==(3,12),"fixed unoptimized CPython3.12")
 v=json.loads(read(HERE/"source-contract.json"))
 need(v["schema"]=="heptatorch.integrated-activation1102-abi.source-contract.v1" and
  v["parent_source_sha256"]==PARENT and v["parent_project_sha256"]==BASE_PROJECT and
  v["parent_contract_sha256"]==BASE_CONTRACT and v["parent_functions"]==FUNCTIONS and
  v["source_sha256"]==v["candidate_source_sha256"] and v["functions"]==v["candidate_functions"]==FUNCTIONS and
  v["changed_functions"]==sorted(CHANGED) and v["added_functions"]==[] and
  set(v["kernel_files"])==set(KERNELS) and set(v["local_inputs"])==set(LOCAL) and
  v["original_phase_sha256"]==ORIGINAL_PHASE and v["corrected_phase_sha256"]==CORRECTED_PHASE and
  v["original_builder_sha256"]==BUILDER and v["original_partition_sha256"]==PARTITION and
  v["original_parameter_limit"]==16,"complete PReLU ABI correction source contract")
 return v
def verify_inputs(repository=ROOT):
 need(repository==ROOT,"one complete actual repository");v=contract();watched=dict(base().verify_inputs())
 for path,pin in ((RUNTIME/PARENT_DIRECTORY/"project.py",BASE_PROJECT),
                  (RUNTIME/PARENT_DIRECTORY/"source-contract.json",BASE_CONTRACT),
                  (RUNTIME/"build.py",BUILDER),(RUNTIME/"partition.py",PARTITION)):
  raw=read(path,pin);need(path not in watched or watched[path]==raw,"one complete original source identity");watched[path]=raw
 for group in ("local_inputs","kernel_files"):
  for name,pin in v[group].items():
   relative=PurePosixPath(name)
   need(str(relative)==name and not relative.is_absolute() and not {"",".",".."}&set(relative.parts) and "\\" not in name,"canonical local source role")
   path=HERE/name;raw=read(path,pin);need(path not in watched or watched[path]==raw,"same physical source across roles");watched[path]=raw
 watched[HERE/"source-contract.json"]=read(HERE/"source-contract.json")
 record=json.loads(watched[HERE/"source-derivation.json"])
 need(record["parent_source_sha256"]==PARENT and record["source_sha256"]==v["source_sha256"] and
  record["original_body_sha256"]==ORIGINAL_PHASE and record["corrected_body_sha256"]==CORRECTED_PHASE and
  record["replacements"]==[dict(before=a,after=b) for a,b in derivation().REPLACEMENTS] and
  record["complete_original1102_byte_inverse"] and record["remaining1101_functions_byte_identical"] and
  not record["ownership_or_storage_writes_added"],"exact whole phase source derivation receipt")
 return watched
def apply_extension(parent):
 candidate=construct(parent);need(sha(candidate)==contract()["source_sha256"],"entire sealed ABI-corrected source");return candidate
def verify_parent(parent,candidate):
 need(apply_extension(parent)==candidate and recover_parent(candidate)==parent,"whole source forward/inverse")
 parsed=generic_parse(candidate);old,new=bodies(parent),bodies(candidate)
 return dict(schema="heptatorch.integrated-activation1102-abi.source-proof.v1",status="PASS_SOURCE_ONLY",
  source_sha256=sha(candidate),functions=FUNCTIONS,parent_source_sha256=PARENT,parent_functions=FUNCTIONS,
  parent_project_sha256=BASE_PROJECT,parent_contract_sha256=BASE_CONTRACT,changed_functions=sorted(CHANGED),added_functions=[],
  original_functions_unchanged=sum(old[n]==new[n] for n in old),complete_parent_byte_inverse=True,
  original_phase_sha256=ORIGINAL_PHASE,corrected_phase_sha256=CORRECTED_PHASE,
  original_builder_sha256=BUILDER,original_partition_sha256=PARTITION,original_parameter_limit=16,
  complete_original_parser_passed=True,parsed_blocks=parsed["blocks"],parsed_instructions=parsed["instructions"],
  readonly_rank_and_order_recomputation=True,ownership_or_storage_writes_added=False,
  source_contract_sha256=sha(read(HERE/"source-contract.json")),
  native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def project(fixed858):
 need(sha(fixed858)==FIXED858,"whole frozen858 source");return apply_extension(base().project(fixed858))
def verify_complete(fixed858,candidate):
 parent=recover_parent(candidate);inherited=base().verify_complete(fixed858,parent)
 need(inherited["complete_source_inverse_chain_verified"],"complete inherited858 to1102 byte inverse")
 result=verify_parent(parent,candidate);result.update(inherited1102_source_proof=inherited,complete_source_inverse_chain_verified=True);return result
def verify_source(candidate,bind):
 watched=verify_inputs()
 for path,raw in watched.items():need(bind(path,sha(raw))==raw,"every complete original and correction source input physically bound")
 parent=recover_parent(candidate);proof=verify_parent(parent,candidate)
 original,inherited=base().verify_source(parent,bind)
 need(inherited["whole_actual_to_original800_source_chain_verified"] and inherited["source_sha256"]==PARENT,"full actual1102 to original800 source ancestry")
 for path,raw in watched.items():need(read(path)==bind(path,sha(raw))==raw,"all physical source bytes unchanged after full inverse")
 proof.update(inherited1102_source_proof=inherited,whole_actual_to_original800_source_chain_verified=True,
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
  "--name","integrated-activation1102-abi","--prefix","activation1102abi","--output",str(args.output/"source")],check=True)
 need(all(read(path)==raw for path,raw in watched.items()),"all original and repaired projection inputs unchanged")
 print(json.dumps(dict(status=proof["status"],source_sha256=sha(candidate),functions=FUNCTIONS)),flush=True)
if __name__=="__main__":main()
