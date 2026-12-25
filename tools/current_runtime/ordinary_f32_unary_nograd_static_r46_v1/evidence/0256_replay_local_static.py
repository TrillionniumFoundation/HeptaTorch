#!/usr/bin/env python3
"""Replay the local unary/nograd static increment, without running any admission or build."""
import argparse,ast,base64,copy,hashlib,json,os,re,stat,sys,types
from pathlib import Path
sys.dont_write_bytecode=True
SCOPE="tools/current_runtime/ordinary_f32_unary_nograd_static_r46_v1"
NAMES=("half_neg_previous_unary","native_softmin_protocol_nograd_neg")
HELPER="capacity_f32_unary_nograd_body_r46_v1"
EXPECTED_CODE={
 "code/TRANSFORM.py":(4047,"b8da2656f71bc9682db9c019e6be9aab96486ac2637a68079d7404a8420cf737"),
 "code/INDEPENDENT_VERIFIER.py":(11633,"8d6d6edf3907f479efc1335d96a939260bc41acca1443d9694ce09a2d9f05709"),
 "code/INDEPENDENT_GUARD_VERIFIER.py":(7995,"5b0193c053167c84ec00e23e7e4ddbc606be1fe0bbf818d9bfa5923c825be371"),
 "code/SECOND_INDEPENDENT_CHECKER.py":(16642,"3feea853e82bf26c0c780bf75fe85d0fb1a30a663cf5d2847702aa24efd2ac36"),
 "code/ORIGINAL_CFG_PARSER.py":(24406,"00cd2ef1b320e7f02b37a517e53fef01e2cf8d65e52269ba372da681e21ad1cb"),
 "code/ORIGINAL_TYPED_PARSER.py":(15677,"1693715895a941171c6ba642d7d4f69fe65cc14f6d9b82e49e04682ba3c226d3")}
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
 assert lock["schema"]=="r46-local-static-unary-nograd-v1"and lock["scope"]==SCOPE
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
 G=module(blobs["code/TRANSFORM.py"].decode(),"original_unary_transform")
 V=module(blobs["code/INDEPENDENT_VERIFIER.py"].decode(),"original_unary_verifier")
 GV=module(blobs["code/INDEPENDENT_GUARD_VERIFIER.py"].decode(),"original_unary_guard_verifier")
 T=module(blobs["code/ORIGINAL_CFG_PARSER.py"].decode(),"original_cfg_parser")
 I=module(blobs["code/ORIGINAL_TYPED_PARSER.py"].decode(),"original_typed_parser")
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
 scope=evidence("creator_complete_scope");guard_bodies={}
 for n,row in scope["whole_existing_guards_and_callers"].items():
  b=blobs["context/guards/"+n+".hepta"];assert b==row["whole_body"].encode()and pin(b)==row["pin"]
  guard_bodies[n]=b.decode()
 abi=json.loads(blobs["context/CALLED_ABI.json"]);signatures={}
 for name,row in abi["calls"].items():
  actual_name,sig=declaration(row["whole_declaration"]);assert actual_name==name
  assert [[x.decode()for x in part]for part in sig]==row["signature"];signatures[name]=sig
 for name,body in{**before,**guard_bodies,HELPER:helper}.items():
  actual_name,sig=declaration(I.parse_whole(body)["header"]);assert actual_name==name
  if name in signatures:assert signatures[name]==sig
  signatures[name]=sig
 all_bodies=list(before.values())+list(after.values())+[helper]+list(guard_bodies.values())
 required={o["attrs"]["function"]for body in all_bodies for b in I.parse_whole(body)["blocks"].values()for o in b["ops"]if o["op"]=="call"}
 assert set(abi["calls"])==required-{HELPER}and required<=set(signatures)
 effect=V.verify(I,T,G,before,after,helper,signatures)
 assert enc(effect)==raw_evidence("creator_effect_proof")
 assert effect["mode_domain_exhaustive_zero_or_nonzero"]and effect["no_nonzero_representative_used"]and effect["all_helper_blocks_covered"]
 assert sum(len(x["all_body_blocks_related"])for x in effect["functions"].values())==12
 assert sum(len(x["arbitrary_zero_nonzero_prefix_cases"])for x in effect["functions"].values())==20
 assert len(effect["helper_typed_CFG"]["blocks"])==8
 assert effect["all_original_grad_reads_retained_even_when_unused"]and effect["original_allocation_error_branch_and_record_vs_direct_return_preserved"]
 assert effect["original_tget_unary_value_put4_order_preserved"]
 guard=GV.verify(I,V,guard_bodies,signatures)
 assert enc(guard)==raw_evidence("creator_self_guard_proof")
 assert [len(guard[k])for k in("terror_all_status_zero_nonzero_cases","valid_full_eight_return_partitions","valid_f32_full_four_return_partitions")]==[2,8,4]
 assert guard["no_nonzero_representative_or_dtype_name_inference"]
 context=evidence("creator_existing_context_replay");context_receipts={}
 assert set(context)==set(NAMES)
 for n in NAMES:
  row=context[n];original=row["original_complete_context"];common=blobs["functions/context/common4392/"+n+".hepta"].decode()
  assert common==original["whole_common"]and before[n]==original["whole_frozen"]
  if original["identity"]:
   assert n==NAMES[0]and common==before[n]and row["replayed_original_six_stages"]is None
   context_receipts[n]=dict(identity=True,common=pin(common.encode()),frozen=pin(before[n].encode()))
  else:
   assert n==NAMES[1]
   projected,proof=T.full_local_cfg_projection(common)
   assert projected==before[n]and enc(proof)==enc(row["replayed_original_six_stages"])
   assert original["existing_complete_context"]["whole_before"]==common and original["existing_complete_context"]["whole_after"]==before[n]
   context_receipts[n]=dict(identity=False,common=pin(common.encode()),frozen=pin(projected.encode()),effect=pin(enc(proof)))
 independent=evidence("independent_report");fulltree=evidence("independent_complete_two_parent_inverse");delta=evidence("creator_full_delta")
 whole_inverse=evidence("creator_complete_double_parent_inverse")
 assert independent["functions"]==delta["functions"]==fulltree["final_functions"]==4397
 assert independent["external_calls"]==delta["external_calls"]==fulltree["final_external_calls"]==24161
 assert independent["all_original_old_ABIs_owners_imports_DAG_and14_limits_preserved"]
 assert independent["no_source_admission_or_ancestor_execution"]and independent["no_cold_or_native_or_Torch_execution"]and independent["no_capacity_or_behavior_qualification"]
 assert fulltree["all14_limits"]==lock["original_14_limits"]and len(fulltree["source82"])==82 and len(fulltree["client14"])==14
 assert fulltree["source82"]==delta["final82"]and fulltree["client14"]==delta["client14"]
 assert fulltree["all_4396_old_ABI_owner_unchanged"]and fulltree["unchanged_4394_other_bodies"]and fulltree["unchanged_63_other_units"]
 assert fulltree["both_parent82_14_forward_reverse_repeated_exact"]and fulltree["base_common_roundtrip_exact"]and fulltree["all_typed_imports_identical"]
 assert fulltree["owner"]=="scan3920v1_05"and fulltree["old_changed"]==list(NAMES)and fulltree["added"]==[HELPER]
 assert {k:fulltree["whole_parent_inverses"][k]for k in("bytes","sha256")}==index["roles"]["creator_complete_double_parent_inverse"]["original"]
 assert len(whole_inverse["frozen_V8_NLL4396"]["source82"])==len(whole_inverse["actual_common4392"]["source82"])==82
 assert len(whole_inverse["frozen_V8_NLL4396"]["clients14"])==len(whole_inverse["actual_common4392"]["clients14"])==14
 for n in NAMES:
  row=delta["stage"]["changed_functions"][n]
  assert row["whole_before"]==before[n]and row["whole_after"]==after[n]and row["owner"]=="scan3920v1_05"
 assert delta["stage"]["added_functions"][HELPER]["whole"]==helper and delta["current_common_prior_deficit_bytes"]==86016
 assert delta["new_machine_image"]is None and delta["no_machine_code_or_image_savings_claim"]
 assert delta["whole4396_old_ABIs_owners_preserved"]and delta["all14_clients_whole_bytes_identical"]and delta["all_original_imports_DAG_and14_limits_preserved"]
 caller_rows={}
 for name,row in scope["complete_actual_callers"].items():
  if name==HELPER:
   assert set(row["after"])=={"scan3920v1_05::"+n for n in NAMES}
   assert all(r["call_count"]==1 for r in row["after"].values());continue
  assert row["before"]==row["after"]
  for key,z in row["complete_actual_callers"].items():
   b=blobs["context/callers/"+key.replace("::","__")+".hepta"]
   assert b==z["whole_body"].encode()and z["all_bytes_unchanged"]
   count=b.count(('{"function":"'+name+'"}').encode());assert count==z["call_count"]
   caller_rows[key]=dict(target=name,count=count,whole=pin(b))
 assert set(caller_rows)=={"silu_inplace_f32_forward_v1::wide_neg_previous_unary","scan3920v1_19::native_softmin_protocol_mode"}
 assert sorted(x["count"]for x in caller_rows.values())==[1,1]
 IV=module(blobs["code/SECOND_INDEPENDENT_CHECKER.py"].decode(),"second_independent_unary_checker")
 independent_proof=plain(IV.verify(I,before,after,helper,guard_bodies,signatures))
 assert enc(independent_proof)==raw_evidence("independent_effect_guard_proof")
 ie=independent_proof["body"];ig=independent_proof["guards"]
 assert set(ie["functions"])==set(NAMES)and ie["helper_whole"]==helper
 assert sum(len(x["cutpoints"])for x in ie["functions"].values())==12 and len(ie["all_eight_helper_blocks_covered"])==8
 for n,row in ie["functions"].items():
  assert row["whole_before"]==before[n]and row["whole_after"]==after[n]and len(row["cutpoints"])==6 and row["prefix"]["case_count"]==10
  assert row["mode_domain"]==([[0,0]]if n==NAMES[0]else[[1,2**64-1]])and row["fixed_literal"]==(0 if n==NAMES[0]else 1)
 assert [len(ig[k])for k in("terror_two_partitions","valid_eight_partitions","valid_f32_four_partitions")]==[2,8,4]
 assert ig["no_float_computation_or_sample_execution"]and len(ig["raw_word_loop_bounded_induction"])==8
 root_receipt=evidence("root_acceptance")
 assert root_receipt["status"]=="ACCEPTED_STATIC_ONLY_SELF_GUARDED_F32_UNARY_NOGRAD_WHOLE_LOOP_SHARING"
 assert(root_receipt["functions"],root_receipt["units"],root_receipt["external_calls"],root_receipt["original_body_cutpoints"],root_receipt["helper_blocks"],root_receipt["prefix_partitions_each"],root_receipt["guard_partitions"])==(4397,64,24161,12,8,10,14)
 assert root_receipt["no_source_or_ancestor_or_cold_execution"]and root_receipt["no_machine_or_behavior_qualification"]
 assert root_receipt["retained_common_deficit_bytes"]==86016
 assert {k:root_receipt["controller"][k]for k in("bytes","sha256")}==index["roles"]["root_controller"]["original"]
 hist=json.loads(blobs["HISTORY.json"]);qualification=json.loads(blobs["QUALIFICATION.json"])
 assert hist["original_failures_preserved"]and hist["independent_reviewer_failure_preserved"]and hist["root_full_acceptance_preserved"]
 assert len(hist["jobs"])==11 and sorted(x["exit_code"]for x in hist["jobs"].values())==[0,0,0,0,0,0,0,0,0,1,1]
 assert hist["packaging_failures_separate_from_original_jobs"]and len(hist["packaging_failures"])==1 and hist["packaging_failures"][0]["exit_code"]==1
 assert hist["preparation_failures_separate_from_original_jobs"]and len(hist["preparation_failures"])==1 and hist["preparation_failures"][0]["exit_code"]==1
 recovered=evidence("original_intake_full_page_recovery")
 assert recovered["original_archive"]["pages_complete"]is False and recovered["original_pages_complete_false_preserved"]
 assert recovered["original_complete_pagination_verifier_unchanged"]and recovered["original_archived_and_current_durable_six_files_equal"]
 assert recovered["pages"]==79 and recovered["stdout_bytes"]==1289494 and recovered["stderr_bytes"]==0
 assert recovered["last_stdout_eof"]and recovered["last_stderr_eof"]
 repair=evidence("publication_v1_v2_repair_inverse")
 assert repair["original_pagination_gate_unchanged"]and repair["all_eleven_projection_functions_unchanged"]
 assert repair["complete_pagination_verifier_whole_before"]==repair["complete_pagination_verifier_whole_after"]
 assert repair["no_original_job_reexecution"]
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
 report=dict(status="PASS_LOCAL_STATIC_UNARY_NOGRAD_REPLAY",
  check_name="local_unary_nograd_whole_function_and_symbolic_effect_replay_v1",
  local_scope_only=True,package_members_verified=len(expected),original_transform_verifiers_and_parsers_exact=True,whole_before_after_helper_exact=True,
  complete_original_effect_and_inverse_and_guard_bytes_reproduced=True,second_independent_checker_and_complete_proof_bytes_reproduced=True,
  cutpoints=12,helper_blocks=8,prefix_partitions=20,guard_partitions=14,
  all_u64_zero_nonzero_modes=True,arbitrary_opaque_results=True,mode_carried_unchanged_on_all_loop_edges=True,all_called_ABIs_checked=len(required),
  complete_actual_callers=caller_rows,existing_common_context_replayed=context_receipts,
  prior_complete_tree_receipts_bound=dict(functions=4397,units=64,external_calls=24161,source_files=82,clients=14,old_ABIs_owners=4396,parent_trees=2),
  original_partial_archive_preserved_and_new_full79_API_pages_bound=True,packaging_v1_failure_preserved=True,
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
