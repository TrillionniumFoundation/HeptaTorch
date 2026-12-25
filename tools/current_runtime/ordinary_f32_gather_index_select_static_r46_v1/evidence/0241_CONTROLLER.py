import hashlib,json,os,stat,sys,types
from pathlib import Path
q=json.load(sys.stdin);STAT_KEYS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"direct path")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single regular file");ph={k:str(getattr(st,k))for k in STAT_KEYS};b=f.read();need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in STAT_KEYS},"open stable")
 need(ph=={k:str(getattr(p.lstat(),k))for k in STAT_KEYS}and len(b)==st.st_size,"path stable");return b,{**pin(b),"physical":ph}
def bind(p,expected=None):
 b,v=read(p)
 if isinstance(expected,str):need(pin(b)["sha256"]==expected,"bound digest "+str(p))
 elif expected is not None:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"bound input "+str(p))
 if str(p)in watch:need(watch[str(p)]==v,"same physical input")
 watch[str(p)]=v;return b
def members(p):
 out=[]
 for d,ds,fs in os.walk(p,followlinks=False):
  for name in ds:need(not(Path(d)/name).is_symlink(),"direct directory")
  out.extend(str((Path(d)/name).relative_to(p))for name in fs)
 return sorted(out)

def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)[0]==b,"whole durable root integrity result");return {"path":str(p),**pin(b)}


