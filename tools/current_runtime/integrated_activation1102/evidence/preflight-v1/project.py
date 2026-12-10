#!/usr/bin/env python3
"""Compose the complete frozen PReLU layer onto actual1083; preserve both full source ancestries."""
import argparse,hashlib,importlib.util,json,re,stat,subprocess,sys
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
PARENT="c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214"
BASE_PROJECT="427f2fe3d7ba54054a7f494e8fb1771efc460dd844edeab064b5556e6f7c211d"
BASE_CONTRACT="611532efcd68f27a6234f69ff36cc9896f54b3e911293bbeb57acb6c233c469b"
PARENT_DIRECTORY="integrated_activation1083"
PARENT_BUILD="8ac573f090aa3ff9affbe7993746ca2b8e5b7bd43fd5ddb5ac4f4830e4ce0741"
COMMON1063="272307f55c8176591fa72ab28c6281107c499c5f9272d905faa454c319b30a14"
PRELU_PROJECT="f96b924257c4b8fd6d93958138330874b0dc7c8d7588a4ccd03bff8d580f3419"
PRELU_CONTRACT="6b5c39592db95d271687f9d66faeaff08f0e717b38b9de636c873feb1f726d6d"
PRELU_SOURCE="5ad6d4dea63ee9176f7565310bc1e21e673833448510d07842a7b6b094013a67"
FIXED858="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
FUNCTIONS=1102
ADDED=set(["native_f32_prelu","native_f32_prelu_backward","native_f32_prelu_input_gradient_word","native_f32_prelu_weight_gradient_word","native_f32_prelu_word","native_prelu_backward_order","native_prelu_forward_phase","native_prelu_input_gradient_layout","native_prelu_reduce_cascade","native_prelu_reduce_inner","native_prelu_reduce_level_mask","native_prelu_reduce_level_step","native_prelu_reduce_row","native_prelu_reduction_element","native_prelu_weight_gradient","native_prelu_weight_index","native_prelu_weight_stride","prelu_previous_apply_node","prelu_previous_parameterized_unary"])
CHANGED=set(["gradient_direct","native_incoming_mark_merge_preserve_targets","native_parameterized_elu_unary","partial_apply_node","record_body","to_original_incoming_describe"])
WIRE=65556
GRAPH=77
LOCAL=("project.py","source_controls.py","seal.py","build_pair.py","build-driver-derivation.json")
BUILD_REPLACEMENTS=[
 ["integrated_activation1083_cold_projection","integrated_activation1102_cold_projection"],
 ["integrated_activation1083_original_build_admission","integrated_activation1102_original_build_admission"],
 ["heptatorch.integrated-activation1083.two-cold.v1","heptatorch.integrated-activation1102.two-cold.v1"]]
ENVELOPE=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
_MODULES={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError(message)
def read(path,expected=None):
 path=Path(path);before=path.lstat()
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode) and before.st_nlink==1,"canonical single-link full input")
 raw=path.read_bytes();after=path.lstat()
 key=lambda row:(row.st_dev,row.st_ino,row.st_mode,row.st_size,row.st_mtime_ns,row.st_ctime_ns)
 need(key(before)==key(after) and (expected is None or sha(raw)==expected),"entire stable source SHA256: "+str(path))
 return raw
def module(path,pin,name):
 raw=read(path,pin);key=(str(path),pin,name)
 if key in _MODULES:return _MODULES[key]
 spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec)
 sys.modules[name]=value;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
 _MODULES[key]=value;return value
def replace(raw,before,after):
 need(before and before!=after and raw.count(before)==1,"one complete declared source site")
 return raw.replace(before,after,1)
