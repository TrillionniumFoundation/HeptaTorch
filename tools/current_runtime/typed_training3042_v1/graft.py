#!/usr/bin/env python3
"""Combine current partial backward with the complete typed matmul implementation."""
import hashlib,importlib.util,json,re,sys
from pathlib import Path
PARENT={"bytes":9709380,"sha256":"e5678a0dce4cf6c7d7db67fc0b369532eab7b779233ff9f4208365e573a540fa"}
BASE2962={"bytes":9680608,"sha256":"4836bfe73403e3cbd3e46d7f0310d54a0ccf8853095d59b5b79a25421d329441"}
CURRENT3033={"bytes":9933377,"sha256":"4d8699975dbb49f11f90109bdba7b9e36b031b49e179dad7809e2dfab36113e7"}
OWNED="tools/current_runtime/f64_input_accumulation2964_v1"
LAYOUT="tools/current_runtime/f64_input_layout2970_v1"
TYPED="tools/current_runtime/typed_training3033_v1"
VERSION="tools/current_runtime/int64_matmul_output_version3033_v1"
FIXED3033={"bytes":9933480,"sha256":"9fe0ded2eb9af34ada4729614f423abca4822fd4e6e6153e2d73af32c0507b31"}
PARTIAL=tuple("f64partial2850_"+n for n in ("retain","check","unary","choose_left","count","inputs","matmul","execute","previous_partial_command"))
FUNCTION=re.compile(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \([^\n]*\n[\s\S]*?^end\n",re.M)
CALL=re.compile(r'call\(([^\n]*)\) \{"function":"([^"]+)"\}')
def need(value,message):
 if not value:raise ValueError(message)
def pin(value):
 if isinstance(value,str):value=value.encode("ascii")
 return dict(bytes=len(value),sha256=hashlib.sha256(value).hexdigest())
def module(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def rename(body,old,new):
 before="fn "+old+"(";after="fn "+new+"("
 need(body.startswith(before) and body.count(before)==1 and after not in body,"complete declaration rename")
 return body.replace(before,after,1)
def generate(parent_raw,repository):
 root=Path(repository).resolve(strict=True);here=Path(__file__).resolve().parent
 need(pin(parent_raw)==PARENT,"complete fixed2971 partial-backward parent")
 lock=json.loads((here/"inputs.json").read_bytes())
 need(lock["schema"]=="heptatorch.typed-training3042.original-inputs.v1","complete input manifest schema")
 original={}
 for name,want in lock["files"].items():
  p=root/name;need(not Path(name).is_absolute() and ".." not in Path(name).parts,"bounded original source input")
  st=p.lstat();need(p.is_file() and not p.is_symlink() and st.st_nlink==1,"ordinary original source")
  raw=p.read_bytes();need(pin(raw)==want,"whole original source: "+name);original[name]=raw
 C=module("training3042_original_typed_composer",root/TYPED/"compose.py")
 O=module("training3042_original_ownership_composer",root/OWNED/"compose.py")
 L=module("training3042_original_layout_composer",root/LAYOUT/"compose.py")
 H=module("training3042_original_half_graft",root/TYPED/"half-graft.py")
 I=module("training3042_original_integer_graft",root/TYPED/"int64/compose.py");B=I.basis()
 V=module("training3042_integer_output_version_graft",root/VERSION/"compose.py")
 checker=module("training3042_original_source_checker",root/TYPED/"basis-source-checker.py")
 for prefix,producer in ((OWNED,O),(LAYOUT,L),(TYPED,C)):
  for name,want in producer.INPUTS.items():need(pin(original[prefix+"/"+name])==want,"entire original composer input "+name)
 parent=parent_raw.decode("ascii");old=C.functions(parent,2971)
 suffix="".join(old[n] for n in PARTIAL);need(parent.endswith(suffix),"entire original partial helper suffix")
 previous=rename(old[PARTIAL[-1]],PARTIAL[-1],"partial_command")
 before=parent[:-len(suffix)]
 need(before.count(old["partial_command"])==1,"single whole partial command")
 base=before.replace(old["partial_command"],previous,1)
 need(pin(base)==BASE2962,"recover every byte of complete fixed2962 before partial extension")
 partial_delta={n:old[n] for n in ("partial_command",*PARTIAL)}

 def derive(text):
  start=C.functions(text,len(re.findall(r"^fn ",text,re.M)));current=start;stages=[]
  def apply(label,new,replaced,proof):
   nonlocal text,current
   before_text,before_functions=text,current
   text,current,admission=C.apply_stage(text,current,new,replaced)
   stages.append(dict(name=label,parent_text=before_text,parent_functions=before_functions,new=new,replaced=replaced,source=admission,proof=proof))
  kernels=O.functions(original[OWNED+"/kernels.hepta"].decode("ascii"),2)
  need(set(kernels)=={O.TARGET,O.OWNED} and not {O.OWNED,O.ALIAS}&current.keys(),"exact original ownership increment")
  need(current[O.TARGET].encode()==original[OWNED+"/basis-input-backward2962.hepta"],"entire current original input backward")
  inverse=json.loads(original[OWNED+"/kernel-inverse.json"]);recovered=original[OWNED+"/kernels.hepta"].decode("ascii")
  for edit in reversed(inverse["edits"]):
   need(recovered.count(edit["after"])==edit["count"],"complete ownership kernel inverse site")
   recovered=recovered.replace(edit["after"],edit["before"])
  need(recovered.encode()==original[OWNED+"/basis-donor-kernels.hepta"],"entire original ownership donor recovered")
  dependency=json.loads(original[OWNED+"/dependency-pins.json"])
  direct={callee for _,callee in CALL.findall(original[OWNED+"/kernels.hepta"].decode("ascii"))}-{O.OWNED}
  need(direct==set(dependency),"all original ownership direct callees")
  for name,item in dependency.items():
   need(item["equal"] is True and pin(current[name])["sha256"]==item["donor_sha256"]==item["parent_sha256"],"whole ownership dependency: "+name)
  apply("F64_input_ownership",{O.OWNED:kernels[O.OWNED],O.ALIAS:rename(current[O.TARGET],O.TARGET,O.ALIAS)},{O.TARGET:kernels[O.TARGET]},dict(complete_donor_inverse=True,all_original_direct_dependencies_identical=True))
  new=L.functions(original[LAYOUT+"/kernels.hepta"].decode("ascii"),6)
  basis=L.functions(original[LAYOUT+"/basis-parent-kernels.hepta"].decode("ascii"),3)
  need(set(new)==set(L.TARGETS+L.HELPERS),"exact original layout increment")
  for name in L.TARGETS:need(current[name]==basis[name],"complete original layout replacement: "+name)
  inv=json.loads(original[LAYOUT+"/kernel-inverse.json"])
  need(L.undo(new[L.TARGETS[0]],inv["right"])==current[L.TARGETS[0]],"whole original right-gradient inverse")
  need(L.undo(new[L.TARGETS[2]],inv["input"])==current[L.TARGETS[2]],"whole original input traversal inverse")
  need(L.undo(new[L.HELPERS[2]],inv["step"]).encode()==original[LAYOUT+"/basis-unary-step.hepta"]==current["f64ad_step"].encode(),"whole original unary VJP")
  additions={n:new[n] for n in L.HELPERS}
  additions.update({L.ALIASES[n]:rename(current[n],n,L.ALIASES[n]) for n in L.TARGETS})
  apply("F64_input_layout",additions,{n:new[n] for n in L.TARGETS},dict(complete_original_kernel_inverses=True,mathematical_vjp_unchanged=True))
  hn,hr,hp=H.derive(current,root/TYPED/"half3014")
  need(len(hn)==52 and len(hr)==7,"all original Half additions and replacements")
  apply("Half_BFloat16_leaf_matmul",hn,hr,hp)
  index=json.loads(original[TYPED+"/int64/source-index.json"])
  need(set(index["files"])=={p.name for p in (root/TYPED/"int64").iterdir() if p.is_file() and p.name!="source-index.json"},"whole original Int64 package census")
  for name,want in index["files"].items():need(pin(original[TYPED+"/int64/"+name])==want,"whole original Int64 file")
  inn,ir,ip=I.derive(current,B);need(len(inn)==11 and len(ir)==3,"all original Int64 additions and replacements")
  apply("Int64_rankN_matmul",inn,ir,ip)
  recovered=text
  for stage in reversed(stages):
   recovered=C.recover_stage(recovered,stage["parent_functions"],stage["new"],stage["replaced"])
   need(recovered==stage["parent_text"],"every original stage byte recovered")
  need(recovered=="".join([stages[0]["parent_text"]]),"whole original input source inverse")
  compact=[{k:v for k,v in x.items() if k not in ("parent_text","parent_functions","new","replaced")} for x in stages]
  return text,current,compact

 # Independently reproduce the exact previously built3033 source before applying
 # the same complete increments to2971. Function counts are never used as identity.
 basis3033,basis_functions,basis_stages=derive(base)
 need(pin(basis3033)==CURRENT3033,"every original typed3033 source byte independently reconstructed")
 version_index=json.loads(original[VERSION+"/source-index.json"])
 need(set(version_index["files"])=={p.name for p in (root/VERSION).iterdir() if p.is_file() and p.name!="source-index.json"},"entire original output Version package census")
 for name,want in version_index["files"].items():need(pin(original[VERSION+"/"+name])==want,"whole original Version input")
 vn,vr,vp=V.derive(basis_functions)
 need(not vn and list(vr)==[V.TARGET],"exact existing constructor correction")
 fixed_basis,fixed_functions,fixed_stage=C.apply_stage(basis3033,basis_functions,vn,vr)
 need(pin(fixed_basis)==FIXED3033,"entire actual separately cold-built corrected3033 source")
 source,current,stages=derive(parent)
 uncorrected_source,uncorrected_functions=source,current
 an,ar,ap=V.derive(current)
 source,current,correction=C.apply_stage(source,current,an,ar)
 need(C.recover_stage(source,uncorrected_functions,an,ar)==uncorrected_source,"whole3042 pre-correction source recovered")
 stages.append(dict(name="Int64_vector_matrix_output_version",source=correction,proof=ap))
 need(len(current)==3042 and set(current)==set(basis_functions)|set(PARTIAL),"complete union of original typed and partial runtime")
 need(all(current[n]==body for n,body in basis_functions.items() if n not in ("partial_command",V.TARGET)),"every3031 unaffected original3033 function unchanged")
 need(all(current[n]==body for n,body in fixed_functions.items() if n!="partial_command"),"every3032 corrected3033 function unchanged")
 need(all(current[n]==body for n,body in partial_delta.items()),"all ten original partial-backward function bodies unchanged")
 need(FUNCTION.sub("",source)==FUNCTION.sub("",parent),"complete original nonfunction envelope")
 external=B.check_calls(old,current)
 for name,body in current.items():checker.check_function(name,body.encode("ascii"))
 edges={n:{callee for _,callee in CALL.findall(body) if callee in current} for n,body in current.items()}
 readonly={};forbidden=('"function":"putw"','"function":"terror"','"function":"typed_store"','"function":"so_put"',"buffer.store(","buffer.store_bytes(","buffer.try_new(","owner.drop(")
 for tail in ("leaf_valid","save_valid","shape_valid","node_valid","selected"):
  name="halfmmad2962_"+tail;seen=set();todo=[name]
  while todo:
   n=todo.pop()
   if n in seen:continue
   seen.add(n);todo.extend(edges[n]-seen)
  for n in seen:
   need(not any(word in current[n] for word in forbidden),"entire readonly admission closure")
   need(all(callee in current for _,callee in CALL.findall(current[n])),"no external effect in readonly admission")
  readonly[name]=sorted(seen)
 direct={callee for body in partial_delta.values() for _,callee in CALL.findall(body)}-set(PARTIAL)
 changed=sorted(n for n in direct if old[n]!=current[n])
 need(changed==["f64mmad2806_leaf_accumulate","f64mmad2806_right_contract"],"exact two current layout dependencies changed under unchanged partial traversal")
 need(all(current[n]==basis_functions[n] for n in changed),"current qualified layout implementations preserved verbatim")
 for path,raw in original.items():need((root/path).read_bytes()==raw,"complete original input unchanged")
 changed_parent=sorted(n for n in old if current[n]!=old[n])
 report=dict(schema="heptatorch.typed-training3042.complete-graft.v1",status="PASS_COMPLETE_SOURCE_INVERSE",parent=PARENT,source=pin(source),functions=3042,parent_functions=2971,changed_functions=changed_parent,added_functions=[n for n in current if n not in old],complete_parent_inverse=True,whole_parent_inverse=True,original_unchanged_functions=len(old)-len(changed_parent),independently_reconstructed3033=CURRENT3033,independently_reconstructed_fixed3033=FIXED3033,all3031_original_typed_functions_unchanged=True,all3032_fixed_typed_functions_unchanged=True,int64_result_version_original_function_inverse=True,all10_original_partial_bodies_unchanged=True,changed_partial_direct_dependencies={n:dict(before=pin(old[n]),after=pin(current[n])) for n in changed},all_native_call_arities_checked=True,native_call_arity_checked=True,native_call_DAG_checked=True,all_function_SSA_and_block_arities_checked=True,readonly_admission_closures=readonly,external_calls=external,ordered_stages=stages,independent3033_stages=basis_stages,inputs={str(root/p):pin(raw) for p,raw in original.items()},native_executed=False,runtime_qualified=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 return source.encode("ascii"),report