O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
cp=put(O/"CONTROLLER.py",q["program"].encode());qp=put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
def audit(event,args):
 if event.startswith(("subprocess.","socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("external execution forbidden",event))
 if event=="open":
  p,m,flags=args;writing=isinstance(flags,int)and bool(flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))or isinstance(m,str)and any(c in m for c in"wax+")
  if writing:need(isinstance(p,(str,bytes,os.PathLike))and Path(os.fsdecode(p)).absolute().is_relative_to(O),"root evidence only")
sys.addaudithook(audit)
def j(e):return json.loads(bind(e["path"],e))

def authority(job,nonce,exit_code,s,pages,raw):
 need(s["job_id"]==job and s["launch_nonce"]==nonce and s["exit_code"]==exit_code and s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]and not s["cancelled"]and not s["timed_out"],"full original terminal")
 need(set(raw)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"},"all six runtime files")
 req=json.loads(raw["request.json"]);ex=json.loads(raw["exit.json"]);wi=json.loads(raw["exit.witness.json"]);stdin=json.loads(raw["stdin.bin"])
 need(req["job_id"]==ex["job_id"]==wi["job_id"]==job and req["launch_nonce"]==ex["launch_nonce"]==wi["launch_nonce"]==nonce,"runtime identity")
 need(ex["exit_code"]==exit_code and wi["exit_sha256"]==pin(raw["exit.json"])["sha256"]and req["request_digest"]==req["request_fingerprint"],"exit and request binding")
 need(req["args"][3]=="-c"and req["args"][4].encode()==stdin["program"].encode(),"whole executed code")
 pos={"stdout":0,"stderr":0};buf={"stdout":b"","stderr":b""}
 for page in pages:
  need(page["job_id"]==job,"page job")
  for sn in pos:
   v=page[sn];b=bytes.fromhex(v["bytes_hex"])
   need(v["offset"]==pos[sn]and v["next_offset"]==pos[sn]+len(b)and b.decode()==v["text"],"contiguous exact raw page")
   pos[sn]=v["next_offset"];buf[sn]+=b
 for sn in pos:
  need(pages[-1][sn]["eof"]and buf[sn]==raw[sn+".log"]and len(buf[sn])==s["log_bytes"][sn]["seen"]==s["log_bytes"][sn]["stored"],"whole stream extent")
  need(not s["log_truncated"][sn]and s["log_synced"][sn]and s["log_errors"][sn]is None,"durable stream")
 return dict(job_id=job,nonce=nonce,exit_code=exit_code,stdout=pin(buf["stdout"]),stderr=pin(buf["stderr"]),all6_runtime_files=True,all_full_original_streams=True),stdin


def refs(x):
 if isinstance(x,dict):
  if {"path","bytes","sha256"}<=set(x)and isinstance(x["path"],str)and x["path"].startswith("/"):bind(x["path"],x)
  for v in x.values():refs(v)
 elif isinstance(x,list):
  for v in x:refs(v)
H=j(q["handoff"]);refs(H);R=j(H["review"]);S=j(H["report"]);CH=j(H["creator_handoff"]);refs(R);refs(S);refs(CH)
need(H["status"]==S["status"]=="PASS_SEALED_INDEPENDENT_STATIC_GATHER_INDEX_SELECT_REVIEW","sealed review")
need(R["status"]=="PASS_INDEPENDENT_STATIC_GATHER_INDEX_SELECT_ALL_U64_AND_DUAL_PARENT_REVIEW","independent semantic review")
need(CH["status"]=="PASS_SEALED_STATIC_ONLY_SELF_GUARDED_F32_GATHER_INDEX_SELECT_WHOLE_LOOP_SHARING","creator status")
need((R["functions"],R["units"],R["external_calls"],R["source_files"],R["clients"])==(4397,64,24151,82,14),"complete source counts")
need((R["body_cutpoints"],R["helper_blocks"],R["prefix_cases_per_wrapper"],R["guard_partitions"])==(31,24,2,14),"full cutpoints and partitions")
need(R["original_producer_outputs"]==38 and R["original_stdout_bytes"]==2600,"complete producer replay")
for ledgerpin in(R["all_inputs"],S["all_inputs"],CH["all_inputs"],CH["seal_inputs"]):
 for path,e in j(ledgerpin).items():
  need(set(e["physical"])==set(STAT_KEYS)and all(isinstance(v,str)for v in e["physical"].values()),"physical integers lossless")
  bind(path,e);need(watch[path]==e,"full original physical ledger")
D=j(CH["full_delta"]);T=j(H["complete_tree"]);E=j(H["independent_effect_guard_proof"]);SC=j(H["scope"]);IV=j(CH["complete_double_parent_inverse"])
need(D["final82"]==T["source82"]and D["client14"]==T["client14"]and len(T["source82"])==82 and len(T["client14"])==14,"independent whole source identity")
for name in("frozen_V8_NLL4396","actual_common4392"):
 row=IV[name]
 need(len(row["source82"])==82 and len(row["client14"])==14 and row["complete_forward_and_inverse"]and not row["client_deltas"],"two whole parent inverses")
need(T["both_parent82_14_forward_reverse_repeated_exact"]and T["all_4396_old_ABI_owner_unchanged"]and T["unchanged_4394_other_bodies"]and T["unchanged_63_other_units"],"complete parent invariants")
need(T["all14_limits"]==CH["all_original14_limits"]and len(T["all14_limits"])==14,"all original limits")
need(T["owner_before"]==CH["owner_before"]and T["owner_after"]==CH["owner_after"],"physical unit summaries")
need(SC["rank_domain_closed"]==[0,4]and SC["dtype_word"]==0 and SC["same_input_self_valid_f32_before_helper"],"same input self guard")
need(SC["geometry_body_not_expanded"]and SC["all_upper_mixed_route_bodies_unchanged"]and SC["upper_F64_and_half_routes_are_unchanged_opaque_not_new_scope"],"unchanged opaque boundaries")
need(len(SC["new_helper_callers"])==2,"only two own guarded helper callers")
B=E;G=E["guards"];need(B["status"]=="PASS_INDEPENDENT_INDEXED_COPY_ALL_U64_CUTPOINTS_AND_SELF_GUARDS","independent body")
need(G["status"]=="PASS_INDEPENDENT_F32_RANK_AT_MOST_FOUR_SELF_GUARD_PARTITIONS","independent guards")
need(len(B["all_24_helper_blocks"])==24 and sum(len(x["cutpoints"])for x in B["functions"].values())==B["cutpoint_count"]==31,"full body coverage")
names=("gather","typed_index_select_previous");helper="capacity_f32_indexed_copy_body_r46_v1"
need(set(B["functions"])==set(names),"two original wrappers")
for name,row in B["functions"].items():
 need(row["whole_before"].encode()==bind(CH["whole_functions"]["before"][name]["path"],CH["whole_functions"]["before"][name]),"whole old HIA")
 need(row["whole_after"].encode()==bind(CH["whole_functions"]["after"][name]["path"],CH["whole_functions"]["after"][name]),"whole new HIA")
 gather=name==names[0];need(row["literal"]==(0 if gather else 1),"literal wrapper mode")
 need(row["mode_domain"]==([[0,0]]if gather else[[1,(1<<64)-1]]),"all u64 modes")
 need(len(row["prefix"]["partitions"])==2 and row["prefix"]["arbitrary_prefix_loops_and_checked_operations_byte_identical"],"whole unchanged wire validation prefixes")
 need(len(row["cutpoints"])==(14 if gather else 17),"all original body cutpoints")
 for cutpoint in row["cutpoints"].values():
  need(cutpoint["original_trace"]["events"]==cutpoint["helper_trace"]["events"],"exact arbitrary ordered opaque events")
 need(not row["helper_start"]["events"],"helper entry adds no observable effects")
need(B["helper_whole"].encode()==bind(CH["whole_functions"]["new"][helper]["path"],CH["whole_functions"]["new"][helper]),"whole helper HIA")
need([len(G[k])for k in("terror_two_partitions","valid_eight_partitions","valid_f32_four_partitions")]==[2,8,4],"full guard partitions")
need(G["no_float_computation_or_sample_execution"],"symbolic proof scope")
for key in("original_owner_read_after_allocation_even_failure","original_two_metadata_descriptor_reads","original_index_count_read_at_every_loop_test_including_exit","original_gather_count_precomputed","no_checked_operation_FP_read_write_or_record_reordering","whole_prefixes_preserve_all_original_wire_validation_loops"):
 need(B[key],"preserved original effect contract "+key)
replay=j(H["original_producer_replay"])
need(replay["two_IO_adaptations_only"]and len(replay["all_outputs_compared_byte_for_byte"])==38,"entire original static producer replay")
for path,e in replay["all_outputs_compared_byte_for_byte"].items():bind(path,e)
old=replay["whole_before"];work=old
for e in replay["edits"]:need(work.count(e["before"])==e["count"],"replay edit preimage");work=work.replace(e["before"],e["after"])
need(work==replay["whole_after"]and old.encode()==bind(CH["controller"]["path"],CH["controller"]),"replay whole controller")
for e in reversed(replay["edits"]):need(work.count(e["after"])==e["count"],"replay inverse count");work=work.replace(e["after"],e["before"])
need(work==old,"replay exact inverse")
Q=j(R["request"])
need(bind(H["independent_checker"]["path"],H["independent_checker"]).decode()==Q["independent_engine"],"executed independent checker")
need(H["unchanged_independent_interpreter"]==Q["unchanged_independent_interpreter"],"whole independent symbolic engine")
refs(j(H["all_failures"]));refs(j(CH["complete_failure_history"]))
validation=j(H["unlaunched_validation"])
need(validation["failed_before_remote_dispatch"]and validation["reviewer_process_count"]==1 and validation["no_source_HIA_T_V_limit_or_gate_changed"],"pre-dispatch validation preserved")
raw_auth=j(H["original_authorities"]);need(len(raw_auth)==7 and {k for k,v in raw_auth.items()if v["exit_code"]!=0}=={"controlflow_screen_v1","proof_v1"},"complete original history")
archived_receipts={}
for role,row in raw_auth.items():
 need(row["pages_complete"]and row["whole_runtime_logs_read_and_bound"],"complete archived API pages")
 raw={n:bind(e["path"],e)for n,e in row["runtime_files"].items()}
 receipt,launchq=authority(row["job_id"],row["nonce"],row["exit_code"],j(row["status"]),[j(e)for e in row["pages"]],raw)
 need(launchq["program"].encode()==bind(row["controller"]["path"],row["controller"]),"archived whole executed controller")
 if role=="controlflow_screen_v1":need(b"v0:readbuf"in raw["stderr.log"]and not raw["stdout.log"],"original parser failure")
 if role=="proof_v1":need(b"KeyError: 'gather'"in raw["stderr.log"],"original screen lookup failure")
 archived_receipts[role]=receipt
root_receipts={}
for role,row in q["root_live"].items():
 s=json.loads(row["status_raw"]);pages=[json.loads(v)for v in row["pages_raw"]]
 raw={n:bind(Path(q["job_root"])/row["job"]/n)for n in("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json")}
 receipt,launchq=authority(row["job"],row["nonce"],row["exit"],s,pages,raw)
 if row.get("controller"):
  need(launchq["program"].encode()==bind(row["controller"]["path"],row["controller"]),"executed controller "+role)
 if row.get("request"):
  need({k:v for k,v in launchq.items()if k!="program"}==j(row["request"]),"executed complete request "+role)
 if role=="creator_proof":
  need(json.loads(raw["stdout.log"].splitlines()[-1])["result"]["report"]==CH["original_proof_report"],"original producer final record")
  need(raw["stdout.log"]==bind(replay["stdout"]["path"],replay["stdout"]),"exact original replay stdout")
 if role=="creator_seal":need(json.loads(raw["stdout.log"])["handoff"]==H["creator_handoff"],"creator handoff execution")
 if role=="independent_review":need(json.loads(raw["stdout.log"].splitlines()[-1])["result"]["report"]==H["review"],"independent result execution")
 if role=="independent_seal":need(json.loads(raw["stdout.log"])["handoff"]==q["handoff"],"independent handoff execution")
 if role=="independent_review":need({k:v for k,v in launchq.items()if k!="program"}==Q,"complete independent executed request")
 root_receipts[role]=receipt
need(R["no_source_admission_or_ancestor_execution"]and R["no_cold_or_native_or_Torch_execution"]and R["no_capacity_or_behavior_qualification"]and R["retained_actual_common_deficit_bytes"]==86016,"no execution or image claim")
for path,e in list(watch.items()):
 bind(path,e);need(watch[path]==e,"final unchanged physical identity")
ip=put(O/"ALL_INPUTS.json",enc(watch))
result=dict(status="ACCEPTED_STATIC_ONLY_SELF_GUARDED_F32_GATHER_INDEX_SELECT_WHOLE_LOOP_SHARING",controller=cp,request=qp,creator_handoff=H["creator_handoff"],independent_handoff=q["handoff"],independent_review=H["review"],independent_checker=H["independent_checker"],independent_effect_guard_proof=H["independent_effect_guard_proof"],whole_functions=CH["whole_functions"],complete_double_parent_inverse=CH["complete_double_parent_inverse"],complete_tree=H["complete_tree"],all_original_failures=H["all_failures"],unlaunched_validation=H["unlaunched_validation"],archived_original_authorities=archived_receipts,root_original_authorities=root_receipts,all_inputs=ip,functions=4397,units=64,external_calls=24151,source_files=82,clients=14,old_ABIs_owners_preserved=4396,old_changed=2,new_helpers=1,unchanged_other_bodies=4394,unchanged_other_units=63,original_body_cutpoints=31,helper_blocks=24,prefix_partitions_each=2,guard_partitions=14,owner_before=CH["owner_before"],owner_after=CH["owner_after"],no_source_or_ancestor_or_cold_execution=True,no_machine_or_behavior_qualification=True,retained_common_deficit_bytes=86016,all_raw_uint64_and_physical_identity_fields_preserved=True,source_static_hia_only=True)
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(report=rp,controller=cp,request=qp,all_inputs=ip,status=result["status"],functions=4397,external_calls=24151),sort_keys=True),flush=True)
