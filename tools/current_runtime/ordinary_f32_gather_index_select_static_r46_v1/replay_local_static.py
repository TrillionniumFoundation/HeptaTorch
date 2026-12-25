#!/usr/bin/env python3
"""Replay the local Gather/IndexSelect static increment, without running any admission or build."""
import argparse,ast,base64,copy,hashlib,json,os,re,stat,sys,types
from pathlib import Path
sys.dont_write_bytecode=True
SCOPE="tools/current_runtime/ordinary_f32_gather_index_select_static_r46_v1"
NAMES=("gather","typed_index_select_previous")
HELPER="capacity_f32_indexed_copy_body_r46_v1"
EXPECTED_CODE={
 "code/TRANSFORM.py":(9198,"79e38dd7f53aea1353d96f1b5c574a6ea318d95814738ce8dd622c80bb8fa901"),
 "code/INDEPENDENT_VERIFIER.py":(15882,"891a2949d552d3a762b5a696534c6c096cb1a0f983a56ee4ee5cc2c606a86ec7"),
 "code/INDEPENDENT_GUARD_VERIFIER.py":(8060,"4cd267b1926071cb0c399a975a28a42427ccacb897b0cc28c33278357aba81a5"),
 "code/SECOND_INDEPENDENT_CHECKER.py":(12403,"68ea48255b3dae86756dfa5cf1c3b581882240317692016f8d757f951b3b7710"),
 "code/UNCHANGED_INDEPENDENT_INTERPRETER.py":(16642,"3feea853e82bf26c0c780bf75fe85d0fb1a30a663cf5d2847702aa24efd2ac36"),
 "code/ORIGINAL_CFG_PARSER.py":(24406,"00cd2ef1b320e7f02b37a517e53fef01e2cf8d65e52269ba372da681e21ad1cb"),
 "code/ORIGINAL_TYPED_PARSER.py":(15677,"1693715895a941171c6ba642d7d4f69fe65cc14f6d9b82e49e04682ba3c226d3"),
 "code/READBUF_TYPED_PARSER.py":(15685,"051f4401f72e8ed1dc2f455112c9c649ac86c8c88d46c465e0fa934f21ff073e")}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def file_bytes(p):
 p=Path(p)
 assert not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  before=os.fstat(f.fileno());assert stat.S_ISREG(before.st_mode)and before.st_nlink==1,str(p)
  b=f.read();after=os.fstat(f.fileno())
 assert tuple(getattr(before,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))==tuple(getattr(after,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
 return b
def safe_rel(s):
 p=Path(s);assert not p.is_absolute()and ".."not in p.parts and p.as_posix()==s
 return p
def module(raw,label):
 tree=ast.parse(raw)
 allowed=(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.ClassDef,ast.Assign,ast.AnnAssign,ast.Expr)
 assert all(isinstance(n,allowed)for n in tree.body),label
 for n in tree.body:
  if isinstance(n,ast.Expr):assert isinstance(n.value,ast.Constant)and isinstance(n.value.value,str)
 m=types.ModuleType(label);exec(compile(raw,label,"exec"),m.__dict__);return m
def declaration(line):
 m=re.fullmatch(r"fn (\w+)\(([^()]*)\) -> \(([^()]*)\) effects\(([^()]*)\) (?:entry\(\w+\)|external\(\))",line);assert m,line
 args=m[2].split(",")if m[2]else[]
 aa=[]
 for a in args:
  z=re.fullmatch(r"\w+:(\w+)",a);assert z,a;aa.append(z[1].encode())
 return m[1],(tuple(aa),tuple(x.encode()for x in m[3].split(",")if x),tuple(sorted(x.encode()for x in m[4].split(",")if x)))
def plain(v):
 if isinstance(v,dict):
  if all(isinstance(k,str)for k in v):return {k:plain(x)for k,x in v.items()}
  return {"arbitrary_symbol_domain_pairs":[[plain(k),plain(x)]for k,x in v.items()]}
 if isinstance(v,(list,tuple)):return [plain(x)for x in v]
 assert v is None or isinstance(v,(str,bool,int,float));return v
def replay(root,output):
 lock=json.loads(file_bytes(root/"LOCK.json"))
 assert lock["schema"]=="r46-local-static-gather-index-select-v1"and lock["scope"]==SCOPE
 expected=set(lock["files"])|{"LOCK.json"};actual=set()
 for d,dirs,files in os.walk(root,followlinks=False):
  for n in dirs:assert not(Path(d)/n).is_symlink()
  for n in files:
   p=Path(d)/n;assert not p.is_symlink();actual.add(p.relative_to(root).as_posix())
 assert actual==expected,("package inventory",sorted(actual-expected),sorted(expected-actual))
 blobs={}
 for rel,e in lock["files"].items():
  p=root/safe_rel(rel);b=file_bytes(p);assert pin(b)=={k:e[k]for k in("bytes","sha256")},rel
  assert stat.S_IMODE(p.stat().st_mode)==e["mode"]==0o644,rel;blobs[rel]=b
 for rel,(size,sha)in EXPECTED_CODE.items():assert pin(blobs[rel])==dict(bytes=size,sha256=sha)
 index=json.loads(blobs["EVIDENCE_INDEX.json"])
 def raw_evidence(role):
  z=index["roles"][role];b=blobs[z["public_path"]];assert pin(b)==z["public"];return b
 def evidence(role):return json.loads(raw_evidence(role))
 G=module(blobs["code/TRANSFORM.py"].decode(),"original_indexed_copy_transform")
 V=module(blobs["code/INDEPENDENT_VERIFIER.py"].decode(),"original_indexed_copy_verifier")
 GV=module(blobs["code/INDEPENDENT_GUARD_VERIFIER.py"].decode(),"original_indexed_copy_guard_verifier")
 T=module(blobs["code/ORIGINAL_CFG_PARSER.py"].decode(),"original_cfg_parser")
 parser_inverse=evidence("creator_typed_parser_inverse")
 assert parser_inverse["whole_before"].encode()==blobs["code/ORIGINAL_TYPED_PARSER.py"]
 a,b=parser_inverse["before"],parser_inverse["after"]
 assert parser_inverse["whole_before"].count(a)==1
 assert parser_inverse["whole_before"].replace(a,b)==parser_inverse["whole_after"]
 assert parser_inverse["whole_after"].replace(b,a)==parser_inverse["whole_before"]
 assert parser_inverse["whole_after"].encode()==blobs["code/READBUF_TYPED_PARSER.py"]
 I=module(blobs["code/READBUF_TYPED_PARSER.py"].decode(),"fixed_readbuf_syntax_parser_only")
 before={n:blobs["functions/before/"+n+".hepta"].decode()for n in NAMES}
 after={n:blobs["functions/after/"+n+".hepta"].decode()for n in NAMES}
 helper=blobs["functions/new/"+HELPER+".hepta"].decode()
 made,made_helper,inverse=G.transform(T,before)
 assert made==after and made_helper==helper
 assert enc(inverse)==raw_evidence("creator_transform_whole_inverse")
 for n in NAMES:
  assert inverse["whole_before"][n]==before[n]and inverse["whole_after"][n]==after[n]
  assert I.parse_whole(before[n])["header"]==I.parse_whole(after[n])["header"]
 assert inverse["helper_whole"]==helper
 scope=evidence("creator_complete_scope");independent_scope=evidence("independent_complete_scope");guard_bodies={}
 for n,row in scope["whole_existing_guards_and_callers"].items():
  b=blobs["context/guards/"+n+".hepta"];assert b==row["whole_body"].encode()and pin(b)==row["pin"]
  guard_bodies[n]=b.decode()
 all_guard_bodies=dict(guard_bodies)
 alias="r43_local_getw_scan3920v1_05"
 assert set(independent_scope["complete_guard_bodies"])==set(guard_bodies)|{alias}
 for n,text in independent_scope["complete_guard_bodies"].items():
  b=blobs["context/guards/"+n+".hepta"];assert b==text.encode()
  assert pin(b)=={k:independent_scope["guard_body_pins"][n][k]for k in("bytes","sha256")}
  if n in guard_bodies:assert guard_bodies[n]==text
  all_guard_bodies[n]=text
 abi=json.loads(blobs["context/CALLED_ABI.json"]);signatures={}
 for name,row in abi["calls"].items():
  actual_name,sig=declaration(row["whole_declaration"]);assert actual_name==name
  assert [[x.decode()for x in part]for part in sig]==row["signature"];signatures[name]=sig
 for name,body in{**before,**all_guard_bodies,HELPER:helper}.items():
  actual_name,sig=declaration(I.parse_whole(body)["header"]);assert actual_name==name
  if name in signatures:assert signatures[name]==sig
  signatures[name]=sig
 all_bodies=list(before.values())+list(after.values())+[helper]+list(all_guard_bodies.values())
 required={o["attrs"]["function"]for body in all_bodies for z in I.parse_whole(body)["blocks"].values()for o in z["ops"]if o["op"]=="call"}
 assert set(abi["calls"])==required-{HELPER}and required<=set(signatures)
 effect=V.verify(I,T,G,before,after,helper,signatures)
 assert enc(effect)==raw_evidence("creator_effect_proof")
 assert effect["mode_domain_exhaustive_zero_or_nonzero"]and effect["no_nonzero_representative_used"]and effect["all_helper_blocks_covered"]
 assert effect["original_tail_cutpoints"]==31 and effect["helper_blocks"]==24
 assert sum(len(x["body_cutpoint_relations"])for x in effect["functions"].values())==31
 assert len(effect["helper_typed_CFG"]["blocks"])==24
 for n,row in effect["functions"].items():
  assert row["whole_before"]==before[n]and row["whole_after"]==after[n]and row["helper_whole"]==helper
  assert row["mode_domain"]==("all_u64_zero"if n==NAMES[0]else"all_u64_nonzero")
  assert row["fixed_wrapper_literal"]==(0 if n==NAMES[0]else 1)
 for key in("every_original_read_write_and_record_event_retained","two_metadata_dptr_calls_not_coalesced",
  "owner_get_after_alloc_preserved_even_when_allocation_returns_zero","index_select_count_read_per_iteration_including_exit",
  "gather_count_remains_precomputed_without_new_descriptor_read","index_select_only_shape_loop_retained",
  "no_F32_or_F64_arithmetic_reassociation","no_actual_source_cold_native_Torch_or_memory_witness"):assert effect[key]
 guard=GV.verify(I,V,guard_bodies,signatures)
 assert enc(guard)==raw_evidence("creator_self_guard_proof")
 assert [len(guard[k])for k in("terror_all_status_zero_nonzero_cases","valid_full_eight_return_partitions","valid_f32_full_four_return_partitions")]==[2,8,4]
 assert guard["no_nonzero_representative_or_dtype_name_inference"]
 context=evidence("creator_existing_context_replay");context_receipts={}
 assert set(context)==set(NAMES)
 for n in NAMES:
  row=context[n];common=blobs["functions/context/common4392/"+n+".hepta"].decode()
  assert common==row["whole_actual_common"]and before[n]==row["whole_frozen_4396"]
  assert row["original_complete_map_forward_and_inverse_replayed"]and row["inherited_context_qualification_not_replaced_by_new_transform"]
  assert row==independent_scope["unchanged_existing_common_to_frozen_context"][n]
  if row["whole_identity"]:assert common==before[n]
  else:
   prior=row["existing_complete_context"];assert prior["whole_before"]==common and prior["whole_after"]==before[n]
   assert pin(common.encode())=={k:prior["before"][k]for k in("bytes","sha256")}
   assert pin(before[n].encode())=={k:prior["after"][k]for k in("bytes","sha256")}
  context_receipts[n]=dict(identity=row["whole_identity"],common=pin(common.encode()),frozen=pin(before[n].encode()),
   sealed_complete_context_forward_and_inverse_bound=True,ancestor_gate_reexecuted=False)
 independent=evidence("independent_report");fulltree=evidence("independent_complete_two_parent_inverse");delta=evidence("creator_full_delta")
 whole_inverse=evidence("creator_complete_double_parent_inverse")
 assert independent["functions"]==delta["functions"]==fulltree["final_functions"]==4397
 assert independent["external_calls"]==delta["external_calls"]==fulltree["final_external_calls"]==24151
 assert independent["all_original_old_ABIs_owners_imports_DAG_and14_limits_preserved"]
 assert independent["no_source_admission_or_ancestor_execution"]and independent["no_cold_or_native_or_Torch_execution"]and independent["no_capacity_or_behavior_qualification"]
 assert fulltree["all14_limits"]==lock["original_14_limits"]and len(fulltree["source82"])==82 and len(fulltree["client14"])==14
 assert fulltree["source82"]==delta["final82"]and fulltree["client14"]==delta["client14"]
 assert fulltree["all_4396_old_ABI_owner_unchanged"]and fulltree["unchanged_4394_other_bodies"]and fulltree["unchanged_63_other_units"]
 assert fulltree["both_parent82_14_forward_reverse_repeated_exact"]and fulltree["base_common_roundtrip_exact"]and fulltree["all_typed_imports_identical"]
 assert fulltree["owner"]=="scan3920v1_19"and fulltree["old_changed"]==list(NAMES)and fulltree["added"]==[HELPER]
 assert {k:fulltree["whole_parent_inverses"][k]for k in("bytes","sha256")}==index["roles"]["creator_complete_double_parent_inverse"]["original"]
 assert len(whole_inverse["frozen_V8_NLL4396"]["source82"])==len(whole_inverse["actual_common4392"]["source82"])==82
 assert len(whole_inverse["frozen_V8_NLL4396"]["client14"])==len(whole_inverse["actual_common4392"]["client14"])==14
 for n in NAMES:
  row=delta["stage"]["changed_functions"][n]
  assert row["whole_before"]==before[n]and row["whole_after"]==after[n]and row["owner"]=="scan3920v1_19"
 assert delta["stage"]["added_functions"][HELPER]["whole"]==helper and delta["current_common_prior_deficit_bytes"]==86016
 assert delta["new_machine_image"]is None and delta["no_machine_code_or_image_savings_claim"]
 assert delta["whole4396_old_ABIs_owners_preserved"]and delta["all14_clients_whole_bytes_identical"]and delta["all_original_imports_DAG_and14_limits_preserved"]
 caller_rows={}
 for name,row in scope["complete_actual_callers"].items():
  if name==HELPER:
   assert set(row["after"])=={"scan3920v1_19::"+n for n in NAMES}
   assert all(r["call_count"]==1 for r in row["after"].values());continue
  assert row["before"]==row["after"]
  for key,z in row["complete_actual_callers"].items():
   b=blobs["context/callers/"+key.replace("::","__")+".hepta"]
   assert b==z["whole_body"].encode()and z["all_bytes_unchanged"]
   count=b.count(('{"function":"'+name+'"}').encode());assert count==z["call_count"]
   assert independent_scope["actual_callers"][name][key]["whole_body"]==z["whole_body"]
   caller_rows[key]=dict(target=name,count=count,whole=pin(b))
 assert set(caller_rows)=={"scan3920v1_19::gather_command","scan3920v1_19::index_select"}
 assert sorted(x["count"]for x in caller_rows.values())==[1,1]
 assert scope["mixed_upper_caller_F64_and_reduced_precision_prefixes_entire_bytes_unchanged"]
 assert scope["no_generic_F64_geometry_or_high_rank_implementation_changed"]
 E=module(blobs["code/UNCHANGED_INDEPENDENT_INTERPRETER.py"].decode(),"unchanged_independent_symbolic_interpreter")
 Z=module(blobs["code/SECOND_INDEPENDENT_CHECKER.py"].decode(),"second_independent_indexed_copy_checker")
 independent_proof=plain(Z.verify(I,E,before,after,helper,all_guard_bodies,signatures))
 assert enc(independent_proof)==raw_evidence("independent_effect_guard_proof")
 assert independent_proof["cutpoint_count"]==31 and len(independent_proof["all_24_helper_blocks"])==24
 assert set(independent_proof["functions"])==set(NAMES)and independent_proof["helper_whole"]==helper
 for n,row in independent_proof["functions"].items():
  assert row["whole_before"]==before[n]and row["whole_after"]==after[n]and len(row["prefix"]["partitions"])==2
  assert row["mode_domain"]==([[0,0]]if n==NAMES[0]else[[1,2**64-1]])
 assert [len(independent_proof["guards"][k])for k in("terror_two_partitions","valid_eight_partitions","valid_f32_four_partitions")]==[2,8,4]
 assert independent_proof["owner19_accessor_whole_alpha_bound_to_independent_bounded_byte_loop"]
 assert independent_proof["original_owner_read_after_allocation_even_failure"]and independent_proof["original_two_metadata_descriptor_reads"]
 assert independent_proof["original_index_count_read_at_every_loop_test_including_exit"]and independent_proof["original_gather_count_precomputed"]
 root_receipt=evidence("root_acceptance")
 assert root_receipt["status"]=="ACCEPTED_STATIC_ONLY_SELF_GUARDED_F32_GATHER_INDEX_SELECT_WHOLE_LOOP_SHARING"
 assert(root_receipt["functions"],root_receipt["units"],root_receipt["external_calls"],root_receipt["original_body_cutpoints"],root_receipt["helper_blocks"],root_receipt["prefix_partitions_each"],root_receipt["guard_partitions"])==(4397,64,24151,31,24,2,14)
 assert root_receipt["no_source_or_ancestor_or_cold_execution"]and root_receipt["no_machine_or_behavior_qualification"]
 assert root_receipt["retained_common_deficit_bytes"]==86016
 assert {k:root_receipt["controller"][k]for k in("bytes","sha256")}==index["roles"]["root_controller"]["original"]
 hist=json.loads(blobs["HISTORY.json"]);qualification=json.loads(blobs["QUALIFICATION.json"])
 assert hist["original_failures_preserved"]and hist["independent_review_first_pass"]and hist["root_full_acceptance_preserved"]
 assert len(hist["jobs"])==10 and sorted(x["exit_code"]for x in hist["jobs"].values())==[0,0,0,0,0,0,0,0,1,1]
 assert hist["held_scope_record_preserved_without_execution"]
 assert qualification["status"]=="STATIC_INCREMENT_ONLY_ROOT_ACCEPTED"and qualification["root_acceptance"]==index["roles"]["root_acceptance"]
 assert not qualification["actual_source_qualification"]and not qualification["cold_qualification"]and not qualification["behavior_qualification"]
 assert qualification["current_common_deficit_bytes"]==86016 and qualification["machine_code_savings"]is None and qualification["image_savings"]is None
 assert not output.exists(),"fresh output required";output.mkdir(parents=True);out={}
 def put(rel,b):
  p=output/safe_rel(rel);p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(b)
  assert file_bytes(p)==b;out[rel]=pin(b)
 for n,body in made.items():put("after/"+n+".hepta",body.encode())
 put("new/"+HELPER+".hepta",made_helper.encode())
 put("REPLAYED_EFFECT.json",enc(effect));put("REPLAYED_WHOLE_INVERSE.json",enc(inverse));put("REPLAYED_SELF_GUARD.json",enc(guard))
 put("REPLAYED_SECOND_INDEPENDENT_PROOF.json",enc(independent_proof))
 report=dict(status="PASS_LOCAL_STATIC_GATHER_INDEX_SELECT_REPLAY",
  check_name="local_gather_index_select_whole_function_and_symbolic_effect_replay_v1",
  local_scope_only=True,package_members_verified=len(expected),original_transform_verifiers_and_parsers_exact=True,whole_before_after_helper_exact=True,
  complete_original_effect_and_inverse_and_guard_bytes_reproduced=True,second_independent_checker_and_complete_proof_bytes_reproduced=True,
  cutpoints=31,helper_blocks=24,prefix_partitions=4,guard_partitions=14,
  all_u64_zero_nonzero_modes=True,arbitrary_opaque_results=True,mode_carried_unchanged_on_all_loop_edges=True,all_called_ABIs_checked=len(required),
  complete_actual_callers=caller_rows,existing_common_context_receipts=context_receipts,
  original_repeated_index_count_double_descriptor_and_owner_after_alloc_order_preserved=True,
  prior_complete_tree_receipts_bound=dict(functions=4397,units=64,external_calls=24151,source_files=82,clients=14,old_ABIs_owners=4396,parent_trees=2),
  root_static_acceptance_bound=True,full_parent_or_source_admission_executed=False,cold_compile_or_link_executed=False,native_Torch_or_behavior_executed=False,
  machine_code_savings=None,image_savings=None,current_common_deficit_bytes=86016,all_original_failures_retained=True,outputs=out)
 put("LOCAL_CHECK_REPORT.json",enc(report));return report
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",required=True,type=Path);args=ap.parse_args()
 root=Path(__file__).resolve().parent;output=args.output.absolute()
 assert root!=output and root not in output.parents,"output must be outside the frozen package"
 def no_external(event,arguments):
  if event.startswith(("subprocess.","socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("local static checker has no external execution",event))
 sys.addaudithook(no_external)
 r=replay(root,output);print(json.dumps(dict(status=r["status"],output=str(output),report=pin(file_bytes(output/"LOCAL_CHECK_REPORT.json"))),sort_keys=True))
if __name__=="__main__":main()
