#!/usr/bin/env python3
"""Compose complete CELU and GELU on fixed SSA1119 with whole independent inverses."""
import argparse,hashlib,importlib.util,json,re,stat,subprocess,sys
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
PARENT_DIRECTORY="integrated_activation1119_ssa"
PARENT="10b46f82f7a34641d0250c28812f70105190fe30ca95a0b9ab0e25164fd19d71"
BASE_PROJECT="94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53"
BASE_CONTRACT="1010913e2193a082581e4b37dabc08ba0e14af361714bf19b18df7aba0d3282a"
COMMON1083="c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214"
FIXED858="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
BUILDER="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
PARTITION="72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4"
ALPHA="0ca374eb37a893313e7127d73d9934f47ad5e5b9ec648853bd59e1eac147bc80"
COMPILER="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
FUNCTIONS=1154
ORDER=("celu","gelu")
CHANGED={"native_parameterized_elu_unary","partial_apply_node","record_body","gradient_direct","to_original_incoming_describe","scalar_previous_incoming_mark_preserve_targets"}
ENVELOPE=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
_MODULES={}
COMPONENTS=json.loads("{\"celu\":{\"directory\":\"celu_f32\",\"project_sha256\":\"53700d2b961d8ecfcd3e9a1f6fa1c5381963c8d1ca7f2e21516d277a4580bfb0\",\"contract_sha256\":\"afa3814dfda353e1c3fd2036c19f08cca13ed29dbac8bc57f7a2d4ea430b8a9d\",\"source_sha256\":\"d15a2c2f878d01088e3ee7152734e788509390e361527797819d253526d91cfe\",\"functions\":1095,\"wire\":65558,\"graph\":79,\"added_functions\":12},\"gelu\":{\"directory\":\"gelu_f32\",\"project_sha256\":\"8d48baf306ce200b2242a8dd8c16b9e1f1915cc8bf3f292973dbbe0190e4e3ca\",\"contract_sha256\":\"c7390bdb49e39a25c3979fe32d69d65422eceb2efd2ce4e1584c9dbc0bc1f700\",\"source_sha256\":\"5cd5f4b31514b786a8ad1ef92bb0c2eab5eeede167741fb47e375dfe4809b7e0\",\"functions\":1106,\"wire\":65559,\"graph\":80,\"added_functions\":23}}")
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
 path=RUNTIME/PARENT_DIRECTORY;read(path/"source-contract.json",BASE_CONTRACT)
 return module(path/"project.py",BASE_PROJECT,"actual1154_frozen_ssa1119_parent")
def component(kind):
 if kind not in COMPONENTS:return base().component(kind)
 c=COMPONENTS[kind];path=RUNTIME/c["directory"];read(path/"source-contract.json",c["contract_sha256"])
 p=module(path/"project.py",c["project_sha256"],"actual1154_frozen_"+kind)
 need(p.PARENT==COMMON1083 and p.FUNCTIONS==c["functions"] and p.WIRE==c["wire"] and p.GRAPH==c["graph"]
  and len(p.ADDED)==c["added_functions"] and p.CHANGED==CHANGED,"whole independent component domain")
 return p
def alpha():return module(RUNTIME/PARENT_DIRECTORY/"alpha.py",ALPHA,"actual1154_frozen_scope_alpha")
def parent_module():return base()
def prelu_component():return base().prelu_component()
def nan_component():return base().nan_component()
def mish_component():return base().mish_component()
def function_count():return FUNCTIONS
def functions(raw):return bodies(raw)
def added_functions():
 a,b=component("celu").ADDED,component("gelu").ADDED
 need(not a&b and len(a|b)==35,"all35 disjoint complete component additions")
 return a|b
def common1083(parent):
 need(sha(parent)==PARENT,"whole fixed SSA1119 source")
 current=parent;p=base();ancestry=[]
 for level in range(4):
  current=p.recover_parent(current);p=p.base()
  need(sha(current)==p.source_sha256(),"whole fixed intermediate source inverse")
  ancestry.append(sha(current))
 need(sha(current)==COMMON1083,"complete SSA1119-to-common1083 source inverse")
 return current,ancestry
