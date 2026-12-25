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


def j(e):return json.loads(bind(e["path"],e))
H=j(q["handoff"]);R=j(H["report"]);C=bind(H["controller"]["path"],H["controller"]);Q=j(H["request"]);OH=j(H["original_handoff"])
need(H["status"]=="PASS_SEALED_INDEPENDENT_STATIC_ONLY_LOSS_REDUCTION_WHOLE_LOOP_REVIEW","complete independent static reduction handoff")
need(R["status"]=="PASS_INDEPENDENT_STATIC_ONLY_SELF_GUARDED_F32_LOSS_REDUCTION_WHOLE_LOOP_REVIEW","independent report status")
need((R["functions"],R["units"],R["source_files"],R["clients"],R["external_calls"])==(4397,64,82,14,24160),"complete static counts")
need((R["cutpoint_comparisons"],R["helper_blocks_covered"],R["prefix_cases"],R["guard_cases"])==(17,10,12,14),"complete effect and guard partitions")
need((R["old_ABIs_and_owners_preserved"],R["other_old_whole_functions_unchanged"],R["unchanged_other_units"])==(4396,4394,63),"whole preserved old tree")
for k in("all_opaque_returns_and_input_parameters_arbitrary","MSE_dense_branch_and_ordered_sum_unchanged","no_candidate_tree_written","no_source_gate_ancestor_admission_cold_compiler_linker_native_or_Torch_execution","no_binary_candidate_composed","no_machine_capacity_or_behavioral_qualification"):need(R[k]is True,k)
need(R["current_common_deficit_bytes_still"]==86016,"unchanged measured deficit")
for obj in(H,R,OH):
 for e in obj.values():
  if isinstance(e,dict)and{"path","bytes","sha256"}<=set(e):bind(e["path"],e)
for field,key in(("original_transform","transform"),("original_verifier","independent_verifier"),("original_guard_verifier","independent_guard_verifier")):need(H[field]==OH[key],"exact reviewed creator code")
for p,e in j(R["all_inputs"]).items():
 bind(p,e);need(watch[p]==e,"all original independent physical inputs")
files=j(H["review_files"]);review_root=Path(H["controller"]["path"]).parent
need(members(review_root)==sorted(files),"complete review directory membership")
for rel,e in files.items():
 need(str(review_root/rel)==e["path"],"exact review file")
 bind(e["path"],e);need(watch[e["path"]]["physical"]==e["physical"],"complete review physical identity")
E=j(H["independent_all_u64_effect_proof"]);G=j(H["independent_self_guard_proof"]);T=j(H["complete_two_parent_inverse"]);D=j(OH["full_delta"])
need(E["cutpoint_comparisons"]==17 and len(E["all_helper_blocks_covered"])==10 and E["all_mode_values_partitioned_by_zero_not_zero"]and E["mode_absent_from_all_loop_backedges"],"full arbitrary u64 effect")
need(set(E["functions"])==set(OH["whole_functions"]["before"]),"complete original functions")
for name,row in E["functions"].items():
 need(row["whole_original"].encode()==bind(OH["whole_functions"]["before"][name]["path"],OH["whole_functions"]["before"][name]),"whole before")
 need(row["whole_wrapper"].encode()==bind(OH["whole_functions"]["after"][name]["path"],OH["whole_functions"]["after"][name]),"whole wrapper")
 need(len(row["prefix_partitions"])==6,"all zero and operation partitions")
 for cp_name,cp in row["complete_blocks"].items():
  need(cp["all_cutpoint_arguments_and_opaque_returns_arbitrary"],"arbitrary block inputs")
  need(cp["old"]["events"]==cp["shared"]["events"]and cp["old"]["boundary"]==cp["shared"]["boundary"],"whole ordered effects and state")
need(sorted(len(x["complete_blocks"])for x in E["functions"].values())==[8,9],"complete original cutpoints")
helper=OH["whole_functions"]["new"]["capacity_f32_loss_reduce_body_r46_v1"]
need(E["helper_whole"].encode()==bind(helper["path"],helper),"whole new helper")
need(G["partitions"]==14 and[len(G[k])for k in("terror_two","valid_eight","valid_f32_four")]==[2,8,4],"all actual guard partitions")
need(G["geometry_implementation_opaque_and_unchanged"]and G["nonzero_valid_f32_requires_same_node_rank_at_most4_and_dtype0"],"self guarded ordinary F32")
need(set(T["parents"])=={"frozen_V8_NLL4396","actual_common4392"}and len(T["after82"])==82 and len(T["client14"])==14,"both complete source parents")
need(T["after82"]==D["final82"]and T["client14"]==D["client14"],"same actual final source tree")
for row in T["parents"].values():need(len(row["source82"])==82 and len(row["clients14"])==14 and row["all82_and14_forward_reverse_exact"]and row["old_ABI_owners_preserved"],"full parent inverse")
need(T["unit_capacities"]==D["unit_capacities"]and len(T["limits"])==14 and T["limits"]==R["all_14_limits"],"whole unchanged capacity contract")
scope=j(H["complete_scope"])
need(scope["all_original_prefix_b0_b3_bytes_exact"]and scope["mixed_MSE_upper_caller_whole_untouched"]and scope["no_F64_geometry_high_rank_VM_route_expanded_modified_or_executed"],"fixed unchanged caller boundary")
def full_edits(before,after,edits):
 work=before
 for e in edits:
  need(work.count(e["before"])==1,"unique full edit");work=work.replace(e["before"],e["after"],1)
 need(work==after,"whole forward code")
 for e in reversed(edits):
  need(work.count(e["after"])==1,"unique full inverse");work=work.replace(e["after"],e["before"],1)
 need(work==before,"whole reverse code")
