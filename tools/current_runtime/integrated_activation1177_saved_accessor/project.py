#!/usr/bin/env python3
"""Bind graph81 Saved publication to the original typed private-alias lifetime."""
import argparse,hashlib,importlib.util,json,re,stat,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
PARENT_DIRECTORY="integrated_activation1177_owned_view"
PARENT="3d93d169de26d3727d8b6477ecb98c516437d0df5d2c59fa26d7f4f24f244861"
PARENT_PROJECT="6c7bd9641810c2bc647323897928267073343c654f2fedc1b553297160d3022b"
PARENT_CONTRACT="5608f4b4a4d3aab5bea28203759783910a09ea68abccc91128281c5a7753fd4a"
SOURCE="f3c9f99f35d3c2d2649e6e8adceb97bf1cc55040760db312730a3f69b59adb31"
FUNCTIONS=1177
FIXED858="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
BUILDER="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
PARTITION="72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4"
COMPILER="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
CHANGED={"view_previous_record","binary_saved_needed","binary_saved_audit"}
ADDED=set()
ORIGINAL={'binary_saved_audit': '3c543b7fe74ea9f205935ecbaf277c814672c865c05de81ad5aea954b48e5d84', 'binary_saved_needed': '814169d282c38bdbc726ce6aada4d53b28a4b627a5b532152016c5c281a0f8d8', 'view_previous_record': '171949fd8a04c394e34820cf5005d2492e034da6a918e7ede3a8bab2bc785c14'}
UNCHANGED={'binary_saved_command': 'e0286f135cc1296bb11a8544fbe9ba8f25bd64002223cec40707c29b55b2a960', 'binary_saved_get': '118874c77e0b6f71474b62421087ad6735fb8370ea5ce3f9b88a589a403053fc', 'binary_saved_base': '4e54d34562763a82428f4825c73b2530cabfba981765fd25fc32a9ace885ef63', 'binary_saved_bind': '1c288fe9605e1b62f012bd7df3fa6d0be609e1e4cc1e35b3f052950d266c29d9', 'binary_saved_retain_one': '4ff4d178f5b4eec9d77a6397f1a51e9b7af1c3caafc5bcc96eba88a0ddea81bb', 'binary_saved_release': '0ca2eef91e545d98db1010779a06075335ecb712beccd55c1073fe359a6f96d2', 'graph_saved_check': '7b1628c3a4f9ed697663f5f3f95af73d239f5619ce82abd3eed81fbd5ddbf2af', 'node_retain': 'f68a352fe796f8790a74e60d9ee95ef23cb235286d6933d4b1ed050d93f73e38', 'node_release': 'e20100692a377aaf90beb95264fcdf1ec6483ed5322562558d9d2013fa9e132e', 'private_tensor': 'e0051951e333bfedf83de696bcfeba4a490aba7955a69b090d81ec1731ff86dd', 'publish_tensor': '70d58608335c6ef51adb51cc3258dd35034ff9aafa036756c4b10297fd1dc227', 'saved_create': 'e8e4894dc542979155e18bbf002015c9c11f5d2baf47a5f7f93ebf086161a3c0', 'saved_release': 'e2be363cfe70e44786855b9cc17d5b79c72a3e626f482490920b51e2f22194df', 'record_body': 'e066db5ee1a0637b8573ee994f6ccca231b87613444bf1453a8ce51d2d3e7c0d', 'native_f32_rrelu': '654e3537876d81ed5a816fff080a3b0b97d30472f2053d20d6822e163ac13a94', 'record': '178aa96aa26e149fbb4b59a46791848c8d53bb53142b2f1b5a3b375c6008a86d', 'dtype_mask_release': 'af2eec93ff20cd184e022c62c706a91362c146c0512bdcb4acec5659a36589e7', 'graph_node_release': '59e9487845836bc1d1e7fafa6e7a1cd673953bc324380c47a9b476509e618bb3', 'dtype_original_graph_node_release': '27e38365f1384ebb3bbcddf337bf6d654644c8cccff0b6eb10561ca5f3641612', 'release_backward_saved': '5c89a13e0e4e529d6ed4fe42396f82c02a86fd959b8193c81fe7259673e2e5b1', 'dtype_original_release_backward_saved': '8ea34bb58272474f8bdfc7e702676c4d760173ef75d3cb2940a54ccf71de5983', 'gradient_detach_inplace': '45548422a7380f8eb77db2dfcce4b5d76dbcff49bab80b66a5d4f49681da6d90', 'view_previous_tensor_row_release': '8538dcca22b4807c2bd70fb4e05081b1546c8611428df00c5ed84f32a53507d6', 'tensor_row_release': 'fd1aa276d8a64c3e1f5fb7cd3ac0b393f23f9b64e86b72b73a16e33d81c8544d', 'to_view_base_release': 'fbd23140651a83926d70872b57a6da558f94d7e79698fd7a4306679441e3f205', 'graph_release_edge': 'a684a9097103e000ccca364dff89f84fda2235ea3b457dbd56372ccfecb74ba4', 'gradient_gc_enqueue': '935ed570a6ca9757d1b0812fc9a78b5f46181c46a4e823b1828892efd302e028', 'entry': '643fea4700382b744091b5fa04b9cef41ae82c562f3bfefa5333b1349646b45b'}
LOCAL=("project.py",*(n+".hepta" for n in sorted(CHANGED)),*("original-"+n+".hepta" for n in sorted(CHANGED)),
 "changes.json","source_controls.py","accessor_model.py","phase_model.py","generic_preflight.py","preflight.py",
 "seal.py","build_pair.py","framework-derivation.json")