def standalone_components(parent):
 common,chain=common1083(parent);result={}
 for kind in ORDER:
  p=component(kind);raw=p.apply_extension(common)
  need(sha(raw)==COMPONENTS[kind]["source_sha256"] and p.recover_parent(raw)==common,"whole independently sealed component and inverse")
  result[kind]=raw
 return common,result,chain
def integration_hooks(kind):
 p=component(kind);result=[]
 previous={"record_body":b"nan_to_num_save_input","gradient_direct":b"nan_to_num_or_previous",
  "to_original_incoming_describe":b"selu_or_previous"} if kind=="celu" else {n:b"celu_or_previous" for n in ("record_body","gradient_direct","to_original_incoming_describe")}
 for name,before,operation,ending in p.HOOKS:
  original_before,original_after=before,p.addition(operation,ending);after=original_after
  if previous[name]!=b"selu_or_previous":
   before=replace(before,b"selu_or_previous",previous[name])
   after=replace(after,b"bool.or(selu_or_previous,"+kind.encode()+b"_selected)",b"bool.or("+previous[name]+b","+kind.encode()+b"_selected)")
  result.append((name,before,after,original_before,original_after))
 for name,before,after in p.EXTRA_HOOKS:
  original_before,original_after=before,after
  if kind=="gelu":
   if name=="to_original_incoming_describe":
    before=replace(before,b"selu_or_mish_layout",b"celu_or_selu_layout")
    after=replace(after,b"bool.or(selu_or_mish_layout,gelu_layout_selected)",b"bool.or(celu_or_selu_layout,gelu_layout_selected)")
   else:
    before=replace(before,b"selu_preserve_previous,selu_preserve_selected",b"celu_preserve_previous,celu_preserve_selected")
    after=replace(after,b"selu_preserve_previous,selu_preserve_selected",b"celu_preserve_previous,celu_preserve_selected")
  result.append((name,before,after,original_before,original_after))
 need(len(result)==5,"all exact membership/layout/preservation component hooks")
 return result
def append_layer(parent,kind):
 p=component(kind);old=bodies(parent);changes={}
 need(not p.ADDED&old.keys(),"unused native component addition names")
 for name,alias in p.RENAMED.items():changes[name]=replace(old[name],("fn "+name+"(").encode(),("fn "+alias+"(").encode())
 for name,before,after,_,_ in integration_hooks(kind):changes[name]=replace(changes.get(name,old[name]),before,after)
 source=parent
 for name,body in changes.items():source=replace(source,old[name],body)
 return source+p.kernel_bytes()
def strip_layer(candidate,kind):
 p=component(kind);kernels=p.kernel_bytes()
 need(candidate.endswith(kernels),"complete original ordered component kernel suffix")
 source=candidate[:-len(kernels)]
 for name,alias in p.RENAMED.items():
  body=bodies(source)[alias];source=replace(source,body,replace(body,("fn "+alias+"(").encode(),("fn "+name+"(").encode()))
 for name,before,after,_,_ in reversed(integration_hooks(kind)):
  body=bodies(source)[name];source=replace(source,body,replace(body,after,before))
 return source
def normalize_all(raw):
 rows=bodies(raw);sigs=base().signatures(rows,{});a=alpha();changed={};mapping={}
 for name,body in rows.items():
  value,edits=a.normalize(body,sigs);changed[name]=value
  if edits:mapping[name]=dict(original_sha256=sha(body),derived_sha256=sha(value),renames=edits)
 result=ENVELOPE+b"".join(changed.values())
 need(len(changed)==FUNCTIONS,"all1154 exact native functions")
 return result,dict(schema="heptatorch.integrated1154.alpha-inverse.v1",functions=FUNCTIONS,
  raw_source_sha256=sha(raw),candidate_source_sha256=sha(result),alpha_sha256=ALPHA,mappings=mapping,
  all_function_ssa_unique=True,complete_raw_byte_inverse=True)