adapter=j(H["whole_adapter_inverse"]);full_edits(adapter["whole_before"],adapter["whole_after"],adapter["edits"])
need(adapter["whole_before"].encode()==bind(OH["controller"]["path"],OH["controller"]),"exact original controller")
replay=j(H["complete_original_controller_readonly_replay"])
need(len(replay["verified_original_outputs"])==26 and replay["exact_stdout"]["bytes"]==2571 and replay["exact_stderr"]["bytes"]==0,"whole original read only replay")
for p,e in replay["verified_original_outputs"].items():bind(p,e)
repair=j(H["independent_reviewer_schema_repair"])
full_edits(repair["whole_before"],repair["whole_after"],repair["edits"]);need(repair["whole_after"].encode()==C,"whole reviewer schema repair")
original_authorities=j(H["all_seven_original_authorities"]);need(len(original_authorities)==7,"seven original authorities")
need({label for label,row in original_authorities.items()if row["exit_code"]!=0}=={"proof_v1","context_v1"},"both original failures retained")
authority_meta={}
for label,row in original_authorities.items():
 raw={name:bind(e["path"],e)for name,e in row["complete_durable_files"].items()}
 meta,stdin=authority(row["job_id"],row["launch_nonce"],row["exit_code"],j(row["status"]),j(row["pages"]),raw)
 if label=="proof_v2":
  need(stdin["program"].encode()==bind(OH["controller"]["path"],OH["controller"]),"whole actual creator controller")
  need({k:v for k,v in stdin.items()if k!="program"}==j(OH["request"]),"whole actual creator request")
 authority_meta["original:"+label]=meta
failed=repair["failure_job"];raw={n:bind(e["path"],e)for n,e in failed["complete_raw_files"].items()}
meta,stdin=authority(failed["job_id"],failed["launch_nonce"],1,j(failed["status"]),j(failed["pages"]),raw)
need(stdin["program"]==repair["whole_before"]and b"KeyError: 'typed_ABI'"in raw["stderr.log"],"complete reviewer schema failure retained")
authority_meta["independent_v1_failure"]=meta
for label,row in q["root_live"].items():
 raw={n:bind(Path(q["job_root"])/row["job_id"]/n)for n in("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json")}
 meta,stdin=authority(row["job_id"],row["nonce"],0,json.loads(row["status_raw"]),[json.loads(row["read_raw"])],raw)
 need(stdin["program"].encode()==bind(row["controller"]["path"],row["controller"]),"whole actual independent controller")
 need({k:v for k,v in stdin.items()if k!="program"}==j(row["request"]),"whole actual independent request")
 need(json.loads(raw["stdout.log"].splitlines()[-1])[row["output_key"]]==row["output_pin"],"actual final output pin")
 meta["status_raw"]=put(O/"root-live"/label/"STATUS_RAW.json",row["status_raw"].encode());meta["read_raw"]=put(O/"root-live"/label/"READ_RAW.json",row["read_raw"].encode())
 authority_meta["root_live:"+label]=meta
for p,v in list(watch.items()):need(read(p)[1]==v,"all complete root input stability")
result=dict(status="ACCEPTED_STATIC_ONLY_SELF_GUARDED_F32_LOSS_REDUCTION_WHOLE_LOOP_SHARING",independent_handoff=q["handoff"],original_handoff=H["original_handoff"],independent_report=H["report"],root_full_creator_transform_verifiers_HIA_controller_and_independent_controller_read=True,functions=4397,units=64,source_files=82,clients=14,external_calls=24160,cutpoints=17,helper_blocks=10,prefix_partitions=12,guard_partitions=14,all_u64_and_opaque_returns_arbitrary=True,all_original_4396_ABIs_and_owners_preserved=True,other_old_whole_functions_unchanged=4394,unchanged_other_units=63,all82_source14_client_two_parent_inverses=True,independent_all_u64_proof=H["independent_all_u64_effect_proof"],independent_self_guard_proof=H["independent_self_guard_proof"],complete_scope=H["complete_scope"],original_authorities=authority_meta,all_original_failures_and_independent_schema_failure_preserved=True,no_binary_composition=True,no_actual_source_cold_native_or_behavior=True,current_common_deficit_bytes=86016,new_machine_image_measurement=None)
rp=put(O/"REPORT.json",enc(result));ip=put(O/"INPUTS.json",enc(watch))
print(json.dumps(dict(report=rp,inputs=ip,controller=cp,request=qp,status=result["status"]),sort_keys=True),flush=True)