ENVELOPE=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
INTERPRETER="6c586a52a5897962bcdc1b8107e04bba3d2977cb4c62f58eb8044b337663a6b9"
_MODULES={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
 if not value:raise ValueError("RReLU Saved accessor source: "+message)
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
 return module(path/"project.py",PARENT_PROJECT,"saved_accessor1177_frozen_complete_owned_view1177")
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
 need(record["schema"]=="heptatorch.saved-accessor1177.complete-source-changes.v1"
  and record["parent_source_sha256"]==PARENT and record["candidate_source_sha256"]==SOURCE
  and record["parent_functions"]==FUNCTIONS and record["candidate_functions"]==FUNCTIONS
  and record["changed_functions"]==sorted(CHANGED) and record["added_functions"]==[],
  "three changed whole functions without additions")
 need(isinstance(record["replacements"],list) and len(record["replacements"])==len(CHANGED)
  and [r["function"] for r in record["replacements"]]==sorted(CHANGED),"exact sorted three replacements")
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
  need(value==after,"whole original body plus exact declared Saved accessor changes")
  value=after
  for edit in reversed(row["edits"]):value=once(value,edit["after"].encode(),edit["before"].encode())
  need(value==before,"complete changed-body inverse")
 return record
def construct(parent):
 need(sha(parent)==PARENT,"complete owned-view1177 parent source")
 old=bodies(parent);need(len(old)==FUNCTIONS and ENVELOPE+b"".join(old.values())==parent,"all original ordered functions")
 record=patches();candidate=parent
 for row in record["replacements"]:
  name=row["function"];before=read(HERE/("original-"+name+".hepta"));after=read(HERE/(name+".hepta"))
  need(old[name]==before,"actual original whole function")
  candidate=once(candidate,before,after)
 actual=bodies(candidate)
 need(len(actual)==FUNCTIONS and list(actual)==list(old)
  and {n for n in old if old[n]!=actual[n]}==CHANGED,"1174 complete predecessor bodies and all function order unchanged")
 need(calls(candidate)-actual.keys()==calls(parent)-old.keys(),"unchanged external ABI domain")
 for name,pin in UNCHANGED.items():need(sha(actual[name])==sha(old[name])==pin,"complete original Saved lifetime or transaction function retained")
 need(sha(candidate)==SOURCE,"entire declared candidate source")
 return candidate
def recover_parent(candidate):
 need(sha(candidate)==SOURCE,"entire candidate SHA before inverse")
 parent=candidate
 for row in reversed(patches()["replacements"]):
  name=row["function"];parent=once(parent,read(HERE/(name+".hepta")),read(HERE/("original-"+name+".hepta")))
 need(sha(parent)==PARENT and construct(parent)==candidate,"entire owned-view1177 recovered and rebuilt")
 return parent
def generic_parse(candidate):
 parsed=builder().parse_source(candidate)
 need(parsed["functions"]==FUNCTIONS and builder().LIMITS["parameters"]==16,"all1177 functions obey original frozen limits")
 sigs=signatures(parsed["definitions"],{})
 for body in parsed["definitions"].values():alpha().audit(body,sigs,True)
 return parsed

def expected_contract():
 record=patches()
 return dict(schema="heptatorch.integrated1177-saved-accessor.source-contract.v1",
  parent_directory=PARENT_DIRECTORY,parent_source_sha256=PARENT,parent_functions=FUNCTIONS,
  parent_project_sha256=PARENT_PROJECT,parent_contract_sha256=PARENT_CONTRACT,
  source_sha256=SOURCE,candidate_source_sha256=SOURCE,functions=FUNCTIONS,candidate_functions=FUNCTIONS,
  changed_functions=sorted(CHANGED),added_functions=[],saved_publication_graphs=[3,4,81],
  rrelu_both_saved_slots_required=True,original_builder_sha256=BUILDER,original_compiler_sha256=COMPILER,
  original_parameter_limit=16,local_inputs={n:sha(read(HERE/n)) for n in LOCAL},source_changes=record,
  unchanged_complete_functions=UNCHANGED,original_storage_version_operations_preserved=True,
  original_private_alias_retain_and_release_preserved=True,original_saved_version_refusal_preserved=True,
  original_invalid_and_freed_saved_refusals_preserved=True,original_entry_transaction_bytes_preserved=True,
  source_model_uses_explicit_synthetic_primitive_boundaries=True,source_model_executes_whole_Owner_allocator=False,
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
 need(set(record)=={"schema","files"} and record["schema"]=="heptatorch.saved-accessor1177.complete-framework-inverse.v1",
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
 need(sha(watched[HERE/"phase_model.py"])==INTERPRETER,"unchanged frozen integer interpreter")
 watched[HERE/"source-contract.json"]=read(HERE/"source-contract.json")
 verify_framework(watched)
 return watched
def apply_extension(parent):
 raw=construct(parent);need(sha(raw)==source_sha256(),"sealed complete repaired source");return raw
def verify_parent(parent,candidate):
 need(construct(parent)==candidate and recover_parent(candidate)==parent,"both complete actual source directions")
 need(sha(candidate)==source_sha256(),"entire bound candidate identity")
 parsed=generic_parse(candidate)
 return dict(schema="heptatorch.saved-accessor1177.complete-source-proof.v1",status="PASS_SOURCE_ONLY",
  source_sha256=sha(candidate),functions=FUNCTIONS,blocks=parsed["blocks"],parent_source_sha256=PARENT,
  parent_functions=FUNCTIONS,original_functions_unchanged=1174,changed_functions=sorted(CHANGED),
  added_functions=[],original_order_preserved=True,complete_parent_byte_inverse=True,
  real_saved_private_alias_binding_for_graph81=True,rrelu_both_saved_slots_required=True,
  original_private_alias_retain_and_release_bytes_unchanged=True,original_saved_version_check_bytes_unchanged=True,
  original_entry_transaction_bytes_unchanged=True,all_original_numeric_and_reduction_body_bytes_unchanged=True,
  all_function_SSA_and_original_ABI_verified=True,native_execution_performed=False,
  numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def project(fixed858):
 need(sha(fixed858)==FIXED858,"complete fixed858 source");return apply_extension(base().project(fixed858))
def verify_complete(fixed858,candidate):
 parent=recover_parent(candidate);inherited=base().verify_complete(fixed858,parent)
 need(inherited["complete_source_inverse_chain_verified"] and inherited["source_sha256"]==PARENT,"complete owned-view1177 source ancestry")
 proof=verify_parent(parent,candidate);proof.update(parent_source_proof=inherited,complete_source_inverse_chain_verified=True)
 return proof
def verify_source(candidate,bind):
 watched=verify_inputs()
 for path,raw in watched.items():need(bind(path,sha(raw))==raw,"complete physical source binding")
 parent=recover_parent(candidate);original,inherited=base().verify_source(parent,bind)
 need(inherited["whole_actual_to_original800_source_chain_verified"] and inherited["source_sha256"]==PARENT,"entire owned-view1177 to original800 inverse")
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
  "--name","integrated-activation1177-saved-accessor","--prefix","activation1177saved","--output",str(args.output/"source")],check=True)
 need(all(read(path)==raw for path,raw in watched.items()),"every complete source input unchanged")
 print(json.dumps(dict(status=proof["status"],source_sha256=sha(candidate),functions=FUNCTIONS)),flush=True)
if __name__=="__main__":main()
