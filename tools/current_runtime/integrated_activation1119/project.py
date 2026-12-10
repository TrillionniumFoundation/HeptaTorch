#!/usr/bin/env python3
"""Compose the complete frozen NanToNum layer onto the ABI-corrected actual1102; preserve both full source ancestries."""
import argparse,hashlib,importlib.util,json,re,stat,subprocess,sys
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
PARENT="a1da44ca7c645e50781f2424eb5bda6edd220d931bac95701ef69635f5d3b4fb"
BASE_PROJECT="609180441d2668ff8ab9a13eefc5ba33b5c158568eed2effab5246d36f6ab91f"
BASE_CONTRACT="11b582cc56a3d34b357bccce9f658e14d74a4f9be438ba89503529d4bc13cd18"
PARENT_DIRECTORY="integrated_activation1102_abi"
BUILD_ORIGIN_DIRECTORY="integrated_activation1102"
PARENT_BUILD="4463c37fc37a62310f960254d4295d1c02210de20d405e961ea29d51a7ab6498"
PREFLIGHT_ORIGIN="6c9e07f1cbf3b694d3539cec2d2fa645fe5a0a623ef671d9f86bc9392a68396e"
BUILDER="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
PARTITION="72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4"
COMMON1063="272307f55c8176591fa72ab28c6281107c499c5f9272d905faa454c319b30a14"
NAN_PROJECT="bef5cd73d37a8c78060371186dcb70fbcc458a21ca13c8ad62599ab0dd9f07a2"
NAN_CONTRACT="83c1ebd8e8d01f1b308472a1716c45c059b0b637f50839f88aaec320d058c796"
NAN_SOURCE="7679d46f8e0cd6816ac9d13db76b6fa7e7f7a8f5e3f5ffe47e5fc9e1da02a7dc"
FIXED858="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
FUNCTIONS=1119
ADDED=set(["nan_to_num_previous_apply_node","nan_to_num_previous_parameterized_unary","native_f32_nan_to_num","native_f32_nan_to_num_backward","native_f32_nan_to_num_gradient_word","native_f32_nan_to_num_word","native_nan_to_num_c_order","native_nan_to_num_gradient_axis_order","native_nan_to_num_gradient_compare_axes","native_nan_to_num_incoming_layout","native_nan_to_num_intermediate_contiguous","native_nan_to_num_mask_contiguous","native_nan_to_num_mask_initial_stride","native_nan_to_num_mask_stride","native_nan_to_num_operand_stride","native_nan_to_num_order_stride","native_nan_to_num_parameter"])
CHANGED=set(["gradient_direct","native_incoming_mark_merge_preserve_targets","native_parameterized_elu_unary","partial_apply_node","record_body","to_original_incoming_describe"])
WIRE=65557
GRAPH=78
LOCAL=("project.py","source_controls.py","seal.py","build_pair.py","build-driver-derivation.json","preflight.py","preflight-driver-derivation.json")
BUILD_REPLACEMENTS=json.loads("[[\"integrated_activation1102_cold_projection\",\"integrated_activation1119_cold_projection\"],[\"integrated_activation1102_original_build_admission\",\"integrated_activation1119_original_build_admission\"],[\"heptatorch.integrated-activation1102.two-cold.v1\",\"heptatorch.integrated-activation1119.two-cold.v1\"],[\"        core=[sys.executable,\\\"-I\\\",\\\"-S\\\",\\\"-B\\\"]\\n\",\"        core=[sys.executable,\\\"-I\\\",\\\"-S\\\",\\\"-B\\\"]\\n        preflight_source=p.apply_extension(p.read(args.parent_source,p.PARENT))\\n        p.generic_parse(preflight_source)\\n        preflight_path=args.output/\\\"preflight-aggregate.hepta\\\"\\n        preflight_path.write_bytes(preflight_source)\\n        stage(\\\"frozen-parser-and-partition\\\",[*core,HERE/\\\"preflight.py\\\",\\\"--source\\\",preflight_path,\\n            \\\"--expected-source-sha256\\\",p.sha(preflight_source),\\\"--output\\\",args.output/\\\"generic-preflight\\\"],600)\\n\"]]")
PREFLIGHT_REPLACEMENTS=json.loads("[[\"\\\"integrated-activation1102-abi\\\"\",\"\\\"integrated-activation1119\\\"\"],[\"\\\"activation1102abi\\\"\",\"\\\"activation1119\\\"\"],[\"partition[\\\"functions\\\"]==parsed[\\\"functions\\\"]==1102\",\"partition[\\\"functions\\\"]==parsed[\\\"functions\\\"]==1119\"]]")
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
 return module(directory/"project.py",BASE_PROJECT,"actual1119_frozen1102abi_parent")