def restore_normalization(candidate,record):
 rows=bodies(candidate);sigs=base().signatures(rows,{});a=alpha();restored={}
 need(set(record)=={"schema","functions","raw_source_sha256","candidate_source_sha256","alpha_sha256","mappings",
  "all_function_ssa_unique","complete_raw_byte_inverse"},"exact complete alpha inverse object")
 need(record["schema"]=="heptatorch.integrated1154.alpha-inverse.v1" and record["functions"]==FUNCTIONS
  and record["alpha_sha256"]==ALPHA and record["all_function_ssa_unique"] is True and record["complete_raw_byte_inverse"] is True,
  "fixed complete alpha derivation")
 need(set(record["mappings"])<=rows.keys(),"only actual mapped native functions")
 for name,body in rows.items():
  a.audit(body,sigs,True)
  if name in record["mappings"]:
   item=record["mappings"][name]
   need(set(item)=={"original_sha256","derived_sha256","renames"} and sha(body)==item["derived_sha256"],"exact mapped complete function")
   value=a.restore(body,item["renames"],sigs);need(sha(value)==item["original_sha256"],"whole original function inverse")
  else:value=body
  restored[name]=value
 raw=ENVELOPE+b"".join(restored.values());again,computed=normalize_all(raw)
 need(sha(candidate)==record["candidate_source_sha256"] and sha(raw)==record["raw_source_sha256"]
  and again==candidate and computed==record,"entire deterministic normalization forward and inverse")
 return raw
def derive(parent):
 need(sha(parent)==PARENT,"whole frozen SSA1119 parent")
 old=bodies(parent);need(len(old)==1119,"all original1119 functions")
 common,independent,ancestry=standalone_components(parent);stages={};current=parent
 for kind in ORDER:
  p=component(kind);before=bodies(current)
  need(('{"value":'+str(p.WIRE)+'}').encode() not in current and (kind+"_graph").encode() not in current,"unused exact wire and graph symbols")
  next_source=append_layer(current,kind);after=bodies(next_source)
  need(after.keys()==before.keys()|p.ADDED and {n for n in before if before[n]!=after[n]}==CHANGED,
   "all declared component additions and six integration bodies")
  original_rows=bodies(independent[kind])
  for name in p.ADDED-set(p.RENAMED.values()):need(after[name]==original_rows[name],"whole independently sealed numerical helper: "+name)
  for name,alias in p.RENAMED.items():
   need(after[alias]==replace(before[name],("fn "+name+"(").encode(),("fn "+alias+"(").encode()),"entire currently executing predecessor dispatcher")
  need(strip_layer(next_source,kind)==current,"whole immediate composition inverse")
  stages[kind]=dict(before_source_sha256=sha(current),source_sha256=sha(next_source),component_source_sha256=sha(independent[kind]))
  current=next_source
 raw=current;rows=bodies(raw)
 need(len(rows)==FUNCTIONS and rows.keys()==old.keys()|added_functions(),"all1154 complete functions")
 need(calls(raw)-rows.keys()==calls(parent)-old.keys() and all(calls(rows[n])<=rows.keys() for n in added_functions()),
  "unchanged external call domain and all new native targets")
 candidate,normalization=normalize_all(raw)
 need(restore_normalization(candidate,normalization)==raw,"whole combined source alpha inverse")
 restored=strip_layer(strip_layer(raw,"gelu"),"celu");actual=bodies(candidate)
 need(restored==parent and {n for n in old if actual[n]!=old[n]}==CHANGED,"complete SSA1119 parent restored and only six original functions changed")
 return candidate,normalization,dict(common_parent_sha256=sha(common),parent_inverse_chain=ancestry,
  components=stages,raw_composition_sha256=sha(raw),source_sha256=sha(candidate),functions=FUNCTIONS,
  added_functions=sorted(added_functions()),changed_functions=sorted(CHANGED),
  all_component_numerical_bodies_preserved_before_alpha=True,whole_parent_byte_inverse=True,
  complete_both_component_byte_inverses=True)
def normalization_spec():
 return json.loads(read(HERE/"ssa-derivation.json",DERIVATION))
def construct(parent,kernels=None):
 need(kernels is None,"independent frozen component kernels are always bound separately")
 candidate,mapping,proof=derive(parent)
 need(mapping==normalization_spec(),"complete sealed deterministic alpha mapping")
 return candidate