def bodies(raw,aggregate=True):
 matches=list(re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)[(]",raw))
 need(matches and raw[:matches[0].start()]==(ENVELOPE if aggregate else b""),"complete source envelope")
 result={}
 for i,m in enumerate(matches):
  name=m[1].decode();body=raw[m.start():matches[i+1].start() if i+1<len(matches) else len(raw)]
  need(name not in result and body.endswith(b"end\n"),"one complete native body")
  result[name]=body
 return result
def calls(raw):return set(x.decode() for x in re.findall(rb'["]function["]:["]([^"]+)["]',raw))
def base():
 directory=RUNTIME/PARENT_DIRECTORY;read(directory/"source-contract.json",BASE_CONTRACT)
 return module(directory/"project.py",BASE_PROJECT,"actual1102_frozen1083_parent")
def prelu_component():
 directory=RUNTIME/"prelu_f32";read(directory/"source-contract.json",PRELU_CONTRACT)
 value=module(directory/"project.py",PRELU_PROJECT,"actual1102_frozen_prelu")
 need(value.PARENT==COMMON1063 and value.FUNCTIONS==1082 and value.WIRE==WIRE and value.GRAPH==GRAPH,
      "complete independently sealed PReLU source domain")
 return value
def component(kind):return prelu_component() if kind=="prelu" else base().component(kind)
def parent_module():return base()
def mish_component():return base().mish_component()
def function_count():return FUNCTIONS
def functions(raw):return bodies(raw)
def source_sha256():return contract()["candidate_source_sha256"]
def declared_sets():
 p=prelu_component()
 need(p.ADDED==ADDED and p.CHANGED==CHANGED and len(ADDED)==19 and len(CHANGED)==6 and not p.HOOKS,"all original PReLU additions and hooks")
 return p.CHANGED,p.ADDED
def integration_hooks():
 p=prelu_component();result=[]
 for name,before,after in p.EXTRA_HOOKS:
  original_before,original_after=before,after
  if name=="record_body" and b"v378:u64" in before:
   before=replace(before,b"select(mish_or_previous,",b"select(selu_or_previous,")
   after=replace(after,b"bool.or(mish_or_previous,prelu_selected)",b"bool.or(selu_or_previous,prelu_selected)")
  elif name=="gradient_direct":
   before=replace(before,b"bool.or(v11,mish_or_previous)",b"bool.or(v11,selu_or_previous)")
   after=replace(after,b"bool.or(mish_or_previous,prelu_selected)",b"bool.or(selu_or_previous,prelu_selected)")
  result.append((name,before,after,original_before,original_after))
 need(len(result)==5,"all five complete original PReLU integration sites")
 return result
def standalone(parent):
 need(sha(parent)==PARENT,"entire actual1083 source")
 original=base().recover_parent(parent);need(sha(original)==COMMON1063,"same complete original1063 ancestor")
 p=prelu_component();source=p.apply_extension(original)
 need(sha(source)==PRELU_SOURCE and p.recover_parent(source)==original,
      "entire independently sealed PReLU forward and inverse")
 return original,source
def append_layer(parent):
 p=prelu_component();old=bodies(parent);changes={}
 for name,alias in p.RENAMED.items():
  need(alias not in old,"unused PReLU dispatch alias")
  changes[name]=replace(old[name],("fn "+name+"(").encode(),("fn "+alias+"(").encode())
 for name,before,after,_,_ in integration_hooks():
  changes[name]=replace(changes.get(name,old[name]),before,after)
 source=parent
 for name,body in changes.items():source=replace(source,old[name],body)
 return source+p.kernel_bytes()
def strip_layer(candidate):
 p=prelu_component();kernels=p.kernel_bytes()
 need(candidate.endswith(kernels),"all original PReLU kernels in complete byte order")
 source=candidate[:-len(kernels)]
 for name,alias in p.RENAMED.items():
  body=bodies(source)[alias]
  source=replace(source,body,replace(body,("fn "+alias+"(").encode(),("fn "+name+"(").encode()))
 for name,before,after,_,_ in reversed(integration_hooks()):
  body=bodies(source)[name];source=replace(source,body,replace(body,after,before))
 return source

def construct(parent,kernels=None):
 need(sha(parent)==PARENT,"whole frozen actual1083 parent")
 p=prelu_component();original,independent=standalone(parent);old=bodies(parent)
 changed,added=declared_sets()
 need(len(old)==1083 and not added&old.keys(),"all1083 parent functions and disjoint native names")
 need(b'{"value":65556}' not in parent and b"prelu_graph" not in parent,"unused native PReLU selector and graph symbol")
 actual_kernels=p.kernel_bytes()
 if kernels is not None:need(kernels==actual_kernels,"all frozen PReLU kernel bytes")
 candidate=append_layer(parent);rows=bodies(candidate);independent_rows=bodies(independent)
 need(len(rows)==FUNCTIONS and rows.keys()==old.keys()|added and
      {name for name in old if old[name]!=rows[name]}==changed,"all1102 functions and exact six changed integration bodies")
 for name in added-set(p.RENAMED.values()):
  need(rows[name]==independent_rows[name],"whole numerical, layout and reduction helper unchanged: "+name)
 for name,alias in p.RENAMED.items():
  need(rows[alias]==replace(old[name],("fn "+name+"(").encode(),("fn "+alias+"(").encode()),
       "entire actual1083 previous dispatch preserved")
 need(strip_layer(candidate)==parent,"complete actual1083 byte inverse")
 need(calls(candidate)-rows.keys()==calls(parent)-old.keys() and
      all(calls(rows[name])<=rows.keys() for name in added),"old external call domain and all new native calls")
 return candidate
def recover_parent(candidate):
 parent=strip_layer(candidate)
 need(sha(parent)==PARENT and construct(parent)==candidate,
      "whole actual1083 byte inverse and independent forward reconstruction")
 return parent
def contract():
 need(__debug__ and not sys.flags.optimize and sys.version_info[:2]==(3,12),"fixed unoptimized CPython3.12")
 value=json.loads(read(HERE/"source-contract.json"));changed,added=declared_sets()
 need(value["schema"]=="heptatorch.integrated-activation1102.source-contract.v1" and
      value["parent_source_sha256"]==PARENT and value["parent_functions"]==1083 and
      value["candidate_functions"]==value["functions"]==FUNCTIONS and
      value["candidate_source_sha256"]==value["source_sha256"] and
      value["parent_project_sha256"]==BASE_PROJECT and value["parent_contract_sha256"]==BASE_CONTRACT and
      value["component"]==dict(directory="prelu_f32",project_sha256=PRELU_PROJECT,
       contract_sha256=PRELU_CONTRACT,source_sha256=PRELU_SOURCE,functions=1082,parent_source_sha256=COMMON1063) and
      value["operation"]==dict(command=3,wire=WIRE,graph=GRAPH) and
      value["changed_functions"]==sorted(changed) and value["added_functions"]==sorted(added) and
      set(value["local_inputs"])==set(LOCAL),"complete current1102 source contract")
 return value
def verify_build_driver(watched):
 path=RUNTIME/PARENT_DIRECTORY/"build_pair.py";original=read(path,PARENT_BUILD);watched[path]=original
 actual=watched[HERE/"build_pair.py"];record=json.loads(watched[HERE/"build-driver-derivation.json"])
 expected=original
 for before,after in BUILD_REPLACEMENTS:expected=replace(expected,before.encode(),after.encode())
 need(expected==actual and record["original_sha256"]==sha(original) and
      record["derived_sha256"]==sha(actual) and
      record["replacements"]==[dict(before=x,after=y) for x,y in BUILD_REPLACEMENTS],
      "entire original1083 cold driver except three identity labels")
 inverse=actual
 for before,after in reversed(BUILD_REPLACEMENTS):inverse=replace(inverse,after.encode(),before.encode())
 need(inverse==original,"complete cold driver byte inverse")
def verify_inputs(repository=ROOT):
 need(repository==ROOT,"one actual source repository");value=contract();watched={}
 for m in (base(),prelu_component()):
  for path,raw in m.verify_inputs().items():
   need(path not in watched or watched[path]==raw,"one complete physical source identity across both ancestors")
   watched[path]=raw
 for directory,project_pin,contract_pin in ((PARENT_DIRECTORY,BASE_PROJECT,BASE_CONTRACT),("prelu_f32",PRELU_PROJECT,PRELU_CONTRACT)):
  for name,pin in (("project.py",project_pin),("source-contract.json",contract_pin)):
   path=RUNTIME/directory/name;raw=read(path,pin)
   need(path not in watched or watched[path]==raw,"exact frozen component source inputs")
   watched[path]=raw
 for name,pin in value["local_inputs"].items():
  relative=PurePosixPath(name)
  need(str(relative)==name and not relative.is_absolute() and not {"",".",".."}&set(relative.parts) and
       "\\" not in name,"canonical local source role")
  path=HERE/name;watched[path]=read(path,pin)
 watched[HERE/"source-contract.json"]=read(HERE/"source-contract.json")
 verify_build_driver(watched);return watched
def apply_extension(parent):
 source=construct(parent);need(sha(source)==contract()["candidate_source_sha256"],"complete sealed actual1102 source")
 return source
def verify_parent(parent,candidate):
 need(apply_extension(parent)==candidate and recover_parent(candidate)==parent,"complete actual forward and inverse")
 old,rows=bodies(parent),bodies(candidate);changed,added=declared_sets()
 original,independent=standalone(parent)
 return dict(schema="heptatorch.integrated-activation1102.source-proof.v1",status="PASS_SOURCE_ONLY",
  source_sha256=sha(candidate),functions=FUNCTIONS,parent_source_sha256=PARENT,parent_functions=1083,
  parent_project_sha256=BASE_PROJECT,parent_contract_sha256=BASE_CONTRACT,
  changed_functions=sorted(changed),added_functions=sorted(added),
  original_functions_unchanged=sum(old[name]==rows[name] for name in old),
  changed_original_function_sha256={name:sha(old[name]) for name in sorted(changed)},
  complete_parent_byte_inverse=True,complete_previous_dispatch_bodies_preserved=True,
  independent_prelu_source_sha256=sha(independent),independent_prelu_functions=1082,
  common_original1063_sha256=sha(original),complete_independent_prelu_byte_inverse=True,
  all_original_prelu_numeric_layout_reduction_bodies_byte_identical=True,
  actual_composed_membership_prefix_preserved=True,operation=dict(command=3,wire=WIRE,graph=GRAPH),
  source_contract_sha256=sha(read(HERE/"source-contract.json")),
  native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def project(fixed858):
 need(sha(fixed858)==FIXED858,"entire fixed858 source")
 return apply_extension(base().project(fixed858))
def verify_complete(fixed858,candidate):
 parent=recover_parent(candidate);inherited=base().verify_complete(fixed858,parent)
 need(inherited["complete_source_inverse_chain_verified"],"whole inherited fixed858 to1083 ancestry")
 proof=verify_parent(parent,candidate)
 proof.update(inherited1083_source_proof=inherited,complete_source_inverse_chain_verified=True)
 return proof
def verify_source(candidate,bind):
 watched=verify_inputs()
 for path,raw in watched.items():need(bind(path,sha(raw))==raw,"all complete actual source files physically bound")
 parent=recover_parent(candidate);proof=verify_parent(parent,candidate)
 original,inherited=base().verify_source(parent,bind)
 need(inherited["whole_actual_to_original800_source_chain_verified"] and inherited["source_sha256"]==PARENT,
      "entire actual1083 to original800 source chain")
 for path,raw in watched.items():need(read(path)==bind(path,sha(raw))==raw,"all actual source files unchanged")
 proof.update(inherited1083_source_proof=inherited,whole_actual_to_original800_source_chain_verified=True,
  canonical800_source_sha256=sha(original),historical_native_PASS_transferred=False)
 return original,proof
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 for name in ("parent-source","fixed858-source","output"):parser.add_argument("--"+name,type=Path,required=True)
 args=parser.parse_args();watched=verify_inputs()
 parent=read(args.parent_source.resolve(strict=True),PARENT);fixed=read(args.fixed858_source.resolve(strict=True),FIXED858)
 candidate=apply_extension(parent);proof=verify_complete(fixed,candidate);args.output.mkdir(parents=True,exist_ok=False)
 (args.output/"aggregate.hepta").write_bytes(candidate)
 (args.output/"projection.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
 subprocess.run([sys.executable,"-I","-S","-B",str(RUNTIME/"partition.py"),"--runtime",str(args.output/"aggregate.hepta"),
  "--name","integrated-activation1102","--prefix","activation1102","--output",str(args.output/"source")],check=True)
 need(all(read(path)==raw for path,raw in watched.items()),"all complete projection inputs unchanged")
 print(json.dumps(dict(status=proof["status"],source_sha256=sha(candidate),functions=FUNCTIONS)),flush=True)
if __name__=="__main__":main()