def nan_component():
 directory=RUNTIME/"nan_to_num_f32_v4";read(directory/"source-contract.json",NAN_CONTRACT)
 value=module(directory/"project.py",NAN_PROJECT,"actual1119_frozen_nan_to_num")
 need(value.PARENT==COMMON1063 and value.FUNCTIONS==1080 and value.WIRE==WIRE and value.GRAPH==GRAPH,
      "complete independently sealed NanToNum source domain")
 return value
def component(kind):return nan_component() if kind=="nan_to_num" else base().component(kind)
def prelu_component():return base().prelu_component()
def parent_module():return base()
def mish_component():return base().mish_component()
def function_count():return FUNCTIONS
def functions(raw):return bodies(raw)
def source_sha256():return contract()["candidate_source_sha256"]
def declared_sets():
 p=nan_component()
 need(p.ADDED==ADDED and p.CHANGED==CHANGED and len(ADDED)==17 and len(CHANGED)==6 and not p.HOOKS,"all original NanToNum additions and hooks")
 return p.CHANGED,p.ADDED

def integration_hooks():
 p=nan_component();result=[]
 for name,before,after in p.EXTRA_HOOKS:
  original_before,original_after=before,after
  if name=="record_body":
   before=replace(before,b"select(mish_or_previous,",b"select(prelu_save_input,")
   after=replace(after,b"bool.or(mish_or_previous,nan_to_num_selected)",b"bool.or(prelu_save_input,nan_to_num_selected)")
  elif name=="gradient_direct":
   before=replace(before,b"bool.or(v11,mish_or_previous)",b"bool.or(v11,prelu_or_previous)")
   after=replace(after,b"bool.or(mish_or_previous,nan_to_num_selected)",b"bool.or(prelu_or_previous,nan_to_num_selected)")
  elif name=="to_original_incoming_describe":
   before=b"  branch prelu_selected prelu_layout(v0,v1,v3,v6) prelu_previous(v0,v1,v2,v3,v6,v8,v11,v33,f32_mul_selected)\n"
   after=b'  nan_to_num_graph:u64 = const() {"value":78}\n  nan_to_num_selected:bool = compare.eq(v11,nan_to_num_graph)\n  branch nan_to_num_selected nan_to_num_layout(v0,v1) nan_to_num_previous(v0,v1,v2,v3,v6,v8,v11,v33,prelu_selected,f32_mul_selected)\nblock nan_to_num_previous(ns:mutbuf,ny:u64,nt:u64,ne:u64,nz:u64,nd:u64,no:u64,nr:bool,np:bool,nm:bool)\n  branch np prelu_layout(ns,ny,ne,nz) prelu_previous(ns,ny,nt,ne,nz,nd,no,nr,nm)\nblock nan_to_num_layout(ls:mutbuf,ly:u64)\n  destination:u64 = const() {"value":3856}\n  result:u64 = call(ls,ly,destination) {"function":"native_nan_to_num_incoming_layout"}\n  ret(result)\n'
  elif name=="native_incoming_mark_merge_preserve_targets":
   before=b"  mul_preserve:bool = bool.or(previous_mul_preserve,prelu_preserve)\n"
   after=replace(after,b"  previous_mul_preserve:bool = compare.ne(select_other,zero_select)\n",
    b"  nan_to_num_previous_preserve:bool = bool.or(previous_mul_preserve,prelu_preserve)\n")
   after=replace(after,b"bool.or(previous_mul_preserve,nan_to_num_preserve)",b"bool.or(nan_to_num_previous_preserve,nan_to_num_preserve)")
  else:raise ValueError("all four declared NanToNum integration hooks")
  result.append((name,before,after,original_before,original_after))
 need(len(result)==4,"all four complete original NanToNum integration sites")
 return result

