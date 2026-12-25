import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);assert p.is_absolute() and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode)and st.st_nlink==1,str(p);ph={k:str(getattr(st,k))for k in F};b=f.read();assert ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F}
 assert ph=={k:str(getattr(p.lstat(),k))for k in F},str(p)
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b;return dict(path=str(p),**pin(b))
def finish_watch():
 for p,v in list(watch.items()):read(p,v)
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
cp=put(O/"CONTROLLER.py",q["program"].encode());qp=put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
def j(e):return json.loads(read(e["path"],e))
def audit(event,args):
 if event.startswith(("subprocess.","socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("seal only",event))
 if event=="open":
  path,mode,flags=args
  writing=(isinstance(mode,str)and any(c in mode for c in"wax+"))or isinstance(flags,int)and bool(flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))
  if writing:assert isinstance(path,(str,bytes,os.PathLike))and Path(path).absolute().is_relative_to(O)
sys.addaudithook(audit)
R=j(q["proof_report"]);P=j(R["full_delta"]);D=Path(q["proof_report"]["path"]).parent
assert R["status"]==P["status"]=="PASS_STATIC_ONLY_SELF_GUARDED_F32_UNARY_NOGRAD_WHOLE_LOOP_SHARING"
assert(R["functions"],R["units"],R["source_files"],R["clients"],R["external_calls"])==(4397,64,82,14,24161)
assert(R["old_changed"],R["new_helpers"],R["old_ABIs_owners_preserved"],R["other_old_whole_bodies_unchanged"],R["other_units_unchanged"])==(2,1,4396,4394,63)
assert R["owner"]=="scan3920v1_05"and R["owner_after"]["signatures"]==208 and R["owner_after"]["instructions"]==7424
assert R["mode_all_u64_zero_nonzero"]and R["original_block_arguments_and_opaque_results_arbitrary"]and R["mode_same_arbitrary_value_carried_on_each_edge"]
assert R["all_original_memory_reads_unary_value_and_record_order_preserved"]and R["original_grad_field_read_allocation_and_terminal_contract_preserved"]
assert R["no_source_cold_native_or_Torch"]and R["no_candidate_tree_written"]and P["new_machine_image"]is None
assert not(D/"not-written").exists()
def refs(x):
 if isinstance(x,dict):
  if {"path","bytes","sha256"}<=set(x):read(x["path"],x)
  for v in x.values():refs(v)
 elif isinstance(x,list):
  for v in x:refs(v)
refs(R);refs(P["whole_functions"]);ledger=j(R["all_inputs"]);assert len(ledger)==R["input_count"]
for path,e in ledger.items():read(path,e);assert watch[path]==e
E=j(R["effect_proof"]);G=j(R["self_guard_proof"]);scope=j(R["complete_scope"]);inv=j(R["complete_double_parent_inverse"])
assert E["status"]=="PASS_TYPED_OPAQUE_UNARY_NOGRAD_WHOLE_LOOP_SHARING_ALL_U64_PARTITIONS"and E["mode_domain_exhaustive_zero_or_nonzero"]and E["no_nonzero_representative_used"]
assert len(E["helper_typed_CFG"]["blocks"])==8 and len(E["functions"])==2 and E["all_helper_blocks_covered"]
assert sorted(len(x["all_body_blocks_related"])for x in E["functions"].values())==[6,6]
assert all(len(x["arbitrary_zero_nonzero_prefix_cases"])==10 for x in E["functions"].values())
for n,row in E["functions"].items():
 assert row["whole_before"].encode()==read(R["whole_functions"]["before"][n]["path"],R["whole_functions"]["before"][n])
 assert row["whole_after"].encode()==read(R["whole_functions"]["after"][n]["path"],R["whole_functions"]["after"][n])
helper=next(iter(R["whole_functions"]["new"].values()));assert all(row["helper_whole"].encode()==read(helper["path"],helper)for row in E["functions"].values())
assert G["status"]=="PASS_EXACT_SELF_F32_RANK0_TO4_GUARD_CLOSURE"and G["no_nonzero_representative_or_dtype_name_inference"]
assert len(G["terror_all_status_zero_nonzero_cases"])==2 and len(G["valid_full_eight_return_partitions"])==8 and len(G["valid_f32_full_four_return_partitions"])==4
assert G["dtype_descriptor_byte_offset"]==576 and G["rank_descriptor_byte_offset"]==0
assert scope["new_helper_only_self_bounded_F32_success_callers"]and scope["mixed_upper_caller_F64_and_reduced_precision_prefixes_entire_bytes_unchanged"]
assert scope["raw_getw_functions_bound_by_true_owner_and_whole_bytes_no_alias_replacement"]
assert inv["frozen_V8_NLL4396"]["source_kind"]=="frozen_static_V8_NLL4396_not_actual_SOURCE_PROOF"
for key in("frozen_V8_NLL4396","actual_common4392"):
 row=inv[key];assert len(row["source82"])==82 and len(row["client14"])==14 and not row["client_deltas"]and row["complete_forward_and_inverse"]
artifacts={}
for label,root in q["artifact_roots"].items():
 root=Path(root);rows={}
 for p in sorted(root.rglob("*")):
  assert not p.is_symlink()
  if p.is_dir():continue
  b=read(p);rows[p.relative_to(root).as_posix()]=dict(path=str(p),**pin(b))
 artifacts[label]=rows
assert "FAILURE.json"not in artifacts["proof_v1"]
template=j(R["controller_template_inverse"]);work=template["whole_before"]
for e in template["edits"]:assert work.count(e["before"])==e["count"];work=work.replace(e["before"],e["after"])
assert work==template["whole_after"]==read(D/"CONTROLLER.py").decode()
for e in reversed(template["edits"]):assert work.count(e["after"])==e["count"];work=work.replace(e["after"],e["before"])
assert work==template["whole_before"]
gfix=j(R["guard_verifier_wording_inverse"])
assert gfix["whole_before"].count(gfix["before"])==1 and gfix["whole_before"].replace(gfix["before"],gfix["after"])==gfix["whole_after"]==read(R["independent_guard_verifier"]["path"],R["independent_guard_verifier"]).decode()
assert gfix["whole_after"].replace(gfix["after"],gfix["before"])==gfix["whole_before"]
parserrepair=j(q["parser_failure_repair"]);old=parserrepair["original_program"];fixed=parserrepair["fixed_prefix"];new=parserrepair["full_new_program"]
oldline,newline=parserrepair["one_literal_replacement"];assert old.count(oldline)==1 and old.replace(oldline,newline)==fixed
assert fixed.replace(newline,oldline)==old and new.startswith(fixed)
assert new==read(Path(q["artifact_roots"]["extended_intake_v2"])/"CONTROLLER.py").decode()
assert parserrepair["new_request"]==json.loads(read(Path(q["artifact_roots"]["extended_intake_v2"])/"REQUEST.json"))
context=j(scope["existing_common_to_frozen_context"]);assert set(context)==set(R["whole_functions"]["before"])
assert context["half_neg_previous_unary"]["original_complete_context"]["identity"]
assert not context["native_softmin_protocol_nograd_neg"]["original_complete_context"]["identity"]
assert context["native_softmin_protocol_nograd_neg"]["replayed_original_six_stages"]
authorities={}
for row in q["jobs"]:
 role=row["role"];s=json.loads(row["status_raw"]);pages=[json.loads(v)for v in row["pages_raw"]]
 assert s["job_id"]==row["job_id"]and s["launch_nonce"]==row["nonce"]and s["exit_code"]==row["exit"]
 assert s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]and not s["timed_out"]and not s["cancelled"]
 raw={name:read(Path(q["job_root"])/s["job_id"]/name)for name in("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json")}
 req=json.loads(raw["request.json"]);ex=json.loads(raw["exit.json"]);wi=json.loads(raw["exit.witness.json"])
 assert req["job_id"]==ex["job_id"]==wi["job_id"]==s["job_id"]and req["launch_nonce"]==ex["launch_nonce"]==wi["launch_nonce"]==s["launch_nonce"]
 assert ex["exit_code"]==s["exit_code"]and wi["exit_sha256"]==pin(raw["exit.json"])["sha256"]
 for sn in("stdout","stderr"):
  pos=0;chunks=[]
  for page in pages:
   assert page["job_id"]==s["job_id"]
   v=page[sn];b=bytes.fromhex(v["bytes_hex"]);assert b==v["text"].encode()
   assert v["offset"]==pos and len(b)==v["next_offset"]-v["offset"]and v["size"]==len(raw[sn+".log"])
   chunks.append(b);pos=v["next_offset"]
  assert b"".join(chunks)==raw[sn+".log"]and pages[-1][sn]["eof"]
  assert pos==len(raw[sn+".log"])==s["log_bytes"][sn]["stored"]==s["log_bytes"][sn]["seen"]
  assert not s["log_truncated"][sn]and s["log_synced"][sn]and s["log_errors"][sn]is None
 copies={name:put(O/"authorities"/role/name,b)for name,b in raw.items()}
 assert req["args"][3]=="-c";code=req["args"][4].encode();launchq=json.loads(raw["stdin.bin"]);assert launchq["program"].encode()==code
 codepin=put(O/"authorities"/role/"CONTROLLER.py",code)
 status=put(O/"authorities"/role/"STATUS_RAW.json",row["status_raw"].encode())
 pagepins=[put(O/"authorities"/role/("READ_PAGE_"+str(i)+".json"),t.encode())for i,t in enumerate(row["pages_raw"])]
 authorities[role]=dict(job_id=s["job_id"],nonce=s["launch_nonce"],exit_code=s["exit_code"],status=status,pages=pagepins,runtime_files=copies,controller=codepin,all_full_durable_terminal=True)
 if role in q["artifact_roots"]:
  root=Path(q["artifact_roots"][role]);assert read(root/"CONTROLLER.py")==code
  assert json.loads(read(root/"REQUEST.json"))=={k:v for k,v in launchq.items()if k!="program"}
 if role=="proof_v1":
  last=json.loads(raw["stdout.log"].decode().strip().splitlines()[-1]);assert last["result"]["report"]==q["proof_report"]and last["result"]["full_delta"]==R["full_delta"]
 if role=="extended_intake_v1":assert b"SyntaxError: closing parenthesis"in raw["stderr.log"]and not raw["stdout.log"]