def recover_parent(candidate):
 need(sha(candidate)==SOURCE,"complete sealed1154 candidate identity before independent inverse")
 raw=restore_normalization(candidate,normalization_spec())
 parent=strip_layer(strip_layer(raw,"gelu"),"celu")
 need(sha(parent)==PARENT and construct(parent)==candidate,"whole fixed SSA1119 inverse and independent forward reconstruction")
 return parent
def generic_parse(candidate):
 build=module(RUNTIME/"build.py",BUILDER,"actual1154_frozen_generic_source_admission")
 read(RUNTIME/"partition.py",PARTITION);parsed=build.parse_source(candidate)
 need(parsed["functions"]==FUNCTIONS and build.LIMITS["parameters"]==16,"all1154 under every original generic restriction")
 sigs=base().signatures(parsed["definitions"],{})
 for body in parsed["definitions"].values():alpha().audit(body,sigs,True)
 return parsed


SOURCE="51aca4680290a7ca08c352b1d141bc2d239de06b8f15dccd09c395ee1ad6e7e5"
DERIVATION="f830edd3ebc46d0ac200a9c02024a1bb651cfb58f60deb12b280054642c98f61"
PARENT_BUILD="ab277c62f0b2add7047a9045fe4695cef15bf188151e3c4d6bc3af87216d0221"
PARENT_PREFLIGHT="9060e0ffecab331847bb83a76f1b3c8ed7e833c9dcea081d87f32acf494542d6"
GENERIC_PREFLIGHT="ab9320d6e6a22d94332c1243d06cf6abc40ef172c22a449f4b9257c9dd2c04dd"
LOCAL=("project.py","ssa-derivation.json","component_controls.py","membership_controls.py","source_controls.py","seal.py",
 "generic_preflight.py","preflight.py","build_pair.py","framework-derivation.json")
CONTROL_PINS={"celu":"23989fb66f6f53b73e62a91a637715cb1f9fd3d97d2ea906e000d54c4b2b55fc",
 "gelu":"3020ea6b96f5ebc600186eb2e0b6de3d798d45b6b437ad6629156827fc113dbf"}