def common1063(parent):
 need(sha(parent)==PARENT,"entire ABI-corrected actual1102 source")
 abi=base();old1102=abi.recover_parent(parent);module1102=abi.base()
 original1083=module1102.recover_parent(old1102)
 original1063=module1102.base().recover_parent(original1083)
 need(sha(original1063)==COMMON1063,"whole common frozen1063 source recovered through all three exact inverses")
 return original1063
def standalone(parent):
 original=common1063(parent);p=nan_component();source=p.apply_extension(original)
 need(sha(source)==NAN_SOURCE and p.recover_parent(source)==original,"entire independently sealed NanToNum forward and inverse")
 return original,source

def append_layer(parent):
 p=nan_component();old=bodies(parent);changes={}
 for name,alias in p.RENAMED.items():
  need(alias not in old,"unused NanToNum dispatch alias")
  changes[name]=replace(old[name],("fn "+name+"(").encode(),("fn "+alias+"(").encode())
 for name,before,after,_,_ in integration_hooks():
  changes[name]=replace(changes.get(name,old[name]),before,after)
 source=parent
 for name,body in changes.items():source=replace(source,old[name],body)
 return source+p.kernel_bytes()
def strip_layer(candidate):
 p=nan_component();kernels=p.kernel_bytes()
 need(candidate.endswith(kernels),"all original NanToNum kernels in complete byte order")
 source=candidate[:-len(kernels)]
 for name,alias in p.RENAMED.items():
  body=bodies(source)[alias]
  source=replace(source,body,replace(body,("fn "+alias+"(").encode(),("fn "+name+"(").encode()))
 for name,before,after,_,_ in reversed(integration_hooks()):
  body=bodies(source)[name];source=replace(source,body,replace(body,after,before))
 return source

def construct(parent,kernels=None):
 need(sha(parent)==PARENT,"whole frozen ABI-corrected actual1102 parent")
 p=nan_component();original,independent=standalone(parent);old=bodies(parent)
 changed,added=declared_sets()
 need(len(old)==1102 and not added&old.keys(),"all1102 parent functions and disjoint native names")
 need(b'{"value":65557}' not in parent and b"nan_to_num_graph" not in parent,"unused native NanToNum selector and graph symbol")
 actual_kernels=p.kernel_bytes()
 if kernels is not None:need(kernels==actual_kernels,"all frozen NanToNum kernel bytes")
 candidate=append_layer(parent);rows=bodies(candidate);independent_rows=bodies(independent)
 need(len(rows)==FUNCTIONS and rows.keys()==old.keys()|added and
      {name for name in old if old[name]!=rows[name]}==changed,"all1119 functions and exact six changed integration bodies")
 for name in added-set(p.RENAMED.values()):
  need(rows[name]==independent_rows[name],"whole numerical, layout and reduction helper unchanged: "+name)
 for name,alias in p.RENAMED.items():
  need(rows[alias]==replace(old[name],("fn "+name+"(").encode(),("fn "+alias+"(").encode()),
       "entire actual1102 previous dispatch preserved")
 need(strip_layer(candidate)==parent,"complete ABI-corrected actual1102 byte inverse")
 need(calls(candidate)-rows.keys()==calls(parent)-old.keys() and
      all(calls(rows[name])<=rows.keys() for name in added),"old external call domain and all new native calls")
 return candidate
