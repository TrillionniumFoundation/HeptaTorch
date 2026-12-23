#!/usr/bin/env python3
"""Build a source-only owning-F64 clone proposal over the exact published V6 aggregate."""
import argparse,hashlib,json,os,re,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
RUNTIME="412ac134590654d94146f7a7f6c908cb1ed5f1704ba0a5b54a723295b51c1c5b"
BUILDER="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument("--basis",type=Path,required=True);a=parser.parse_args()
 assert a.basis.is_absolute()
 builder=a.basis/"tools/current_runtime/build.py";br=builder.read_bytes();assert pin(br)["sha256"]==BUILDER
 B=types.ModuleType("clone_exact_builder");B.__file__=str(builder);exec(compile(br,str(builder),"exec"),B.__dict__)
 sr=a.basis/"tools/current_runtime/source";mr=(sr/"manifest.json").read_bytes();manifest=json.loads(mr)
 def read(p,digest):
  raw=p.read_bytes();assert pin(raw)["sha256"]==digest;return raw
 runtime,units,check=B.check_sources(manifest,sr,read);assert pin(runtime)["sha256"]==RUNTIME
 parsed=B.parse_source(runtime);original=parsed["definitions"];assert len(original)==3983
 owners={name:e["name"]for e,raw,u in units for name in u["definitions"]}
 changed={};added={};derivations={}
 def replace(name,edits):
  old=original[name].decode();new=old
  for e in edits:
   assert new.count(e["before"])==1,(name,e["before"])
   new=new.replace(e["before"],e["after"],1)
  back=new
  for e in reversed(edits):
   assert back.count(e["after"])==1,(name,e["after"])
   back=back.replace(e["after"],e["before"],1)
  assert back==old
  changed[name]=new.encode();derivations[name]={"edits":edits,"whole_function_inverse":True}
 def rep(a,b):return {"before":a,"after":b}
 def gate(name,predicate,accepted=None,extra=""):
  old=original[name].decode();first=old.index("\nblock ")+1;last=old.index("\nblock ",first+1)+1;section=old[first:last]
  line,tail=section.split("\n",1);m=re.fullmatch(r"block (\w+)\((.*)\)",line);assert m
  assert re.search(r"entry\((\w+)\)",old.split("\n",1)[0])[1]==m[1],(name,"entry must be the first original block")
  params=m[2].split(",");names=[p.split(":")[0]for p in params];assert len(names)==2
  replacements={n:"r43_old_"+str(i)for i,n in enumerate(names)}
  previous=section
  for name0,name1 in replacements.items():previous=re.sub(r"\b"+re.escape(name0)+r"\b",name1,previous)
  previous=previous.replace("block "+m[1]+"(","block r43_gate_previous(",1)
  take=("r43_gate_done(r43_gate_result)"if accepted is None else accepted.format(*names))
  head=line+"\n  r43_gate_result:u64 = call("+",".join(names)+') {"function":"'+predicate+'"}\n'
  head+='  r43_gate_one:u64 = const() {"value":1}\n  r43_gate_ok:bool = compare.eq(r43_gate_result,r43_gate_one)\n'
  head+="  branch r43_gate_ok "+take+" r43_gate_previous("+",".join(names)+")\n"
  done=""if accepted is not None else "block r43_gate_done(r43_gate_success:u64)\n  ret(r43_gate_success)\n"
  replace(name,[rep(section,head+previous+done),rep("\nend\n",extra+"\nend\n")]if extra else[rep(section,head+previous+done)])
 validate=json.loads((HERE/"VALIDATOR_DERIVATION.json").read_bytes())
 counterpart={"r43_f64_clone_header":"typedinline2757_previous_header","r43_f64_clone_selected":"typedinline2757_clone_selected","r43_f64_clone_reserved_fields":"typedclone2711_core_structure","r43_f64_clone_core_structure":"typedclone2711_core_structure","r43_f64_clone_owner_census":"typedclone2711_owner_census","r43_f64_clone_copy_structure":"typedclone2711_copy_structure","r43_f64_clone_source_valid":"typedclone2711_source_valid","r43_f64_clone_valid":"typedclone2711_copy_valid","r43_f64_clone_capture":"r41_selfmul_capture","r43_f64_clone_backward":"typedclone2711_backward","r43_f64_clone_retain":"r41_selfmul_retain","r43_f64_clone_grad_get":"r41_selfmul_grad_get"}
 for filename,expected in validate["new_functions"].items():
  raw=(HERE/"patch/new"/filename).read_bytes();assert pin(raw)==expected;added[filename.removesuffix(".hepta")]=raw
 execution=json.loads((HERE/"EXECUTION_INPUTS.json").read_bytes())
 for name,expected in execution["files"].items():
  raw=(HERE/"fragments"/(name+".hepta")).read_bytes();assert pin(raw)==expected;assert name not in added;added[name]=raw
 for name in("r43_f64_clone_capture","r43_f64_clone_retain","r43_f64_clone_grad_get"):
  before=original[counterpart[name]].decode();after=before.replace("fn "+counterpart[name]+"(","fn "+name+"(",1).replace('{"function":"r41_selfmul_valid"}','{"function":"r43_f64_clone_valid"}',1)
  assert after.encode()==added[name]
  derivations[name]={"basis":counterpart[name],"basis_pin":pin(before.encode()),"only_function_name_and_full_validator_changed":True}
 before=original["typedclone2711_backward"].decode();after=before
 for e in execution["backward_derivation"]:
  assert after.count(e["before"])==1;after=after.replace(e["before"],e["after"],1)
 assert after.encode()==added["r43_f64_clone_backward"]
 back=after
 for e in reversed(execution["backward_derivation"]):
  if e["after"]=="":assert back.count(e["insert_before"])==1;back=back.replace(e["insert_before"],e["before"]+e["insert_before"],1)
  else:assert back.count(e["after"])==1;back=back.replace(e["after"],e["before"],1)
 assert back==before
 derivations["r43_f64_clone_backward"]={"basis":"typedclone2711_backward","whole_function_inverse":True,"edits":execution["backward_derivation"],"view_branch_removed_only_in_new_owning_family":True,"original_half_backward_unchanged":True}


 gate("rankn_clone_ad_source_valid","r43_f64_clone_source_valid")
 gate("rankn_clone_ad_copy_valid","r43_f64_clone_valid")
 gate("rankn_clone_ad_allocate_admit","r43_f64_clone_source_valid")
 gate("rankn_descriptor_valid","r43_f64_clone_valid")
 gate("ranknmmad3128_audit_f64","r43_f64_clone_valid")
 gate("clone","r43_f64_clone_source_valid","r43_clone_mode({0},{1})","\nblock r43_clone_mode(r43_ms:mutbuf,r43_mn:u64)\n  r43_mode_at:u64 = const() {\"value\":4080}\n  r43_mode_value:u64 = call(r43_ms,r43_mode_at) {\"function\":\"getw\"}\n  r43_mode_zero:u64 = const() {\"value\":0}\n  r43_mode_enabled:bool = compare.eq(r43_mode_value,r43_mode_zero)\n  branch r43_mode_enabled r43_clone_tracked(r43_ms,r43_mn) r43_clone_disabled(r43_ms,r43_mn,r43_mode_value)\nblock r43_clone_tracked(r43_ts:mutbuf,r43_tn:u64)\n  r43_tracked_format:u64 = const() {\"value\":1}\n  r43_tracked_result:u64 = call(r43_ts,r43_tn,r43_tracked_format) {\"function\":\"rankn_clone_ad_make\"}\n  ret(r43_tracked_result)\nblock r43_clone_disabled(r43_ns:mutbuf,r43_nn:u64,r43_nm:u64)\n  r43_mode_one:u64 = const() {\"value\":1}\n  r43_mode_valid:bool = compare.eq(r43_nm,r43_mode_one)\n  branch r43_mode_valid r43_clone_plain(r43_ns,r43_nn) r43_clone_bad(r43_ns)\nblock r43_clone_plain(r43_ps:mutbuf,r43_pn:u64)\n  r43_plain_format:u64 = const() {\"value\":1}\n  r43_plain_result:u64 = call(r43_ps,r43_pn,r43_pn,r43_plain_format) {\"function\":\"rankn_clone_ad_allocate\"}\n  ret(r43_plain_result)\nblock r43_clone_bad(r43_bs:mutbuf)\n  r43_bad_code:u64 = const() {\"value\":9}\n  r43_bad_result:u64 = call(r43_bs,r43_bad_code) {\"function\":\"terror\"}\n  ret(r43_bad_result)\n")
 replace("backward_command",[
  rep("branch a3 dirty_backward(start_s,start_handle,start_seedhandle,start_retain,a1) zero()","branch a3 r43_clone_select(start_s,start_handle,start_seedhandle,start_retain,a1) zero()"),
  rep("\nend\n","\nblock r43_clone_select(r43_s:mutbuf,r43_h:u64,r43_seedh:u64,r43_ret:u64,r43_n:u64)\n  r43_cv:u64 = call(r43_s,r43_n) {\"function\":\"r43_f64_clone_valid\"}\n  r43_one:u64 = const() {\"value\":1}\n  r43_good:bool = compare.eq(r43_cv,r43_one)\n  branch r43_good r43_clone_seed(r43_s,r43_n,r43_seedh,r43_ret) dirty_backward(r43_s,r43_h,r43_seedh,r43_ret,r43_n)\nblock r43_clone_seed(r43_ss:mutbuf,r43_sn:u64,r43_sh:u64,r43_sr:u64)\n  r43_sz:u64 = const() {\"value\":0}\n  r43_implicit:bool = compare.eq(r43_sh,r43_sz)\n  branch r43_implicit r43_clone_execute(r43_ss,r43_sn,r43_sz,r43_sr) r43_clone_lookup(r43_ss,r43_sn,r43_sh,r43_sr)\nblock r43_clone_lookup(r43_ls:mutbuf,r43_ln:u64,r43_lh:u64,r43_lr:u64)\n  r43_seed:u64 = call(r43_ls,r43_lh) {\"function\":\"rankn_previous_public_node\"}\n  r43_lz:u64 = const() {\"value\":0}\n  r43_live:bool = compare.ne(r43_seed,r43_lz)\n  branch r43_live r43_clone_execute(r43_ls,r43_ln,r43_seed,r43_lr) zero()\nblock r43_clone_execute(r43_es:mutbuf,r43_en:u64,r43_eg:u64,r43_er:u64)\n  r43_result:u64 = call(r43_es,r43_en,r43_eg,r43_er) {\"function\":\"r43_f64_clone_backward\"}\n  ret(r43_result)\n"+"\nend\n")])
 replace("retained_enable",[
  rep("branch rankn_present ng_leaf_noop(v0,v1,rankn_node) zero()","branch rankn_present r43_clone_retain_select(v0,v1,rankn_node) zero()"),
  rep("\nend\n","\nblock r43_clone_retain_select(r43_rs:mutbuf,r43_rh:u64,r43_rn:u64)\n  r43_rvalid:u64 = call(r43_rs,r43_rn) {\"function\":\"r43_f64_clone_valid\"}\n  r43_rone:u64 = const() {\"value\":1}\n  r43_rgood:bool = compare.eq(r43_rvalid,r43_rone)\n  branch r43_rgood r43_clone_retain_execute(r43_rs,r43_rn) ng_leaf_noop(r43_rs,r43_rh,r43_rn)\nblock r43_clone_retain_execute(r43_res:mutbuf,r43_ren:u64)\n  r43_retained:u64 = call(r43_res,r43_ren) {\"function\":\"r43_f64_clone_retain\"}\n  ret(r43_retained)\n"+"\nend\n")])
 replace("gradient_get_public",[
  rep("branch a3 select(start_s,start_handle,a1) zero()","branch a3 r43_clone_grad_select(start_s,start_handle,a1) zero()"),
  rep("\nend\n","\nblock r43_clone_grad_select(r43_qs:mutbuf,r43_qh:u64,r43_qn:u64)\n  r43_qvalid:u64 = call(r43_qs,r43_qn) {\"function\":\"r43_f64_clone_valid\"}\n  r43_qone:u64 = const() {\"value\":1}\n  r43_qgood:bool = compare.eq(r43_qvalid,r43_qone)\n  branch r43_qgood r43_clone_grad_execute(r43_qs,r43_qn) select(r43_qs,r43_qh,r43_qn)\nblock r43_clone_grad_execute(r43_qes:mutbuf,r43_qen:u64)\n  r43_gradient:u64 = call(r43_qes,r43_qen) {\"function\":\"r43_f64_clone_grad_get\"}\n  ret(r43_gradient)\n"+"\nend\n")])


 gate("rankn_clone_ad_node_valid","r43_f64_clone_source_valid")
 gate("ranknmmad3128_any","r43_f64_clone_valid")
 replace("gradient_assign",[
  rep("branch r41_mul_ok r41_gradient_none_clear(r41_ms,r41_mn) start(r41_ms,r41_mn,r41_mg)","branch r41_mul_ok r41_gradient_none_clear(r41_ms,r41_mn) r43_gradient_none_clone(r41_ms,r41_mn,r41_mg)"),
  rep("\nend\n","\nblock r43_gradient_none_clone(r43_cs:mutbuf,r43_cn:u64,r43_cg:u64)\n  r43_clone_value:u64 = call(r43_cs,r43_cn) {\"function\":\"r43_f64_clone_valid\"}\n  r43_clone_one:u64 = const() {\"value\":1}\n  r43_clone_ok:bool = compare.eq(r43_clone_value,r43_clone_one)\n  branch r43_clone_ok r41_gradient_none_clear(r43_cs,r43_cn) start(r43_cs,r43_cn,r43_cg)\n"+"\nend\n")])
 replace("scanad3845_previous_tensor_row_release",[
  rep("branch v30 yes() bad(held_s)","branch v30 yes() r43_clone_held(held_s,held_node)"),
  rep("\nend\n","\nblock r43_clone_held(r43_hs:mutbuf,r43_hn:u64)\n  r43_hvalid:u64 = call(r43_hs,r43_hn) {\"function\":\"r43_f64_clone_valid\"}\n  r43_hone:u64 = const() {\"value\":1}\n  r43_hgood:bool = compare.eq(r43_hvalid,r43_hone)\n  branch r43_hgood yes() bad(r43_hs)\n"+"\nend\n")])
 assert len(added)==12 and len(changed)==13,(sorted(added),sorted(changed))
 assert not(set(changed)&set(added))
 for name,raw in {**changed,**added}.items():
  q=B.parse_source(runtime.split(b"\n",1)[0]+b"\n"+raw)
  assert q["functions"]==1 and q["definitions"][name]==raw,(name,"one complete function")
  if name in changed:assert q["signatures"][name]==parsed["signatures"][name],(name,"preserve complete original ABI")
 target=dict(original);target.update(changed);target.update(added)
 first=next(iter(original.values()));header=runtime[:runtime.index(first)]
 aggregate=header+b"".join(target[n]for n in list(original)+sorted(added))
 inverse=dict(target)
 for n in added:inverse.pop(n)
 for n in changed:inverse[n]=original[n]
 assert header+b"".join(inverse[n]for n in original)==runtime
 functions={}
 for name in sorted(changed):
  before="patch/before/"+name+".hepta";after="patch/after/"+name+".hepta"
  put(HERE/before,original[name]);put(HERE/after,changed[name])
  functions[name]={"owner":owners[name],"before":{"path":before,**pin(original[name])},"after":{"path":after,**pin(changed[name])}}
 for name in sorted(added):
  path="patch/new/"+name+".hepta";p=HERE/path
  if p.exists():assert p.read_bytes()==added[name]
  else:put(p,added[name])
  functions[name]={"owner":owners[counterpart[name]],"before":None,"after":{"path":path,**pin(added[name])}}
 manifest_pin=pin(mr);assert manifest_pin["sha256"]=="eb5a82a33daeda007ce5380044f0e7ad0c2d1cea239031e8108970f2fdda0490"
 patch={"schema":"heptatorch.rankn-f64-tracked-clone-r43-v1.source-proposal","basis_runtime_sha256":RUNTIME,"basis_manifest_sha256":manifest_pin["sha256"],"functions":functions,"changed_functions":sorted(changed),"added_functions":sorted(added),"moves":{},"expected_target_runtime":pin(aggregate),"expected_functions":len(target),"scope":{"dtype":"float64","rank":[5,64],"owning_leaf_and_clone_chain":True,"operator_kind":17,"gradient_node":"CloneBackward0","whole_original_half_family_preserved":True,"original_core_field_reads":60,"original_core_zero_checks":55,"parent_chain_strictly_decreasing":True,"clone_depth_fixed_limit":None,"element_limit_preserved_from_original_core":262144,"forward_layout":"existing native clone memory-format=1 layout","backward":"identity contribution with fresh retained gradients and owned leaf accumulation","implicit_seed":"not yet implemented; no claim","nonleaf_views":"outside this initial owning family","qualification":"source-only proposal; requires full checker and fresh native qualification"}}
 put(HERE/"PATCH.json",enc(patch))
 report={"status":"PASS_EXECUTION_DERIVATION_ONLY","basis":pin(runtime),"target":pin(aggregate),"original_functions":len(original),"new_functions":len(added),"changed_functions":sorted(changed),"unrelated_original_whole_bodies_unchanged":len(original)-len(changed),"all_original_abis_unchanged":True,"whole_aggregate_inverse":True,"function_owners_from_complete_definitions_only":True,"derivations":derivations,"native_executed":False,"all_original_half_functions_unchanged":all(target[n]==b for n,b in original.items()if n.startswith(("typedclone2711_","typedinline2757_","typedview2765_"))),"patch":pin((HERE/"PATCH.json").read_bytes())}
 assert report["all_original_half_functions_unchanged"]
 put(HERE/"EXECUTION_DERIVATION.json",enc(report))
 print(json.dumps({k:report[k]for k in("status","target","new_functions","changed_functions","whole_aggregate_inverse","patch")},sort_keys=True))
if __name__=="__main__":main()
