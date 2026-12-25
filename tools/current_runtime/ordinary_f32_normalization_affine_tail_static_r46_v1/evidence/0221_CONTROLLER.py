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
def audit(event,args):
 if event.startswith(("subprocess.","socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("seal only",event))
 if event=="open":
  p,m,f=args;write_mode=isinstance(f,int)and bool(f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))or isinstance(m,str)and any(c in m for c in"wax+")
  if write_mode:assert isinstance(p,(str,bytes,os.PathLike))and Path(os.fsdecode(p)).absolute().is_relative_to(O)
sys.addaudithook(audit)
def j(e):return json.loads(read(e["path"],e))
def unpack(x):
 if isinstance(x,str):return unpack(json.loads(x))
 if isinstance(x,dict)and"content"in x:
  if x.get("structuredContent")is not None:return x["structuredContent"]
  return json.loads("\n".join(v["text"]for v in x["content"]if v["type"]=="text"))
 return x
def read_pins(value):
 if isinstance(value,dict):
  if {"path","bytes","sha256"}<=set(value)and isinstance(value["path"],str)and value["path"].startswith("/"):read(value["path"],value)
  else:
   for v in value.values():read_pins(v)
 elif isinstance(value,list):
  for v in value:read_pins(v)
def archive_authority(label,live):
 st=unpack(live["status"]);pages=[unpack(v)for v in live["pages"]];job=st["job_id"];nonce=st["launch_nonce"]
 assert st["output_complete"]and st["output_durable"]and st["terminal_publication_confirmed"]and not st["timed_out"]and not st["cancelled"]
 assert st["state"]in("succeeded","failed")and st["exit_code"]==live["expected_exit"]
 raw={n:read(Path(q["job_root"])/job/n)for n in("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json")}
 rq=json.loads(raw["request.json"]);ex=json.loads(raw["exit.json"]);wi=json.loads(raw["exit.witness.json"])
 assert rq["job_id"]==ex["job_id"]==wi["job_id"]==job and rq["launch_nonce"]==ex["launch_nonce"]==wi["launch_nonce"]==nonce
 assert ex["exit_code"]==st["exit_code"]and wi["exit_sha256"]==pin(raw["exit.json"])["sha256"]
 for name in("stdout","stderr"):
  pos=0;chunks=[]
  for page in pages:
   assert page["job_id"]==job;x=page[name];b=bytes.fromhex(x["bytes_hex"])
   assert b.decode()==x["text"]and x["offset"]==pos and x["next_offset"]==pos+len(b)
   assert x["size"]==len(raw[name+".log"]);pos=x["next_offset"];chunks.append(b)
  assert pages[-1][name]["eof"]and b"".join(chunks)==raw[name+".log"]and pos==st["log_bytes"][name]["seen"]==st["log_bytes"][name]["stored"]
  assert st["log_synced"][name]and not st["log_truncated"][name]and st["log_errors"][name]is None
 files={n:put(O/"authorities"/label/n,b)for n,b in raw.items()}
 status=put(O/"authorities"/label/"STATUS.json",enc(st));pagepin=put(O/"authorities"/label/"PAGES.json",enc(pages))
 record=dict(job_id=job,launch_nonce=nonce,expected_exit=live["expected_exit"],complete_six_files=files,status=status,pages=pagepin,full0=st["exit_code"]==0,full_terminal=True,all_pages_and_durable_streams_equal=True)
 return record,raw,rq
try:
 original=read(q["template"]["path"],q["template"]).decode();marker=original.index("\ntry:\n")+1
 assert original[:marker]==q["program"][:marker]
 old_suffix=original[marker:];new_suffix=q["program"][marker:]
 assert original[:marker]+new_suffix==q["program"]and q["program"][:marker]+old_suffix==original
 template_inverse=put(O/"SEAL_TEMPLATE_COMPLETE_INVERSE.json",enc(dict(parent=q["template"],whole_before=original,whole_after=q["program"],common_complete_prefix=original[:marker],old_suffix=old_suffix,new_suffix=new_suffix,all_six_file_authority_and_exact_page_checks_unchanged=True)))
 R=j(q["report"]);assert R["status"]=="PASS_STATIC_ONLY_SELF_GUARDED_F32_NORMALIZATION_AFFINE_TAIL_SHARING"
 assert R["functions"]==4397 and R["external_calls"]==24164 and R["no_source_cold_native_or_Torch"]and R["no_machine_capacity_claim"]
 read_pins(R)
 for p,e in j(R["all_inputs"]).items():read(p,e);assert watch[p]==e
 C=read(R["controller"]["path"],R["controller"]);Q=j(R["request"]);D=j(R["full_delta"]);P=j(R["complete_double_parent_inverse"])
 assert D["whole4396_old_ABIs_owners_preserved"]and D["all14_clients_whole_bytes_identical"]and D["no_candidate_source_tree_written"]
 assert len(D["final82"])==82 and len(D["client14"])==14 and len(P["frozen_V8_NLL4396"]["changed_functions"])==2 and len(P["frozen_V8_NLL4396"]["added_functions"])==1
 T=j(R["transform_whole_inverse"]);E=j(R["effect_proof"]);G=j(R["self_guard_proof"]);S=j(R["complete_scope"]);VG=j(R["vector_shape_guard_proof"])
 assert E["original_tail_cutpoints"]==10 and E["helper_blocks"]==11 and E["all_helper_blocks_covered"]and E["no_nonzero_representative_used"]
 assert len(G["valid_full_eight_return_partitions"])==8 and len(G["valid_f32_full_four_return_partitions"])==4 and len(G["terror_all_status_zero_nonzero_cases"])==2
 assert len(VG["full_eight_partition_cases"])==8 and VG["exact_success_requires_own_F32_guard_rank_one_and_original_requested_length"]
 for n,row in T["records"].items():
  assert row["whole_before"].encode()==read(R["whole_functions"]["before"][n]["path"],R["whole_functions"]["before"][n])
  assert row["whole_after"].encode()==read(R["whole_functions"]["after"][n]["path"],R["whole_functions"]["after"][n])
  assert E["functions"][n]["whole_before"]==row["whole_before"]and E["functions"][n]["whole_after"]==row["whole_after"]
  assert row["whole_retained_prefix"]+row["whole_original_tail"]+"end\n"==row["whole_before"]
  assert row["whole_retained_prefix"]+row["whole_new_tail"]+"end\n"==row["whole_after"]
 assert T["whole_helper"].encode()==read(R["whole_functions"]["new"][T["helper"]]["path"],R["whole_functions"]["new"][T["helper"]])
 assert set(S["complete_actual_callers"][T["helper"]]["after"])=={"scan3920v1_19::"+n for n in T["names"]}
 IR=j(R["original_intake"]);read_pins(IR)
 for p,e in j(IR["all_inputs"]).items():read(p,e);assert watch[p]==e
 IC=read(IR["controller"]["path"],IR["controller"]);IQ=j(IR["request"])
 authorities={}
 for label,live in q["live"].items():
  a,raw,rq=archive_authority(label,live);authorities[label]=a;inp=json.loads(raw["stdin.bin"])
  if label=="new_static_proof":
   assert rq["args"]==["-I","-B","-S","-c",C.decode()]
   assert inp["program"].encode()==C and {k:v for k,v in inp.items()if k!="program"}==Q
   out=json.loads(raw["stdout.log"].splitlines()[-1]);assert out["result"]["report"]==q["report"]
  elif label=="original_intake":
   assert rq["args"]==["-I","-B","-S","-c",IC.decode()]
   assert inp["program"].encode()==IC and {k:v for k,v in inp.items()if k!="program"}==IQ
   out=json.loads(raw["stdout.log"].splitlines()[-1]);assert out["report"]==R["original_intake"]
  else:raise AssertionError(("unexpected original job",label))
 assert len(authorities)==2 and all(a["expected_exit"]==0 for a in authorities.values())
 ap=put(O/"AUTHORITIES.json",enc(authorities))
 scope=dict(only_old_functions=T["names"],new_helper=T["helper"],same_owner="scan3920v1_19",
  actual_source_cold_native_Torch_qualification=False,current_common_prior_deficit_bytes=D["current_common_prior_deficit_bytes"],
  HIA_instruction_delta=R["owner_after"]["instructions"]-R["owner_before"]["instructions"],HIA_external_call_delta=R["external_calls"]-24165,
  HIA_block_delta=R["owner_after"]["blocks"]-R["owner_before"]["blocks"],source_byte_delta=R["owner_after"]["source_bytes"]-R["owner_before"]["source_bytes"],
  new_helper_signature_count=1,only_static_counts_not_machine_image_or_behavior_savings=True,
  original_mean_variance_eps_validation_and_affine_vector_guards_unchanged=True,
  original_BatchNorm_channel_view_and_LayerNorm_direct_weight_bias_order_preserved=True,
  all_zero_or_nonzero_mode_and_all_opaque_results_arbitrary=True,no_binary_reduce_unary_gather_nanprelu_composition=True)
 sp=put(O/"QUALIFICATION_SCOPE.json",enc(scope));finish_watch();ip=put(O/"ALL_INPUTS.json",enc(watch))
 H=dict(status="SEALED_STATIC_SELF_GUARDED_F32_NORMALIZATION_AFFINE_TAIL_SHARING",report=q["report"],controller=R["controller"],request=R["request"],
  transform=R["transform"],independent_verifier=R["independent_verifier"],independent_guard_verifier=R["independent_guard_verifier"],symbolic_segment_engine=R["symbolic_segment_engine"],typed_parser=R["typed_parser_readbuf"],
  all_whole_functions=R["whole_functions"],effect_proof=R["effect_proof"],self_guard=R["self_guard_proof"],vector_shape_guard=R["vector_shape_guard_proof"],complete_scope=R["complete_scope"],
  complete_double_parent_inverse=R["complete_double_parent_inverse"],full_delta=R["full_delta"],whole_transform_inverse=R["transform_whole_inverse"],
  controller_template_inverse=R["controller_template_inverse"],request_template_inverse=R["request_template_inverse"],guard_owner_wording_inverse=R["guard_verifier_wording_inverse"],typed_parser_inverse=R["typed_parser_whole_inverse"],
  original_scope=R["original_scope"],original_intake=R["original_intake"],original_intake_history=R["original_intake_history"],
  authorities=ap,original_jobs=2,original_failures=0,new_proof_failures=0,pre_dispatch_only_corrections=Q["pre_dispatch_only_corrections"],
  qualification_scope=sp,preserved_NLL_and_client14=R["preserved_public_components"],proof_inputs=R["all_inputs"],
  seal_controller=cp,seal_request=qp,seal_template_inverse=template_inverse,all_inputs=ip,no_source_cold_native_Torch_or_ancestor_execution=True,no_machine_or_behavior_qualification=True)
 hp=put(O/"HANDOFF.json",enc(H));print(json.dumps(dict(handoff=hp,report=q["report"],authorities=ap,scope=sp,controller=cp,request=qp,all_inputs=ip),sort_keys=True),flush=True)
except Exception as e:
 fp=put(O/"FAILURE.json",enc(dict(status="FAIL_NORMALIZATION_AFFINE_STATIC_SEAL",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),no_source_cold_native_Torch=True)))
 put(O/"FAILURE_INPUTS.json",enc(watch));print(json.dumps(dict(failure=fp),sort_keys=True),file=sys.stderr,flush=True);raise