def recover_parent(candidate):
 parent=strip_layer(candidate)
 need(sha(parent)==PARENT and construct(parent)==candidate,
      "whole ABI-corrected1102 byte inverse and independent forward reconstruction")
 return parent
def contract():
 need(__debug__ and not sys.flags.optimize and sys.version_info[:2]==(3,12),"fixed unoptimized CPython3.12")
 value=json.loads(read(HERE/"source-contract.json"));changed,added=declared_sets()
 need(value["schema"]=="heptatorch.integrated-activation1119.source-contract.v1" and
      value["parent_source_sha256"]==PARENT and value["parent_functions"]==1102 and
      value["candidate_functions"]==value["functions"]==FUNCTIONS and
      value["candidate_source_sha256"]==value["source_sha256"] and
      value["parent_project_sha256"]==BASE_PROJECT and value["parent_contract_sha256"]==BASE_CONTRACT and
      value["component"]==dict(directory="nan_to_num_f32_v4",project_sha256=NAN_PROJECT,
       contract_sha256=NAN_CONTRACT,source_sha256=NAN_SOURCE,functions=1080,parent_source_sha256=COMMON1063) and
      value["operation"]==dict(command=3,wire=WIRE,graph=GRAPH) and
      value["changed_functions"]==sorted(changed) and value["added_functions"]==sorted(added) and
      set(value["local_inputs"])==set(LOCAL),"complete current1119 source contract")
 return value
def verify_driver(watched,origin,pin,target,record_name,replacements):
 original=read(origin,pin);watched[origin]=original;actual=watched[HERE/target]
 record=json.loads(watched[HERE/record_name]);expected=original
 for before,after in replacements:expected=replace(expected,before.encode(),after.encode())
 need(expected==actual and record["original_sha256"]==sha(original) and record["derived_sha256"]==sha(actual)
  and record["replacements"]==[dict(before=a,after=b) for a,b in replacements],"whole original driver with only explicit source binding additions")
 inverse=actual
 for before,after in reversed(replacements):inverse=replace(inverse,after.encode(),before.encode())
 need(inverse==original,"entire original driver recovered byte for byte")
def verify_build_driver(watched):
 verify_driver(watched,RUNTIME/BUILD_ORIGIN_DIRECTORY/"build_pair.py",PARENT_BUILD,
  "build_pair.py","build-driver-derivation.json",BUILD_REPLACEMENTS)
 verify_driver(watched,RUNTIME/PARENT_DIRECTORY/"preflight.py",PREFLIGHT_ORIGIN,
  "preflight.py","preflight-driver-derivation.json",PREFLIGHT_REPLACEMENTS)
 for path,pin in ((RUNTIME/"build.py",BUILDER),(RUNTIME/"partition.py",PARTITION)):
  raw=read(path,pin);need(path not in watched or watched[path]==raw,"unchanged complete original source parser and partition");watched[path]=raw

def verify_inputs(repository=ROOT):
 need(repository==ROOT,"one actual source repository");value=contract();watched={}
 for m in (base(),nan_component()):
  for path,raw in m.verify_inputs().items():
   need(path not in watched or watched[path]==raw,"one complete physical source identity across both ancestors")
   watched[path]=raw
 for directory,project_pin,contract_pin in ((PARENT_DIRECTORY,BASE_PROJECT,BASE_CONTRACT),("nan_to_num_f32_v4",NAN_PROJECT,NAN_CONTRACT)):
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
def generic_parse(candidate):
 build=module(RUNTIME/"build.py",BUILDER,"actual1119_frozen_generic_source_admission")
 read(RUNTIME/"partition.py",PARTITION);parsed=build.parse_source(candidate)
 need(parsed["functions"]==FUNCTIONS and build.LIMITS["parameters"]==16,"complete actual1119 under the unchanged original generic source limits")
 return parsed
def apply_extension(parent):
 source=construct(parent);need(sha(source)==contract()["candidate_source_sha256"],"complete sealed actual1119 source")
 return source
