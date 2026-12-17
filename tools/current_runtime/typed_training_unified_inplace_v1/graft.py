#!/usr/bin/env python3
"""Join complete matmul/partial and in-place runtimes without replacing either source lineage."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
PARENT={"bytes":9757295,"sha256":"48078592e676b9673b46dbb5f773282c3fd9733ff055933245b3ddfda840f462"}
BASE={"bytes":9503602,"sha256":"78fcc927f4f2cd40cf4244fc085511f8648797c6a3386a8459b68bb47b46539e"}
DONOR={"bytes":9709380,"sha256":"e5678a0dce4cf6c7d7db67fc0b369532eab7b779233ff9f4208365e573a540fa"}
DELTA={"bytes":313290,"sha256":"889e7d9e5493c08d8459c4a3fea765810ff7b302f69415565cc14dcc4ae28af1"}
FUNCTION=re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
CALL=re.compile(rb'call\(([^\n]*)\) \{"function":"([^"]+)"\}')
PREFIX="unifiedinplace_"
CHANGED=("f64ad_node_valid","f64ad_backward","f64ad_chain_check","clone","f64inplacead_previous_f64ad_step","typedclone2711_previous_tensor_row_release","command_argument","f64ad_vjp_word","matmul","partial_command")
COMMON="tools/current_runtime/common2764_bool_bitwise_v1/compose.py"
PARSER="tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"
COMMON_SHA="f0f665a343d022cfdd7ce4d5a7ad3f21fea991da62126979fbd0addbb6444194"
PARSER_SHA="6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"

NODE_VALID=r'''fn f64ad_node_valid(start_s:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_s:mutbuf,start_node:u64)
  geometry:u64 = call(start_s,start_node) {"function":"f64ad_geometry"}
  one:u64 = const() {"value":1}
  good:bool = compare.eq(geometry,one)
  branch good classify(start_s,start_node) no()
block classify(classify_s:mutbuf,classify_node:u64)
  pointer:u64 = call(classify_s,classify_node) {"function":"dptr"}
  offset:u64 = const() {"value":40}
  address:u64 = int.add.wrap(pointer,offset)
  operation:u64 = call(classify_s,address) {"function":"getw"}
  matmul_tag:u64 = const() {"value":25}
  is_matmul:bool = compare.eq(operation,matmul_tag)
  branch is_matmul matmul(classify_s,classify_node) clone_kind(classify_s,classify_node,operation)
block matmul(matmul_s:mutbuf,matmul_node:u64)
  matmul_valid:u64 = call(matmul_s,matmul_node) {"function":"f64mmad2806_node_valid"}
  ret(matmul_valid)
block clone_kind(kind_s:mutbuf,kind_node:u64,kind_operation:u64)
  clone_tag:u64 = const() {"value":17}
  is_clone:bool = compare.eq(kind_operation,clone_tag)
  branch is_clone clone(kind_s,kind_node) previous(kind_s,kind_node)
block clone(clone_s:mutbuf,clone_node:u64)
  clone_old:u64 = call(clone_s,clone_node) {"function":"f64clone_copy_valid"}
  clone_one:u64 = const() {"value":1}
  clone_good:bool = compare.eq(clone_old,clone_one)
  branch clone_good yes() canonical_clone(clone_s,clone_node)
block canonical_clone(canonical_s:mutbuf,canonical_node:u64)
  canonical_valid:u64 = call(canonical_s,canonical_node) {"function":"f64mmad2806_clone_valid"}
  ret(canonical_valid)
block previous(previous_s:mutbuf,previous_node:u64)
  previous_valid:u64 = call(previous_s,previous_node) {"function":"unifiedinplace_previous_f64ad_node_valid"}
  ret(previous_valid)
block yes()
  yes_result:u64 = const() {"value":1}
  ret(yes_result)
block no()
  no_result:u64 = const() {"value":0}
  ret(no_result)
end
'''
BACKWARD=r'''fn f64ad_backward(start_s:mutbuf,start_node:u64,start_seed:u64,start_retain:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_s:mutbuf,start_node:u64,start_seed:u64,start_retain:u64)
  copy_valid:u64 = call(start_s,start_node) {"function":"f64clone_copy_valid"}
  one:u64 = const() {"value":1}
  old_copy:bool = compare.eq(copy_valid,one)
  branch old_copy previous(start_s,start_node,start_seed,start_retain) canonical(start_s,start_node,start_seed,start_retain)
block previous(previous_s:mutbuf,previous_node:u64,previous_seed:u64,previous_retain:u64)
  previous_result:u64 = call(previous_s,previous_node,previous_seed,previous_retain) {"function":"unifiedinplace_previous_f64ad_backward"}
  ret(previous_result)
block canonical(canonical_s:mutbuf,canonical_node:u64,canonical_seed:u64,canonical_retain:u64)
  canonical_result:u64 = call(canonical_s,canonical_node,canonical_seed,canonical_retain) {"function":"unifiedinplace_canonical_f64ad_backward"}
  ret(canonical_result)
end
'''
CLONE=r'''fn clone(start_s:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_s:mutbuf,start_node:u64)
  old_parent:u64 = call(start_s,start_node) {"function":"f64clonechain_parent_valid"}
  one:u64 = const() {"value":1}
  old_selected:bool = compare.eq(old_parent,one)
  branch old_selected previous(start_s,start_node) canonical(start_s,start_node)
block previous(previous_s:mutbuf,previous_node:u64)
  previous_result:u64 = call(previous_s,previous_node) {"function":"unifiedinplace_previous_clone"}
  ret(previous_result)
block canonical(canonical_s:mutbuf,canonical_node:u64)
  canonical_result:u64 = call(canonical_s,canonical_node) {"function":"unifiedinplace_canonical_clone"}
  ret(canonical_result)
end
'''
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(path):
 p=Path(path);a=p.lstat()
 need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"ordinary full source")
 b=p.read_bytes();z=p.lstat()
 need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable full source")
 return b
def functions(source,count=None):
 ms=list(FUNCTION.finditer(source));out={m[1].decode():m[0] for m in ms}
 need(len(ms)==len(out)==len(re.findall(rb"^fn ",source,re.M)),"complete unique function population")
 if count is not None:need(len(out)==count,"exact full function count")
 return out
def rename(body,name):
 return re.sub(rb"^fn [A-Za-z_][A-Za-z0-9_]*\(",("fn "+name+"(").encode(),body,count=1)
def module(path,name):
 before=read(path);spec=importlib.util.spec_from_file_location(name,path)
 m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m)
 need(read(path)==before,"whole imported source unchanged")
 return m
def generate(parent,base,delta,canonical,repository):
 need(pin(parent)==PARENT and pin(base)==BASE and pin(delta)==DELTA and pin(canonical)==DONOR,"complete fixed source inputs")
 root=Path(repository).resolve(strict=True)
 need(pin(read(root/COMMON))["sha256"]==COMMON_SHA and pin(read(root/PARSER))["sha256"]==PARSER_SHA,"fixed complete original structural tools")
 old=functions(parent,2990);ancestor=functions(base,2914);d=json.loads(delta)
 need(d["base"]==BASE and d["source"]==DONOR and d["all_other_base_functions_identical"] is True and d["candidate_generated_by_original_complete_composer"] is True,"whole actual donor provenance")
 donor_changed={n:b.encode("ascii") for n,b in d["changed"].items()}
 added={n:b.encode("ascii") for n,b in d["added"].items()}
 need(len(donor_changed)==9 and len(added)==57 and not set(added)&set(old),"entire unique donor delta")
 for n,b in d["original"].items():need(ancestor[n]==b.encode("ascii"),"whole donor original equals common ancestor "+n)
 donor_functions=dict(ancestor);donor_functions.update(donor_changed);donor_functions.update(added)
 need(len(donor_functions)==2971,"complete donor function population")
 need(functions(canonical,2971)==donor_functions,"every complete actual canonical function equals its extracted delta")
 donor_inverse=canonical
 for n,b in added.items():
  need(donor_inverse.count(b)==1,"unique complete canonical added body")
  donor_inverse=donor_inverse.replace(b,b"",1)
 for n,b in donor_changed.items():
  need(donor_inverse.count(b)==1,"unique complete canonical changed body")
  donor_inverse=donor_inverse.replace(b,ancestor[n],1)
 need(donor_inverse==base,"every complete canonical source byte recovers common2914")
 aliases={}
 for n in CHANGED:
  if n in ("f64ad_vjp_word","matmul","partial_command"):
   alias={"f64ad_vjp_word":"f64mmad2806_previous_f64ad_vjp_word","matmul":"trainingf64_previous_matmul","partial_command":"f64partial2850_previous_partial_command"}[n]
   need(rename(added[alias],n)==old[n]==ancestor[n],"whole unchanged canonical fallback "+n)
  else:
   alias=PREFIX+"previous_"+n
   need(alias not in old and alias not in added,"fresh original alias")
   added[alias]=rename(old[n],alias)
  aliases[n]=alias
 replacements={n:donor_changed[n] for n in ("f64ad_vjp_word","matmul","partial_command")}
 replacements.update(f64ad_node_valid=NODE_VALID.encode(),f64ad_backward=BACKWARD.encode(),clone=CLONE.encode())
 added[PREFIX+"canonical_f64ad_backward"]=rename(donor_changed["f64ad_backward"],PREFIX+"canonical_f64ad_backward")
 added[PREFIX+"canonical_clone"]=rename(donor_changed["clone"],PREFIX+"canonical_clone")
 derivations=[]
 def derive(name,body,edits,origin):
  result=body
  for before,after in edits:
   a,b=before.encode(),after.encode()
   need(a!=b and result.count(a)==1 and b not in result,"unique complete-body adaptation "+name)
   result=result.replace(a,b,1)
  inverse=result
  for before,after in reversed(edits):
   a,b=before.encode(),after.encode()
   need(inverse.count(b)==1,"unique complete-body inverse "+name)
   inverse=inverse.replace(b,a,1)
  need(inverse==body,"all original body bytes recovered "+name)
  derivations.append(dict(name=name,origin=origin,original=pin(body),derived=pin(result),edits=[dict(before=a,after=b,occurrences=1) for a,b in edits],complete_inverse=True))
  return result
 before='  branch v9 yes() clone_or_unary(kind_s,kind_node,v4,v7)\n'
 after='''  branch v9 yes() unified_matmul_kind(kind_s,kind_node,v4,v7)
block unified_matmul_kind(um_s:mutbuf,um_node:u64,um_p:u64,um_op:u64)
  um_tag:u64 = const() {"value":25}
  um_selected:bool = compare.eq(um_op,um_tag)
  branch um_selected unified_matmul_check(um_s,um_node) clone_or_unary(um_s,um_node,um_p,um_op)
block unified_matmul_check(uc_s:mutbuf,uc_node:u64)
  uc_result:u64 = call(uc_s,uc_node) {"function":"f64mmad2806_preflight"}
  ret(uc_result)
'''
 replacements["f64ad_chain_check"]=derive("f64ad_chain_check",old["f64ad_chain_check"],[(before,after)],"complete2990")
 target="f64inplacead_previous_f64ad_step"
 before='  branch v9 identity(copy_s,copy_gradient,copy_p) unsupported(copy_s)\n'
 after='''  branch v9 identity(copy_s,copy_gradient,copy_p) unified_clone_valid(copy_s,copy_node,copy_gradient)
block unified_clone_valid(uc_s:mutbuf,uc_node:u64,uc_gradient:u64)
  uc_valid:u64 = call(uc_s,uc_node) {"function":"f64mmad2806_clone_valid"}
  uc_one:u64 = const() {"value":1}
  uc_good:bool = compare.eq(uc_valid,uc_one)
  branch uc_good unified_clone_step(uc_s,uc_node,uc_gradient) unsupported(uc_s)
block unified_clone_step(us_s:mutbuf,us_node:u64,us_gradient:u64)
  us_result:u64 = call(us_s,us_node,us_gradient) {"function":"f64clone_previous_f64ad_step"}
  ret(us_result)
'''
 replacements[target]=derive(target,old[target],[(before,after)],"complete2990")
 target="typedclone2711_previous_tensor_row_release"
 before='  supported_kind:bool = bool.or(unary_selected,matmul_or_clone)\n'
 after='''  unified_old_kind:bool = bool.or(unary_selected,matmul_or_clone)
  unified_mul_tag:u64 = const() {"value":3}
  unified_neg_tag:u64 = const() {"value":6}
  unified_square_tag:u64 = const() {"value":51}
  unified_mul:bool = compare.eq(v16,unified_mul_tag)
  unified_neg:bool = compare.eq(v16,unified_neg_tag)
  unified_square:bool = compare.eq(v16,unified_square_tag)
  unified_first:bool = bool.or(unified_mul,unified_neg)
  unified_new_kind:bool = bool.or(unified_first,unified_square)
  supported_kind:bool = bool.or(unified_old_kind,unified_new_kind)
'''
 replacements[target]=derive(target,donor_changed[target],[(before,after)],"complete2971")
 replacements["command_argument"]=derive("command_argument",donor_changed["command_argument"],[('"function":"trainingf64_previous_command_argument"','"function":"'+aliases["command_argument"]+'"')],"complete2971")
 need(set(replacements)==set(CHANGED) and len(added)==66,"exact bounded native integration")
 for n,b in d["added"].items():need(added[n]==b.encode("ascii"),"all57 canonical helpers byte-identical "+n)
 source=parent
 for n in CHANGED:
  need(source.count(old[n])==1,"unique complete parent replacement")
  source=source.replace(old[n],replacements[n],1)
 suffix=b"".join(added[n] for n in sorted(added));source+=suffix
 current=functions(source,3056)
 inverse=source[:-len(suffix)]
 for n in reversed(CHANGED):
  preserved=rename(current[aliases[n]],n)
  need(preserved==old[n] and inverse.count(replacements[n])==1,"whole original alias and unique inverse "+n)
  inverse=inverse.replace(replacements[n],preserved,1)
 need(inverse==parent,"every original2990 source byte recovered")
 need(all(current[n]==b for n,b in old.items() if n not in CHANGED),"all2980 untouched original functions identical")
 need(FUNCTION.sub(b"",source)==FUNCTION.sub(b"",parent),"complete nonfunction envelope unchanged")
 for n,b in old.items():
  if n.startswith(("halfclone","halfad","halfgradversion","halfscalar","halfelementary","typedview","leaflayout","leafversion","unifiedhalf")):
   need(current[n]==b,"complete original Half/view/version body unchanged "+n)
 for n in ("unary","binary","f64ad_accumulate","f64ad_seed","f64inplacead_node_valid","f64inplacead_saved_check","tensor_row_release"):
  need(current[n]==old[n],"protected original semantic entry unchanged "+n)
 common=module(root/COMMON,"unifiedinplace_original_structure")
 structure=common.structural(parent,source)
 parser=module(root/PARSER,"unifiedinplace_original_parser")
 q=parser.parse_source(source);p=parser.parse_source(parent)
 need(q["definitions"]==current and p["definitions"]==old and not q["imports"] and not q["exports"] and not p["imports"] and not p["exports"],"strict complete source envelope")
 h=module(root/common.CHECKER,"unifiedinplace_original_externals")
 closure,external=common.closure(current,sorted(set(CHANGED)|set(added)),h.external(old))
 readonly=set();todo=["f64ad_node_valid"]
 while todo:
  n=todo.pop()
  if n in readonly:continue
  readonly.add(n);body=current[n]
  forbidden=(b'"function":"putw"',b'"function":"terror"',b'"function":"typed_store"',b'"function":"so_put"',b"buffer.store(",b"buffer.store_bytes(",b"buffer.try_new(",b"owner.drop(")
  need(not any(x in body for x in forbidden),"whole readonly validator "+n)
  for _,callee in CALL.findall(body):
   c=callee.decode();need(c in current,"readonly validator has no external effects");todo.append(c)
 report=dict(schema="heptatorch.unified-inplace3056.source.v1",status="PASS_COMPLETE_JOIN_SOURCE_ONLY",
  parent=PARENT,canonical_source=DONOR,common_base=BASE,canonical_delta=DELTA,source=pin(source),functions=3056,
  changed_functions=list(CHANGED),added_functions=sorted(added),original_aliases=aliases,
  canonical_helpers_imported_byte_identically=57,complete_parent_inverse=True,untouched_parent_functions=2980,
  full_body_derivations=derivations,structure=structure,strict_source_parser={n:q[n] for n in ("functions","blocks","instructions")},
  complete_dependency_closure=closure,complete_external_dependency_closure=external,readonly_node_validator_functions=len(readonly),
  preserved_all_Half_and_view_helpers=True,preserved_original_clone_chain_Version_and_layout_paths=True,
  preserved_canonical_private_leaf_walkers=True,preserved_new_inplace_Saved_and_step_paths=True,
  native_executed=False,runtime_qualified=False,qualification_transferred=False,full_pytorch_rewrite_complete=False)
 return source,report
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ("parent","base","delta","canonical","repository","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();raws=[read(x) for x in (a.parent,a.base,a.delta,a.canonical)]
 source,report=generate(*raws,a.repository)
 need([read(x) for x in (a.parent,a.base,a.delta,a.canonical)]==raws,"all complete source inputs unchanged")
 a.output.mkdir(parents=True,exist_ok=False)
 (a.output/"aggregate.hepta").write_bytes(source)
 (a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k] for k in ("status","source","functions","complete_parent_inverse")},sort_keys=True))
if __name__=="__main__":main()
