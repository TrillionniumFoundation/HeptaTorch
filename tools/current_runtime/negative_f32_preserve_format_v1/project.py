#!/usr/bin/env python3
"""Independent F32 Neg6 forward and gradient preserve-format source layer."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;RUNTIME=HERE.parent;ROOT=RUNTIME.parents[1]
PARENT_DIRECTORY="integrated_activation1217_common_inputs_v2"
PARENT_PROJECT="7867c67d06d1d57e087254cdfaca59b6f85b72eeb3e1e720dfb4ec4d6c09b219"
PARENT_CONTRACT="abd85099b8e8a64f6b65a91c7a90de70f5ec0c1f21687d0ada6b5f34efc43ce9"
PARENT="00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084"
SOURCE="d2e8dac716b683858138388a46c93093fc6b1c369750fb746565194667eb8ede"
FUNCTIONS=1221
COMPILER="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
CHANGED=("unary","to_original_incoming_describe","scalar_previous_incoming_mark_preserve_targets")
ADDED=("negative_layout_previous_unary","negative_layout_previous_incoming_describe","native_f32_negative_preserve","native_negative_incoming_layout")
ALIASES={"unary":"negative_layout_previous_unary","to_original_incoming_describe":"negative_layout_previous_incoming_describe"}
LOCAL=("project.py","source_controls.py","README.md","source-origin.json","reference-origin.json","source-roles.json","marker-entire-function-derivation.json","forward-complete-derivation.json","gradient-layout-complete-derivation.json","incoming-dispatch-complete-derivation.json","fixed-autograd-source.json")+tuple("original/"+n+".hepta"for n in CHANGED)+tuple("changes/"+n+".hepta"for n in CHANGED)+tuple("helpers/"+n+".hepta"for n in ADDED)
LOCAL+=("generic_preflight.py","preflight.py","seal.py","framework-derivation.json","framework-origin/generic_preflight.py","framework-origin/preflight.py","framework-origin/seal.py")
FRAMEWORK_PINS={"generic_preflight.py":"7c2c3f2424dadaf4870991252eff38f9a48289bec1bd042d4449d10d34e44f82","preflight.py":"c3538a9fbcdf7896e20c316bb8cbe7881406d5c720ccf36b56162f4e7bd68e63","seal.py":"259b90bbb9e492efbc3059ac9b3b2d986713881774c8e5e452e35366c7f73896"}
MODULES={}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError("F32 Neg preserve format: "+m)
def read(path,pin=None):
 path=Path(path);a=path.lstat()
 need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1,"canonical complete single-link input")
 raw=path.read_bytes();b=path.lstat();sig=lambda st:(st.st_dev,st.st_ino,st.st_mode,st.st_nlink,st.st_size,st.st_mtime_ns,st.st_ctime_ns)
 need(sig(a)==sig(b)and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"stable whole input "+str(path));return raw
def once(raw,a,b):
 need(a and a!=b and raw.count(a)==1,"one complete exact replacement");return raw.replace(a,b,1)
def module(path,pin,name):
 raw=read(path,pin);key=(str(path),pin,name)
 if key not in MODULES:
  sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sys.modules[name]=m;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);MODULES[key]=m
 return MODULES[key]
def base():
 read(RUNTIME/PARENT_DIRECTORY/"source-contract.json",PARENT_CONTRACT)
 return module(RUNTIME/PARENT_DIRECTORY/"project.py",PARENT_PROJECT,"negative_f32_complete_common_parent")
def parent_module():return base()
def builder():return base().builder()
def alpha():return base().alpha()
def signatures(rows,watched=None):return base().signatures(rows,watched)
def bodies(raw):return {m[1].decode():m[0]for m in re.finditer(rb"^fn (\w+)\(.*?^end\n",raw,re.M|re.S)}
def functions(raw):return bodies(raw)
def function_count():return FUNCTIONS
def suffix():return b"".join(read(HERE/"helpers"/(n+".hepta"))for n in ADDED)
def construct(parent):
 need(sha(parent)==PARENT and len(bodies(parent))==1217,"whole original common1217 parent")
 before=bodies(parent);candidate=parent
 for name in CHANGED:
  original=read(HERE/"original"/(name+".hepta"));after=read(HERE/"changes"/(name+".hepta"))
  need(before[name]==original and after.startswith(("fn "+name+"(").encode()),"whole current-parent changed function "+name);candidate=once(candidate,original,after)
 for name,alias in ALIASES.items():need(read(HERE/"helpers"/(alias+".hepta"))==before[name].replace(("fn "+name+"(").encode(),("fn "+alias+"(").encode(),1),"complete current-parent alias")
 candidate+=suffix();need(sha(candidate)==SOURCE,"exact independent Neg source");return candidate
def recover_parent(candidate):
 need(sha(candidate)==SOURCE,"whole Neg source");tail=suffix();need(candidate.endswith(tail),"entire four added functions");original=candidate[:-len(tail)]
 for name in reversed(CHANGED):original=once(original,read(HERE/"changes"/(name+".hepta")),read(HERE/"original"/(name+".hepta")))
 need(sha(original)==PARENT and construct(original)==candidate,"both complete original parent directions");return original
def generic_parse(candidate):
 parsed=builder().parse_source(candidate);need(parsed["functions"]==FUNCTIONS and builder().LIMITS["parameters"]==16,"whole original parser and original arity")
 sigs=signatures(parsed["definitions"]);[alpha().audit(body,sigs,True)for body in parsed["definitions"].values()];return parsed
def verify_derivations(watched):
 parent_row=json.loads(read(HERE/"source-origin.json"))["original_parent"];parent=read(Path(parent_row["path"]),PARENT);watched[Path(parent_row["path"])]=parent
 names=(("marker-entire-function-derivation.json","scalar_previous_incoming_mark_preserve_targets","changes/scalar_previous_incoming_mark_preserve_targets.hepta"),("forward-complete-derivation.json","native_f32_expm1","helpers/native_f32_negative_preserve.hepta"),("gradient-layout-complete-derivation.json","native_expm1_incoming_layout","helpers/native_negative_incoming_layout.hepta"),("incoming-dispatch-complete-derivation.json","to_original_incoming_describe","changes/to_original_incoming_describe.hepta"))
 for filename,old_name,new_name in names:
  record=read(HERE/filename);d=json.loads(record);actual=read(HERE/new_name);restored=actual
  for edit in reversed(d["edits"]):restored=once(restored,edit["after"].encode(),edit["before"].encode())
  need(restored==bodies(parent)[old_name],"entire original full-function inverse "+filename)
  watched[HERE/filename]=record;watched[HERE/new_name]=actual
 return True
def verify_framework(watched):
 doc=json.loads(watched[HERE/"framework-derivation.json"])
 need(doc["schema"]=="heptatorch.negative-f32.framework-complete-inverse.v1"and doc["full_original_files_restored"]is True and doc["all_original_budgets_and_compiler_limits_unchanged"]is True,"complete original execution framework")
 rows=doc["records"];need(len(rows)==3 and {row["file"]for row in rows}==set(FRAMEWORK_PINS),"exact full framework roles")
 for row in rows:
  name=row["file"];original=watched[HERE/"framework-origin"/name];actual=watched[HERE/name]
  need(row["original_path"]==str(RUNTIME/PARENT_DIRECTORY/name)and row["original_sha256"]==FRAMEWORK_PINS[name]==sha(original)and sha(actual)==row["derived_sha256"],"full framework original and derived hashes")
  restored=actual
  for edit in reversed(row["edits"]):
   before=edit["before"].encode();after=edit["after"].encode();count=edit["count"]
   need(type(count)is int and count>0 and before and after and before!=after and restored.count(after)==count,"exact framework reverse edit")
   restored=restored.replace(after,before)
  need(restored==original,"whole original framework file byte inverse")
 return True
def expected_contract():
 roles=json.loads(read(HERE/"source-roles.json"));need(roles==dict(schema="heptatorch.negative-f32.local-roles.v1",files=list(LOCAL)),"complete explicit local roles")
 return dict(schema="heptatorch.negative-f32-preserve-format.source-contract.v1",parent_directory=PARENT_DIRECTORY,parent_source_sha256=PARENT,parent_project_sha256=PARENT_PROJECT,parent_contract_sha256=PARENT_CONTRACT,source_sha256=SOURCE,candidate_source_sha256=SOURCE,functions=FUNCTIONS,candidate_functions=FUNCTIONS,changed_functions=list(CHANGED),added_functions=list(ADDED),unchanged_original_functions=1214,local_inputs={n:sha(read(HERE/n))for n in LOCAL},ordinary_wire=3,existing_selector=6,existing_graph=6,F32_only=True,non_F32_dispatch_body_unchanged=True,backward_word_body_unchanged=True,old_graph82_graph83_marker_membership_unchanged=True,original_parser_parameter_limit=16,complete_parent_byte_inverse=True,native_execution_performed=False,native_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def contract():
 need(sys.version_info[:2]==(3,12)and not sys.flags.optimize and __debug__,"unoptimized CPython3.12")
 actual=json.loads(read(HERE/"source-contract.json"));need(actual==expected_contract(),"entire source contract");return actual
def source_sha256():return contract()["source_sha256"]
def local_inputs():
 expected=contract();watched={HERE/n:read(HERE/n,pin)for n,pin in expected["local_inputs"].items()};watched[HERE/"source-contract.json"]=read(HERE/"source-contract.json")
 for filename in("source-origin.json","reference-origin.json"):
  origin=json.loads(read(HERE/filename))
  for row in origin["complete_inputs"]:
   path=Path(row["path"]);raw=read(path,row["sha256"]);need(len(raw)==row["bytes"],"whole origin byte count");watched[path]=raw
 verify_derivations(watched);verify_framework(watched);return watched
def verify_inputs(repository=ROOT):
 need(repository==ROOT,"one actual source repository");watched=dict(base().verify_inputs(repository))
 for path,raw in local_inputs().items():need(path not in watched or watched[path]==raw,"one complete identity");watched[path]=raw
 return watched
def verify_parent(parent,candidate):
 need(sha(parent)==PARENT and sha(candidate)==SOURCE,"complete original and candidate hashes")
 need(construct(parent)==candidate and recover_parent(candidate)==parent,"complete source directions")
 old=bodies(parent);actual=bodies(candidate);need(set(actual)==set(old)|set(ADDED)and{n for n in old if old[n]!=actual[n]}==set(CHANGED),"all and only declared whole functions")
 for name in set(old)-set(CHANGED):need(actual[name]==old[name],"every other full original body")
 parsed=generic_parse(candidate)
 return dict(status="PASS_SOURCE_ONLY",source_sha256=SOURCE,parent_source_sha256=PARENT,functions=FUNCTIONS,blocks=parsed["blocks"],changed_functions=list(CHANGED),added_functions=list(ADDED),unchanged_original_functions=1214,complete_parent_byte_inverse=True,original_parser_parameter_limit=16,native_execution_performed=False,native_qualification_transferred=False)
def apply_extension(parent):return construct(parent)
def project(fixed858):return construct(base().project(fixed858))
def verify_complete(fixed858,candidate):
 parent=recover_parent(candidate);inherited=base().verify_complete(fixed858,parent);need(inherited["complete_source_inverse_chain_verified"]and inherited["source_sha256"]==PARENT,"entire inherited source chain")
 proof=verify_parent(parent,candidate);proof.update(parent_source_proof=inherited,complete_source_inverse_chain_verified=True);return proof
def verify_source(candidate,bind):
 watched=local_inputs()
 for path,raw in watched.items():need(bind(path,sha(raw))==raw,"all complete local and original inputs bound")
 parent=recover_parent(candidate);original,inherited=base().verify_source(parent,bind)
 need(type(original)is bytes and sha(original)=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"and type(inherited)is dict and inherited["whole_actual_to_original800_source_chain_verified"]is True and inherited["source_sha256"]==PARENT and inherited["native_qualification_transferred"]is False,"entire actual parent and canonical800 source with no qualification transfer")
 for path,raw in watched.items():need(read(path)==bind(path,sha(raw))==raw,"all complete local inputs unchanged")
 proof=verify_parent(parent,candidate);proof.update(parent_source_proof=inherited,whole_actual_to_original800_source_chain_verified=True,canonical800_source_sha256=sha(original));return original,proof
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--parent-source",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 parent=read(a.parent_source.resolve(strict=True),PARENT);candidate=construct(parent);proof=verify_parent(parent,candidate)
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(candidate);(a.output/"report.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n");print(json.dumps(proof),flush=True)
if __name__=="__main__":main()