def verify_parent(parent,candidate):
 need(apply_extension(parent)==candidate and recover_parent(candidate)==parent,"complete actual forward and inverse")
 generic_parse(candidate)
 old,rows=bodies(parent),bodies(candidate);changed,added=declared_sets()
 original,independent=standalone(parent)
 return dict(schema="heptatorch.integrated-activation1119.source-proof.v1",status="PASS_SOURCE_ONLY",
  source_sha256=sha(candidate),functions=FUNCTIONS,parent_source_sha256=PARENT,parent_functions=1102,
  parent_project_sha256=BASE_PROJECT,parent_contract_sha256=BASE_CONTRACT,
  changed_functions=sorted(changed),added_functions=sorted(added),
  original_functions_unchanged=sum(old[name]==rows[name] for name in old),
  changed_original_function_sha256={name:sha(old[name]) for name in sorted(changed)},
  complete_parent_byte_inverse=True,complete_previous_dispatch_bodies_preserved=True,
  independent_nan_to_num_source_sha256=sha(independent),independent_nan_to_num_functions=1080,
  common_original1063_sha256=sha(original),complete_independent_nan_to_num_byte_inverse=True,
  all_original_nan_to_num_numeric_layout_bodies_byte_identical=True,
  actual_composed_membership_prefix_preserved=True,operation=dict(command=3,wire=WIRE,graph=GRAPH),
  source_contract_sha256=sha(read(HERE/"source-contract.json")),
  native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def project(fixed858):
 need(sha(fixed858)==FIXED858,"entire fixed858 source")
 return apply_extension(base().project(fixed858))
def verify_complete(fixed858,candidate):
 parent=recover_parent(candidate);inherited=base().verify_complete(fixed858,parent)
 need(inherited["complete_source_inverse_chain_verified"],"whole inherited fixed858 to ABI-corrected1102 ancestry")
 proof=verify_parent(parent,candidate)
 proof.update(inherited1102abi_source_proof=inherited,complete_source_inverse_chain_verified=True)
 return proof
def verify_source(candidate,bind):
 watched=verify_inputs()
 for path,raw in watched.items():need(bind(path,sha(raw))==raw,"all complete actual source files physically bound")
 parent=recover_parent(candidate);proof=verify_parent(parent,candidate)
 original,inherited=base().verify_source(parent,bind)
 need(inherited["whole_actual_to_original800_source_chain_verified"] and inherited["source_sha256"]==PARENT,
      "entire ABI-corrected1102 to original800 source chain")
 for path,raw in watched.items():need(read(path)==bind(path,sha(raw))==raw,"all actual source files unchanged")
 proof.update(inherited1102abi_source_proof=inherited,whole_actual_to_original800_source_chain_verified=True,
  canonical800_source_sha256=sha(original),historical_native_PASS_transferred=False)
 return original,proof
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 for name in ("parent-source","fixed858-source","output"):parser.add_argument("--"+name,type=Path,required=True)
 args=parser.parse_args();watched=verify_inputs()
 parent=read(args.parent_source.resolve(strict=True),PARENT);fixed=read(args.fixed858_source.resolve(strict=True),FIXED858)
 candidate=apply_extension(parent);generic_parse(candidate);proof=verify_complete(fixed,candidate);args.output.mkdir(parents=True,exist_ok=False)
 (args.output/"aggregate.hepta").write_bytes(candidate)
 (args.output/"projection.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
 subprocess.run([sys.executable,"-I","-S","-B",str(RUNTIME/"partition.py"),"--runtime",str(args.output/"aggregate.hepta"),
  "--name","integrated-activation1119","--prefix","activation1119","--output",str(args.output/"source")],check=True)
 need(all(read(path)==raw for path,raw in watched.items()),"all complete projection inputs unchanged")
 print(json.dumps(dict(status=proof["status"],source_sha256=sha(candidate),functions=FUNCTIONS)),flush=True)
if __name__=="__main__":main()