def builder():return module(RUNTIME/"build.py",BUILDER,"actual1154_original_generic_builder")
def signatures(rows,watched=None):return base().signatures(rows,watched)
def declared_sets():return CHANGED,added_functions()
def source_sha256():return contract()["source_sha256"]
def expected_contract():
 return dict(schema="heptatorch.integrated-activation1154.source-contract.v1",
  parent_directory=PARENT_DIRECTORY,parent_source_sha256=PARENT,parent_project_sha256=BASE_PROJECT,
  parent_contract_sha256=BASE_CONTRACT,parent_functions=1119,source_sha256=SOURCE,candidate_source_sha256=SOURCE,
  functions=FUNCTIONS,candidate_functions=FUNCTIONS,components=COMPONENTS,component_order=list(ORDER),
  changed_functions=sorted(CHANGED),added_functions=sorted(added_functions()),
  alpha_sha256=ALPHA,ssa_derivation_sha256=DERIVATION,
  original_builder_sha256=BUILDER,original_partition_sha256=PARTITION,
  original_compiler_sha256=COMPILER,original_parameter_limit=16,
  component_source_control_sha256=CONTROL_PINS,
  local_inputs={n:sha(read(HERE/n)) for n in LOCAL},
  native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def contract():
 need(__debug__ and not sys.flags.optimize and sys.version_info[:2]==(3,12),"fixed unoptimized CPython3.12")
 value=json.loads(read(HERE/"source-contract.json"))
 need(json.dumps(value,sort_keys=True,allow_nan=False)==json.dumps(expected_contract(),sort_keys=True,allow_nan=False),
  "whole exact source contract including all fields, components and physical local input bytes")
 return value

FRAMEWORK=json.loads("{\"generic_preflight.py\":{\"origin\":\"integrated_activation1119/preflight.py\",\"sha256\":\"ab9320d6e6a22d94332c1243d06cf6abc40ef172c22a449f4b9257c9dd2c04dd\",\"replacements\":[[\"\\\"integrated-activation1119\\\"\",\"\\\"integrated-activation1154\\\"\"],[\"\\\"activation1119\\\"\",\"\\\"activation1154\\\"\"],[\"partition[\\\"functions\\\"]==parsed[\\\"functions\\\"]==1119\",\"partition[\\\"functions\\\"]==parsed[\\\"functions\\\"]==1154\"]]},\"preflight.py\":{\"origin\":\"integrated_activation1119_ssa/preflight.py\",\"sha256\":\"9060e0ffecab331847bb83a76f1b3c8ed7e833c9dcea081d87f32acf494542d6\",\"replacements\":[[\"\\\"ssa_native_compiler_preflight_project\\\"\",\"\\\"actual1154_native_compiler_preflight_project\\\"\"],[\"original=p.module(p.RUNTIME/p.PARENT_DIRECTORY/\\\"preflight.py\\\",p.PARENT_PREFLIGHT,\\\"unchanged_original1119_preflight\\\")\",\"original=p.module(HERE/\\\"generic_preflight.py\\\",p.sha(p.read(HERE/\\\"generic_preflight.py\\\")),\\\"actual1154_original_generic_preflight\\\")\"],[\"PASS_ALL1119_GLOBAL_SSA_AND_ALL23_NATIVE_COMPILER_PREFLIGHT_ONLY\",\"PASS_ALL1154_GLOBAL_SSA_AND_ALL23_NATIVE_COMPILER_PREFLIGHT_ONLY\"]]},\"build_pair.py\":{\"origin\":\"integrated_activation1119_ssa/build_pair.py\",\"sha256\":\"ab277c62f0b2add7047a9045fe4695cef15bf188151e3c4d6bc3af87216d0221\",\"replacements\":[[\"integrated_activation1119_ssa_cold_projection\",\"integrated_activation1154_cold_projection\"],[\"integrated_activation1119_ssa_original_build_admission\",\"integrated_activation1154_original_build_admission\"],[\"heptatorch.integrated-activation1119-ssa.two-cold.v1\",\"heptatorch.integrated-activation1154.two-cold.v1\"]]}}")

def verify_framework(watched):
 records={}
 for name,spec in FRAMEWORK.items():
  path=RUNTIME/spec["origin"];before=read(path,spec["sha256"]);after=read(HERE/name);expected=before
  for old,new in spec["replacements"]:expected=replace(expected,old.encode(),new.encode())
  need(expected==after,"whole frozen framework with only declared identity changes: "+name)
  inverse=after
  for old,new in reversed(spec["replacements"]):inverse=replace(inverse,new.encode(),old.encode())
  need(inverse==before,"whole original framework inverse: "+name)
  records[name]=dict(origin=spec["origin"],before_sha256=spec["sha256"],after_sha256=sha(after),
   replacements=spec["replacements"],complete_original_inverse=True,numerical_predicates_changed=False)
  watched[path]=before;watched[HERE/name]=after
 expected=dict(schema="heptatorch.integrated1154.framework-inverse.v1",files=records)
 need(json.loads(read(HERE/"framework-derivation.json"))==expected,"all three complete framework inverse records")
 return expected
def verify_inputs(repository=ROOT):
 need(repository==ROOT,"one canonical complete repository");value=contract();watched={}
 def add(path,raw):
  need(path not in watched or watched[path]==raw,"one complete physical input for every source role")
  watched[path]=raw
 for module_value in (base(),component("celu"),component("gelu")):
  for path,raw in module_value.verify_inputs().items():add(path,raw)
 for path,pin in ((RUNTIME/PARENT_DIRECTORY/"project.py",BASE_PROJECT),
 (RUNTIME/PARENT_DIRECTORY/"source-contract.json",BASE_CONTRACT),
 (RUNTIME/PARENT_DIRECTORY/"alpha.py",ALPHA),(RUNTIME/"build.py",BUILDER),(RUNTIME/"partition.py",PARTITION)):
  add(path,read(path,pin))
 for name,pin in value["local_inputs"].items():
  rel=PurePosixPath(name)
  need(str(rel)==name and not rel.is_absolute() and not {"",".",".."}&set(rel.parts) and "\\" not in name,"canonical local source path")
  add(HERE/name,read(HERE/name,pin))
 for kind in ORDER:
  path=component(kind).HERE/"source_controls.py";add(path,read(path,CONTROL_PINS[kind]))
 add(HERE/"source-contract.json",read(HERE/"source-contract.json"))
 signatures({},watched);verify_framework(watched)
 need(sha(watched[HERE/"ssa-derivation.json"])==DERIVATION,"full deterministic normalization record bound")
 return watched
def apply_extension(parent):
 candidate=construct(parent);need(sha(candidate)==source_sha256(),"whole sealed1154 source");return candidate

def verify_parent(parent,candidate):
 need(sha(parent)==PARENT and sha(candidate)==SOURCE,"whole fixed parent and actual1154 source")
 need(apply_extension(parent)==candidate and recover_parent(candidate)==parent,"complete independent forward and inverse")
 parsed=generic_parse(candidate);_,normalization,composition=derive(parent)
 return dict(schema="heptatorch.integrated-activation1154.source-proof.v1",status="PASS_SOURCE_ONLY",
  source_sha256=SOURCE,functions=FUNCTIONS,parent_source_sha256=PARENT,parent_functions=1119,
  parent_project_sha256=BASE_PROJECT,parent_contract_sha256=BASE_CONTRACT,
  components=COMPONENTS,component_order=list(ORDER),component_composition=composition,
  changed_functions=sorted(CHANGED),added_functions=sorted(added_functions()),original_functions_unchanged=1113,
  complete_parent_byte_inverse=True,complete_both_component_byte_inverses=True,
  all_component_numerical_bodies_preserved_before_alpha=True,
  ssa_derivation_sha256=DERIVATION,alpha_sha256=ALPHA,
  additional_alpha_changed_functions=len(normalization["mappings"]),
  all_function_ssa_definitions_unique=True,all_block_parameters_included=True,
  original_same_block_ambiguity_and_cross_block_free_references_rejected=True,
  original_builder_sha256=BUILDER,original_partition_sha256=PARTITION,original_parameter_limit=16,
  complete_original_parser_passed=True,parsed_blocks=parsed["blocks"],parsed_instructions=parsed["instructions"],
  source_contract_sha256=sha(read(HERE/"source-contract.json")),
  native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def project(fixed858):
 need(sha(fixed858)==FIXED858,"entire fixed858 source");return apply_extension(base().project(fixed858))
def verify_complete(fixed858,candidate):
 parent=recover_parent(candidate);inherited=base().verify_complete(fixed858,parent)
 need(inherited["complete_source_inverse_chain_verified"] and inherited["source_sha256"]==PARENT,
  "whole fixed858 to actual SSA1119 source ancestry")
 proof=verify_parent(parent,candidate);proof.update(inherited_ssa1119_source_proof=inherited,
  complete_source_inverse_chain_verified=True);return proof
def verify_source(candidate,bind):
 watched=verify_inputs()
 for path,raw in watched.items():need(bind(path,sha(raw))==raw,"all original and combination source bytes bound")
 parent=recover_parent(candidate);proof=verify_parent(parent,candidate);original,inherited=base().verify_source(parent,bind)
 need(inherited["whole_actual_to_original800_source_chain_verified"] and inherited["source_sha256"]==PARENT,
  "whole SSA1119 to canonical800 complete byte inverse")
 for path,raw in watched.items():need(read(path)==bind(path,sha(raw))==raw,"all complete source inputs unchanged")
 proof.update(inherited_ssa1119_source_proof=inherited,whole_actual_to_original800_source_chain_verified=True,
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
 "--name","integrated-activation1154","--prefix","activation1154","--output",str(args.output/"source")],check=True)
 need(all(read(path)==raw for path,raw in watched.items()),"all original and combined projection inputs unchanged")
 print(json.dumps(dict(status=proof["status"],source_sha256=sha(candidate),functions=FUNCTIONS)),flush=True)
if __name__=="__main__":main()
