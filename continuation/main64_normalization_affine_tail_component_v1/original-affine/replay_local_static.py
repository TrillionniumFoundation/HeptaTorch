#!/usr/bin/env python3
"""Replay the local LayerNorm/BatchNorm affine-tail static increment, without running admission or builds."""
import argparse,ast,base64,copy,hashlib,json,os,re,stat,sys,types
from pathlib import Path
sys.dont_write_bytecode=True
SCOPE="tools/current_runtime/ordinary_f32_normalization_affine_tail_static_r46_v1"
NAMES=("layernorm","batchnorm_eval")
HELPER="capacity_f32_normalization_affine_tail_r46_v1"
ROOT_ACCEPTANCE_EXPECTED=json.loads("{\"all_raw_uint64_and_physical_identity_fields_preserved\":true,\"clients\":14,\"external_calls\":24164,\"functions\":4397,\"guard_partitions\":14,\"helper_blocks\":11,\"input_self_guard_cases\":[2,2],\"new_helpers\":1,\"no_machine_or_behavior_qualification\":true,\"no_source_or_ancestor_or_cold_execution\":true,\"old_ABIs_owners_preserved\":4396,\"old_changed\":2,\"original_body_cutpoints\":10,\"rank_re_read_cases\":[2,2],\"required_or_optional_vector_guard_sites\":[2,4],\"retained_common_deficit_bytes\":86016,\"source_files\":82,\"source_static_hia_only\":true,\"status\":\"ACCEPTED_STATIC_ONLY_SELF_GUARDED_F32_NORMALIZATION_AFFINE_TAIL_SHARING\",\"unchanged_other_bodies\":4394,\"unchanged_other_units\":63,\"units\":64,\"vector_guard_cases\":8}")
EXPECTED_CODE={
 "code/FLAT_METADATA.py":(5988,"1dd6d876c69ac035a1353680e5e233ce4826602a76ec73552a76b06d0271c574"),
 "code/TRANSFORM.py":(5307,"019370aa07152dfeae56483e5a06eda8eea38f0266cd304d74c3612167d05c18"),
 "code/INDEPENDENT_VERIFIER.py":(16203,"56d3d5ff1e3af20e3f0001b454ad1def5f42486f47cd50679b4a519357be341f"),
 "code/INDEPENDENT_GUARD_VERIFIER.py":(8322,"a303d9acdf9f543f642ed3d81bca54e18df36b5b546ba349331006b9f087bf2d"),
 "code/SECOND_INDEPENDENT_CHECKER.py":(27475,"7b08300ad7fc5b93f713d953044bd32bb1dcac6f3e4a777a4b9bd02e43c651d1"),
 "code/SYMBOLIC_TYPED_SEGMENT_ENGINE.py":(15882,"891a2949d552d3a762b5a696534c6c096cb1a0f983a56ee4ee5cc2c606a86ec7"),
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
 assert ROOT_ACCEPTANCE_EXPECTED is not None,"root acceptance binding is pending"
 lock=json.loads(file_bytes(root/"LOCK.json"))
 assert lock["schema"]=="r46-local-static-normalization-affine-v1"and lock["scope"]==SCOPE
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
 FM=module(blobs["code/FLAT_METADATA.py"].decode(),"complete_flat_metadata_transport")
 flat_manifest=json.loads(blobs["FLAT_METADATA_MANIFEST.json"]);assert flat_manifest["schema"]==FM.SCHEMA
 reconstructed={}
 for role,z in index["roles"].items():
  if "representation"not in z:continue
  assert z["representation"]==FM.SCHEMA
  path=z["public_path"];graph=blobs[path];assert pin(graph)==z["public"]
  complete=FM.decode_flat(json.loads(graph));assert pin(complete)==z["reconstructed_public"]
  if path in reconstructed:assert reconstructed[path]==complete
  reconstructed[path]=complete
  receipt=flat_manifest["records"][path]
  assert receipt["public_graph"]==pin(graph)and receipt["reconstructed_public"]==pin(complete)
  assert receipt["nodes"]==len(json.loads(graph)["nodes"])
 assert set(reconstructed)==set(flat_manifest["records"])
 assert flat_manifest["original_metadata_complete"]and flat_manifest["no_pin_only_replacement"]
 assert flat_manifest["eleven_projection_functions_and_depth20_unchanged"]
 def raw_evidence(role):
  z=index["roles"][role];b=blobs[z["public_path"]];assert pin(b)==z["public"]
  return reconstructed[z["public_path"]]if "representation"in z else b
 def evidence(role):return json.loads(raw_evidence(role))
 G=module(blobs["code/TRANSFORM.py"].decode(),"original_normalization_affine_transform")
 V=module(blobs["code/INDEPENDENT_VERIFIER.py"].decode(),"original_normalization_affine_verifier")
 GV=module(blobs["code/INDEPENDENT_GUARD_VERIFIER.py"].decode(),"original_normalization_affine_guard_verifier")
 E=module(blobs["code/SYMBOLIC_TYPED_SEGMENT_ENGINE.py"].decode(),"unchanged_symbolic_segment_engine")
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
 made,made_helper,inverse=G.transform(I,before)
 assert made==after and made_helper==helper
 assert enc(inverse)==raw_evidence("creator_transform_whole_inverse")
 assert tuple(inverse["names"])==NAMES and inverse["helper"]==HELPER and inverse["whole_helper"]==helper
 for n in NAMES:
  row=inverse["records"][n]
  assert row["whole_before"]==before[n]and row["whole_after"]==after[n]and row["whole_forward_reverse_exact"]
  assert row["whole_retained_prefix"]+row["whole_original_tail"]+"end\n"==before[n]
  assert row["whole_retained_prefix"]+row["whole_new_tail"]+"end\n"==after[n]
  assert I.parse_whole(before[n])["header"]==I.parse_whole(after[n])["header"]
 scope=evidence("creator_complete_scope");independent_scope=evidence("independent_complete_scope");guard_bodies={}
 guard_keys=set(["dptr","f64selection_state_word_v1","r43_local_getw_alpha_f64_partition_r39_v1","r43_local_getw_scan3920v1_19","rankn_previous_valid","tensor_dtype","terror","valid","valid_f32","vector_shape"])
 qualified="scan3920v1_22::softmin_protocol_previous_command";rows=scope["whole_existing_guards_and_callers"]
 assert set(rows)==guard_keys|{qualified}
 caller=rows[qualified]
 assert set(caller)=={"all_bytes_unchanged","call_count","file","typed_ABI","whole","whole_body"}
 assert caller["all_bytes_unchanged"]and caller["call_count"]==1
 cb=blobs["context/callers/scan3920v1_22__softmin_protocol_previous_command.hepta"]
 assert cb==caller["whole_body"].encode()and pin(cb)==caller["whole"]=={k:caller["file"][k]for k in("bytes","sha256")}
 assert pin(cb)==dict(bytes=43175,sha256="444539700c4db83c76c1a5395878394b1c8aa2e7a1552877c7d4c9777ac76501")
 caller_name,caller_abi=declaration(I.parse_whole(cb.decode())["header"])
 assert caller_name=="softmin_protocol_previous_command"and repr(caller_abi)==caller["typed_ABI"]
 for target in NAMES:
  edges=scope["complete_actual_callers"][target]["complete_actual_callers"]
  assert set(edges)=={qualified}and edges[qualified]==caller
  assert independent_scope["actual_callers"][target][qualified]["whole_body"]==caller["whole_body"]
 for n,row in rows.items():
  if n==qualified:continue
  assert n in guard_keys and set(row)=={"owner","pin","typed_ABI","whole_body"}
  b=blobs["context/guards/"+n+".hepta"];assert b==row["whole_body"].encode()and pin(b)==row["pin"]
  guard_bodies[n]=b.decode()
 assert set(guard_bodies)==guard_keys
 all_guard_bodies=dict(guard_bodies)
 assert set(independent_scope["whole_guards"])==set(guard_bodies)
 for n,text in independent_scope["whole_guards"].items():
  b=blobs["context/guards/"+n+".hepta"];assert b==text.encode()
  assert pin(b)=={k:independent_scope["guard_pins"][n][k]for k in("bytes","sha256")}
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
 effect=V.verify(I,E,G,before,after,helper,signatures)
 assert enc(effect)==raw_evidence("creator_effect_proof")
 assert effect["no_nonzero_representative_used"]and effect["all_helper_blocks_covered"]
 assert effect["original_tail_cutpoints"]==10 and effect["helper_blocks"]==11
 assert sum(len(x["body_cutpoint_relations"])for x in effect["functions"].values())==10
 assert len(effect["covered_helper_blocks"])==11 and effect["helper_whole"]==helper
 for n,row in effect["functions"].items():
  assert row["whole_before"]==before[n]and row["whole_after"]==after[n]and row["whole_helper"]==helper
  assert row["mode_domain"]==("all_u64_zero"if n==NAMES[0]else"all_u64_nonzero")
  assert row["literal_wrapper_mode"]==(0 if n==NAMES[0]else 1)
  assert row["prefix_guard"]["input_guard_domain"]==["zero","all_nonzero"]
  assert len(row["prefix_guard"]["rank_partitions"])==2
  assert row["original_allocation_failure_and_math_return_paths_unmodified"]
 for key in("all_ordered_tensor_and_view_calls_preserved",
  "arbitrary_mutbuf_and_all_u64_data_including_zero_opaque_returns",
  "batchnorm_exact_layout_literal_one_and_layer_literal_zero",
  "layernorm_never_executes_BatchNorm_channel_views",
  "no_added_checked_arithmetic_or_floating_point_calculation"):assert effect[key]
 vector=V.vector_shape_proof(I,E,guard_bodies["vector_shape"],signatures)
 assert enc(vector)==raw_evidence("creator_vector_shape_guard_proof")
 assert len(vector["full_eight_partition_cases"])==8
 assert vector["exact_success_requires_own_F32_guard_rank_one_and_original_requested_length"]
 guard=GV.verify(I,E,guard_bodies,signatures)
 assert enc(guard)==raw_evidence("creator_self_guard_proof")
 assert [len(guard[k])for k in("terror_all_status_zero_nonzero_cases","valid_full_eight_return_partitions","valid_f32_full_four_return_partitions")]==[2,8,4]
 assert guard["no_nonzero_representative_or_dtype_name_inference"]
 context=evidence("creator_existing_context_replay");context_receipts={}
 assert set(context)==set(NAMES)
 for n in NAMES:
  row=context[n];common=blobs["functions/context/common4392/"+n+".hepta"].decode()
  assert common==row["whole_actual_common"]and before[n]==row["whole_frozen_4396"]
  assert row["original_complete_map_forward_and_inverse_replayed"]and row["inherited_context_qualification_not_replaced_by_new_transform"]
  assert row==independent_scope["context"][n]
  assert not row["whole_identity"]and common!=before[n]
  old=row["existing_complete_context"]
  assert old["whole_before"]==common and old["whole_after"]==before[n]
  assert old["before"]==pin(common.encode())and old["after"]==pin(before[n].encode())
  context_receipts[n]=dict(identity=False,common=pin(common.encode()),frozen=pin(before[n].encode()),
   sealed_complete_context_forward_and_inverse_bound=True,ancestor_gate_reexecuted=False)
 independent=evidence("independent_report");fulltree=evidence("independent_complete_two_parent_inverse");delta=evidence("creator_full_delta")
 whole_inverse=evidence("creator_complete_double_parent_inverse")
 assert independent["functions"]==delta["functions"]==fulltree["full_source_summary"]["functions"]==4397
 assert independent["external_calls"]==delta["external_calls"]==delta["stage"]["external_calls"]==24164
 assert independent["no_source_admission_or_ancestor_gate_or_cold_or_native_or_Torch_execution"]and independent["no_machine_or_behavior_qualification"]
 assert fulltree["limits"]==lock["original_14_limits"]and len(fulltree["current82"])==82 and len(fulltree["clients14"])==14
 assert fulltree["current82"]==delta["final82"]and fulltree["clients14"]==delta["client14"]
 assert fulltree["old4396_ABI_owner_all_preserved"]and fulltree["other63_units_whole_equal"]and fulltree["imports_unchanged"]
 assert fulltree["changed_only"]==list(NAMES)and fulltree["new_only"]==HELPER
 assert {k:fulltree["complete_both_inverses"][k]for k in("bytes","sha256")}==index["roles"]["creator_complete_double_parent_inverse"]["original"]
 assert len(whole_inverse["frozen_V8_NLL4396"]["source82"])==len(whole_inverse["actual_common4392"]["source82"])==82
 assert len(whole_inverse["frozen_V8_NLL4396"]["client14"])==len(whole_inverse["actual_common4392"]["client14"])==14
 assert delta["stage"]["whole82_14_inverse_exact"]and delta["remaining4394_functions_whole_bytes_identical"]and delta["other63_units_whole_bytes_identical"]
 for n in NAMES:
  row=delta["stage"]["changed_functions"][n]
  assert row["whole_before"]==before[n]and row["whole_after"]==after[n]and row["owner"]=="scan3920v1_19"
 assert delta["stage"]["added_functions"][HELPER]["whole"]==helper and delta["current_common_prior_deficit_bytes"]==86016
 assert delta["new_machine_image"]is None and delta["no_machine_code_or_image_savings_claim"]
 assert delta["whole4396_old_ABIs_owners_preserved"]and delta["all14_clients_whole_bytes_identical"]and delta["all_original_imports_DAG_and14_limits_preserved"]
 assert fulltree["all64_unit_capacities"]==delta["unit_capacities"]
 for row in fulltree["all64_unit_capacities"].values():
  assert row["signatures"]<=lock["original_14_limits"]["functions"]and row["instructions"]<=lock["original_14_limits"]["instructions"]
  assert row["blocks"]<=lock["original_14_limits"]["blocks"]and row["source_bytes"]<=lock["original_14_limits"]["source_bytes"]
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
   caller_rows[key+"->"+name]=dict(caller=key,target=name,count=count,whole=pin(b))
 assert set(caller_rows)=={"scan3920v1_22::softmin_protocol_previous_command->"+n for n in NAMES}
 assert sorted(x["count"]for x in caller_rows.values())==[1,1]
 assert scope["mixed_upper_dispatcher_entire_bytes_unchanged"]
 assert scope["no_generic_F64_geometry_or_high_rank_implementation_changed"]
 Z=module(blobs["code/SECOND_INDEPENDENT_CHECKER.py"].decode(),"second_independent_normalization_affine_checker")
 independent_proof=plain(Z.verify(I,before,after,helper,all_guard_bodies,signatures))
 assert enc(independent_proof)==raw_evidence("independent_effect_guard_proof")
 body=independent_proof["body"];assert body["cutpoints"]==10 and body["helper_blocks"]==11 and len(body["helper_blocks_covered"])==11
 assert set(body["functions"])==set(NAMES)and body["whole_helper"]==helper
 for n,row in body["functions"].items():
  assert row["whole_before"]==before[n]and row["whole_after"]==after[n]and row["whole_inverse_verified"]
  assert len(row["prefix"]["input_self_guard_cases"])==len(row["prefix"]["rank_re_read_cases"])==2
  assert len(row["prefix"]["vector_calls"])==(2 if n==NAMES[0]else 4)
  assert row["mode_domain"]==([[0,0]]if n==NAMES[0]else[[1,2**64-1]])
 assert [len(independent_proof["guards"][k])for k in("terror_two_partitions","valid_eight_partitions","valid_f32_four_partitions")]==[2,8,4]
 assert len(independent_proof["vector"]["cases"])==8
 assert independent_proof["vector"]["whole_body"]==guard_bodies["vector_shape"]
 root_receipt=evidence("root_acceptance")
 for k,v in ROOT_ACCEPTANCE_EXPECTED.items():assert root_receipt[k]==v,("root receipt",k)
 assert {k:root_receipt["controller"][k]for k in("bytes","sha256")}==index["roles"]["root_controller"]["original"]
 hist=json.loads(blobs["HISTORY.json"]);qualification=json.loads(blobs["QUALIFICATION.json"])
 assert hist["original_failures_preserved"]and hist["independent_reviewer_failure_and_repair_preserved"]and hist["root_full_acceptance_preserved"]
 assert len(hist["jobs"])==7 and sorted(x["exit_code"]for x in hist["jobs"].values())==[0,0,0,0,0,0,1]
 assert {k for k,v in hist["jobs"].items()if v["exit_code"]==1}=={"independent_review_v1_failure"}
 assert hist["original_proof_failures"]==0 and hist["independent_failure_type"]=="Original intake expected count 12 versus actual 7; original bytes retained"
 assert len(hist["publication_attempt_failures"])==1
 previous=hist["publication_attempt_failures"][0]
 assert previous["label"]=="publication_v1_failure"and previous["exit_code"]==1 and previous["full_terminal"]
 assert previous["all_six_durable_files_and_full_pages_verified"]and previous["original_static_jobs_and_proof_outcomes_unchanged"]
 assert set(previous["complete_original_durable_files"])=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"}
 for name,entry in previous["complete_original_durable_files"].items():
  raw=blobs[entry["public_path"]];assert pin(raw)==entry["public"]and entry["original"]==previous["original_logs"][name]
 failure=evidence("publication_previous_failure_report")
 assert failure["status"]=="FAIL_LOCAL_STATIC_NORMALIZATION_AFFINE_PUBLICATION"and failure["error_type"]=="KeyError"and failure["error"]=="'pin'"
 assert previous["failure"]==index["roles"]["publication_previous_failure_report"]
 assert qualification["status"]=="STATIC_INCREMENT_ONLY_ROOT_ACCEPTED"and qualification["root_acceptance"]==index["roles"]["root_acceptance"]
 assert not qualification["actual_source_qualification"]and not qualification["cold_qualification"]and not qualification["behavior_qualification"]
 assert qualification["current_common_deficit_bytes"]==86016 and qualification["machine_code_savings"]is None and qualification["image_savings"]is None
 assert not output.exists(),"fresh output required";output.mkdir(parents=True);out={}
 def put(rel,b):
  p=output/safe_rel(rel);p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(b)
  assert file_bytes(p)==b;out[rel]=pin(b)
 for n,body_text in made.items():put("after/"+n+".hepta",body_text.encode())
 put("new/"+HELPER+".hepta",made_helper.encode())
 put("REPLAYED_EFFECT.json",enc(effect));put("REPLAYED_WHOLE_INVERSE.json",enc(inverse));put("REPLAYED_SELF_GUARD.json",enc(guard));put("REPLAYED_VECTOR_SHAPE_GUARD.json",enc(vector))
 put("REPLAYED_SECOND_INDEPENDENT_PROOF.json",enc(independent_proof))
 report=dict(status="PASS_LOCAL_STATIC_NORMALIZATION_AFFINE_REPLAY",
  check_name="local_normalization_affine_whole_function_and_symbolic_effect_replay_v1",
  local_scope_only=True,package_members_verified=len(expected),original_transform_verifiers_and_parsers_exact=True,whole_before_after_helper_exact=True,
  complete_original_effect_and_inverse_and_guard_bytes_reproduced=True,second_independent_checker_and_complete_proof_bytes_reproduced=True,
  complete_metadata_records_reconstructed=len(reconstructed),flat_metadata_encoding=FM.SCHEMA,all_reconstructed_metadata_pins_exact=True,
  cutpoints=10,helper_blocks=11,input_self_guard_cases=[2,2],rank_re_read_cases=[2,2],required_or_optional_vector_guard_sites=[2,4],guard_partitions=14,vector_guard_cases=8,
  all_u64_zero_nonzero_modes=True,arbitrary_opaque_results=True,mode_carried_unchanged_on_all_affine_edges=True,all_called_ABIs_checked=len(required),
  complete_actual_callers=caller_rows,existing_common_context_receipts=context_receipts,
  original_eps_mean_variance_and_optional_affine_view_math_layout_error_order_preserved=True,
  prior_complete_tree_receipts_bound=dict(functions=4397,units=64,external_calls=24164,source_files=82,clients=14,old_ABIs_owners=4396,parent_trees=2),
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