assert len(authorities)==4 and {role for role,a in authorities.items()if a["exit_code"]!=0}=={"extended_intake_v1"}
ap=put(O/"AUTHORITIES.json",enc(authorities));op=put(O/"ALL_STATIC_ARTIFACTS_AND_FAILURES.json",enc(artifacts))
hp=put(O/"FAILURES_AND_COMPLETE_REPAIR_INVERSES.json",enc(dict(original_parser_failure=authorities["extended_intake_v1"],complete_parser_controller_and_request_inverse=q["parser_failure_repair"],proposal_controller_template_inverse=R["controller_template_inverse"],guard_verifier_exact_wording_inverse=R["guard_verifier_wording_inverse"],existing_common_to_frozen_context=scope["existing_common_to_frozen_context"],unlaunched_tool_construction_error=q["unlaunched_preparation_note"],no_source_cold_or_behavior_failure_claim=True)))
finish_watch();ip=put(O/"ALL_INPUTS.json",enc(watch))
result=dict(R,status="PASS_SEALED_STATIC_ONLY_SELF_GUARDED_F32_UNARY_NOGRAD_WHOLE_LOOP_SHARING",original_proof_report=q["proof_report"],authorities=ap,all_artifacts=op,complete_failure_history=hp,seal_controller=cp,seal_request=qp,seal_inputs=ip,all_original_raw_uint64_preserved=True,new_source_or_cold_authorization=False,no_behavior_or_machine_capacity_claim=True)
rp=put(O/"REPORT.json",enc(result));hp=put(O/"HANDOFF.json",enc(dict(result,seal_report=rp)))
print(json.dumps(dict(handoff=hp,report=rp,controller=cp,request=qp,authorities=ap,all_inputs=ip),sort_keys=True),flush=True)
