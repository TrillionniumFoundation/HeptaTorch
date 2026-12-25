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
def deny_external(event,args):
 if event.startswith(("subprocess.","socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("seal only",event))
sys.addaudithook(deny_external)
R=j(q["review_report"]);P=j(R["full_delta"]);D=Path(q["review_report"]["path"]).parent
assert R["status"]==P["status"]=="PASS_STATIC_ONLY_BOUNDED_F32_L1_MSE_WHOLE_LOOP_SHARING"
assert(R["functions"],R["units"],R["source_files"],R["clients"],R["external_calls"])==(4395,64,82,14,24184)
assert(R["old_changed"],R["new_helpers"],R["old_ABI_owners_preserved"],R["other_old_whole_bodies_unchanged"],R["other_units_unchanged"])==(2,1,4394,4392,63)
assert R["owner"]=="scan3920v1_05"and R["owner_after"]["signatures"]==208 and R["owner_after"]["instructions"]==7415
assert R["all_mode_values_partitioned_by_zero_not_zero"]and R["all_original_block_arguments_and_opaque_call_results_arbitrary"]
assert R["all_unused_memory_reads_retained"]and R["opaque_FP_and_memory_order_preserved"]and R["no_source_cold_native_or_Torch"]and R["no_candidate_tree_written"]
assert P["new_machine_image"]is None and P["no_machine_code_or_image_savings_claim"]
assert not(D/"not-written").exists()
def references(x):
 if isinstance(x,dict):
  if {"path","bytes","sha256"}<=set(x):read(x["path"],x)
  for v in x.values():references(v)
 elif isinstance(x,list):
  for v in x:references(v)
references(R);references(P["whole_functions"])
ledger=j(R["all_inputs"]);assert len(ledger)==R["input_count"]
for path,e in ledger.items():read(path,e);assert watch[path]==e
E=j(R["effect_proof"]);assert E["status"]=="PASS_TYPED_OPAQUE_WHOLE_LOOP_SHARING_FOR_ALL_U64_PARTITIONS"
assert E["mode_partition_exhaustive_zero_or_nonzero"]and E["no_nonzero_representative_used"]and E["all_helper_blocks_covered"]
assert len(E["helper_typed_CFG"]["blocks"])==13 and len(E["functions"])==2
for n,row in E["functions"].items():
 assert len(row["all_body_blocks_related"])==9 and len(row["arbitrary_zero_nonzero_prefix_cases"])==4
 assert row["whole_before"].encode()==read(R["whole_functions"]["before"][n]["path"],R["whole_functions"]["before"][n])
 assert row["whole_after"].encode()==read(R["whole_functions"]["after"][n]["path"],R["whole_functions"]["after"][n])
helper=next(iter(R["whole_functions"]["new"].values()));assert E["complete_helper"].encode()==read(helper["path"],helper)
whole=j(R["transform_whole_inverse"]);assert whole["whole_before"]=={n:r["whole_before"]for n,r in E["functions"].items()}and whole["whole_after"]=={n:r["whole_after"]for n,r in E["functions"].items()}
inverse=j(R["complete_double_parent_inverse"])
assert inverse["V8"]["source_kind"]=="frozen_static_V8_full_tree_not_actual_SOURCE_PROOF"
for key in("V8","actual_common4392"):
 z=inverse[key];assert len(z["source82"])==82 and len(z["client14"])==14 and not z["client_deltas"]and z["complete_forward_and_inverse"]
artifacts={};history={}
for tag,root in(("proof_v2",D),("proof_v1",Path(q["failure"]["path"]).parent)):
 rows={}
 for p in sorted(root.rglob("*")):
  assert not p.is_symlink()
  if p.is_dir():continue
  assert p.is_file();b=read(p);rows[p.relative_to(root).as_posix()]=dict(path=str(p),**pin(b))
 artifacts[tag]=rows
assert "FAILURE.json"not in artifacts["proof_v2"]and "FAILURE.json"in artifacts["proof_v1"]
fail=j(q["failure"]);assert fail["error_type"]=="ValueError"and fail["error"]=="invalid HIA source header"and fail["no_source_cold_native_or_Torch"]
failureledger=json.loads(read(Path(q["failure"]["path"]).parent/"FAILURE_INPUTS.json"))
for path,e in failureledger.items():read(path,e);assert watch[path]==e
repair=json.loads(read(D/"REVIEWER_WHOLE_INVERSE.json"));oldC=repair["whole_before"];newC=repair["whole_after"];work=oldC
for e in repair["edits"]:assert work.count(e["before"])==1;work=work.replace(e["before"],e["after"],1)
assert work==newC==read(D/"CONTROLLER.py").decode()
for e in reversed(repair["edits"]):assert work.count(e["after"])==1;work=work.replace(e["after"],e["before"],1)
assert work==oldC==read(Path(q["failure"]["path"]).parent/"CONTROLLER.py").decode()
reqinv=json.loads(read(D/"REQUEST_WHOLE_INVERSE.json"));restored={k:v for k,v in reqinv["after"].items()if k!="reviewer_repair"};restored["output"]=reqinv["before"]["output"];assert restored==reqinv["before"]
assert reqinv["before"]["transform"]==reqinv["after"]["transform"]and reqinv["before"]["verifier"]==reqinv["after"]["verifier"]
authorities={}
for row in q["jobs"]:
 role=row["role"];s=json.loads(row["status_raw"]);page=json.loads(row["read_raw"])
 assert s["job_id"]==page["job_id"]==row["job_id"]and s["launch_nonce"]==row["nonce"]and s["exit_code"]==row["exit"]
 assert s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]and not s["timed_out"]and not s["cancelled"]
 raw={name:read(Path(q["job_root"])/s["job_id"]/name)for name in("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json")}
 req=json.loads(raw["request.json"]);ex=json.loads(raw["exit.json"]);wi=json.loads(raw["exit.witness.json"])
 assert req["job_id"]==ex["job_id"]==wi["job_id"]==s["job_id"]and req["launch_nonce"]==ex["launch_nonce"]==wi["launch_nonce"]==s["launch_nonce"]
 assert ex["exit_code"]==s["exit_code"]and wi["exit_sha256"]==pin(raw["exit.json"])["sha256"]
 for sn in("stdout","stderr"):
  v=page[sn];b=bytes.fromhex(v["bytes_hex"]);assert b==v["text"].encode()==raw[sn+".log"]
  assert v["offset"]==0 and v["eof"]and v["next_offset"]==v["size"]==len(b)==s["log_bytes"][sn]["stored"]==s["log_bytes"][sn]["seen"]
  assert not s["log_truncated"][sn]and s["log_synced"][sn]and s["log_errors"][sn]is None
 copies={name:put(O/"authorities"/role/name,b)for name,b in raw.items()}
 code=req["args"][4].encode()if req["args"][3]=="-c"else read(req["args"][3])
 launchq=json.loads(raw["stdin.bin"]);assert launchq["program"].encode()==code
 codepin=put(O/"authorities"/role/"CONTROLLER.py",code)
 status=put(O/"authorities"/role/"STATUS_RAW.json",row["status_raw"].encode());pages=put(O/"authorities"/role/"READ_RAW.json",row["read_raw"].encode())
 authorities[role]=dict(job_id=s["job_id"],nonce=s["launch_nonce"],exit_code=s["exit_code"],status=status,read=pages,runtime_files=copies,controller=codepin,all_full_durable_terminal=True)
 if role=="proof_v2":
  last=json.loads(raw["stdout.log"].decode().strip().splitlines()[-1]);assert last["result"]["report"]==q["review_report"]and last["result"]["full_delta"]==R["full_delta"]
  assert code==read(D/"CONTROLLER.py")and launchq["output"]==str(D)
  assert {k:v for k,v in launchq.items()if k!="program"}==json.loads(read(D/"REQUEST.json"))

assert len(authorities)==3 and sum(x["exit_code"]!=0 for x in authorities.values())==1
ap=put(O/"AUTHORITIES.json",enc(authorities))
outputs=put(O/"SEALED_STATIC_OUTPUTS_AND_FAILED_PREPARATION.json",enc(artifacts))
hp=put(O/"FAILED_REVIEW_HISTORY.json",enc(dict(failure=q["failure"],complete=fail,whole_repair=artifacts["proof_v2"]["REVIEWER_WHOLE_INVERSE.json"],request_inverse=artifacts["proof_v2"]["REQUEST_WHOLE_INVERSE.json"],transform_and_verifier_whole_bytes_unchanged=True,pre_dispatch_seal_preparations_had_no_process_or_files=q["pre_dispatch_only_interruptions"])))
finish_watch();ip=put(O/"ALL_INPUTS.json",enc(watch))
out=dict(R,status="PASS_SEALED_STATIC_ONLY_BOUNDED_F32_L1_MSE_WHOLE_LOOP_SHARING",original_proof_report=q["review_report"],all_static_outputs=outputs,authorities=ap,failed_review_history=hp,reviewer_whole_inverse=artifacts["proof_v2"]["REVIEWER_WHOLE_INVERSE.json"],request_whole_inverse=artifacts["proof_v2"]["REQUEST_WHOLE_INVERSE.json"],seal_controller=cp,seal_request=qp,seal_all_inputs=ip,all_original_raw_uint64_and_whole_failures_preserved=True,no_machine_code_measurement_or_behavior_qualification=True)
rp=put(O/"REPORT.json",enc(out));hp=put(O/"HANDOFF.json",enc(dict(out,seal_report=rp)))
print(json.dumps(dict(handoff=hp,report=rp,controller=cp,request=qp,authorities=ap,all_inputs=ip),sort_keys=True))
