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

H=j(q["handoff"]);refs(H);R=j(H["report"]);CH=j(H["creator_handoff"]);refs(CH);CR=j(CH["report"]);refs(R);refs(CR)
need(H["status"]=="PASS_SEALED_INDEPENDENT_NORMALIZATION_AFFINE_STATIC_REVIEW","sealed independent review")
need(CH["status"]=="SEALED_STATIC_SELF_GUARDED_F32_NORMALIZATION_AFFINE_TAIL_SHARING","sealed creator")
need(R["status"]=="PASS_INDEPENDENT_STATIC_NORMALIZATION_AFFINE_ALL_U64_EFFECT_GUARD_AND_DOUBLE_PARENT_REVIEW","independent semantics")
need((R["functions"],R["units"],R["external_calls"],R["source_files"],R["clients"])==(4397,64,24164,82,14),"complete source counts")
need((R["cutpoints"],R["helper_blocks"],R["guard_partitions"],R["input_guard_cases"],R["rank_re_read_cases"],R["vector_guard_cases"],R["required_or_optional_vector_guard_sites"])==(10,11,14,[2,2],[2,2],8,[2,4]),"all cutpoints and self/vector partitions")
need((R["original_outputs"],R["original_stdout_bytes"],R["original_jobs"],R["original_failures"])==(45,2652,2,0),"original complete replay and history")
for ledger in(H["all_inputs"],R["all_inputs"],CH["all_inputs"],CH["proof_inputs"]):
 for path,e in j(ledger).items():
  need(set(e["physical"])==set(STAT_KEYS)and all(isinstance(v,str)for v in e["physical"].values()),"lossless physical integers")
  bind(path,e);need(watch[path]==e,"complete original physical ledger")
D=j(CH["full_delta"]);T=j(H["complete_tree"]);E=j(H["all_u64_effect_and_guard"]);SC=j(H["complete_scope"]);IV=j(CH["complete_double_parent_inverse"]);CQ=j(CH["request"]);IQ=j(H["request"])
need(D["final82"]==T["current82"]and D["client14"]==T["clients14"]and len(T["current82"])==82 and len(T["clients14"])==14,"whole independent source identity")
for name in("frozen_V8_NLL4396","actual_common4392"):
 row=IV[name];need(len(row["source82"])==82 and len(row["client14"])==14 and row["complete_forward_and_inverse"]and not row["client_deltas"],"both complete parent inverse maps")
need(T["old4396_ABI_owner_all_preserved"]and T["other63_units_whole_equal"]and T["imports_unchanged"],"original ABI owner and import invariants")
need(T["limits"]==CR["all_original14_limits"]==CQ["limits"]and len(T["limits"])==14,"all14 original limits")
need(T["all64_unit_capacities"]==D["unit_capacities"]and T["all64_unit_capacities"]["scan3920v1_19"]==CR["owner_after"],"complete same owner19 summaries")
need(CR["owner_after"]["instructions"]-CR["owner_before"]["instructions"]==-6 and CR["owner_after"]["signatures"]-CR["owner_before"]["signatures"]==1 and CR["owner_after"]["source_bytes"]-CR["owner_before"]["source_bytes"]==2403,"static instruction signature source counts")
need(D["whole4396_old_ABIs_owners_preserved"]and D["remaining4394_functions_whole_bytes_identical"]and D["other63_units_whole_bytes_identical"]and D["all14_clients_whole_bytes_identical"],"complete old source preservation")
names=("layernorm","batchnorm_eval");helper="capacity_f32_normalization_affine_tail_r46_v1";B=E["body"];G=E["guards"];V=E["vector"]
need(B["status"]=="PASS_INDEPENDENT_ALL_U64_NORMALIZATION_TAIL_BISIMULATION"and G["status"]=="PASS_INDEPENDENT_F32_RANK_AT_MOST_FOUR_SELF_GUARD_PARTITIONS"and V["status"]=="PASS_INDEPENDENT_VECTOR_SHAPE_EIGHT_ALL_U64_PARTITIONS","independent proof results")
need(set(B["functions"])==set(names)and B["cutpoints"]==10 and B["helper_blocks"]==len(B["helper_blocks_covered"])==11 and len(V["cases"])==8,"complete proof coverage")
for n,row in B["functions"].items():
 idx=names.index(n)
 for kind in("before","after"):need(row["whole_"+kind].encode()==bind(CH["all_whole_functions"][kind][n]["path"],CH["all_whole_functions"][kind][n]),"complete HIA "+kind)
 need(row["literal_wrapper_mode"]==idx and row["mode_domain"]==([[0,0]]if idx==0 else[[1,(1<<64)-1]]),"full arbitrary mode domain")
 p=row["prefix"];need(len(p["input_self_guard_cases"])==2 and len(p["rank_re_read_cases"])==2 and len(p["vector_calls"])==(2 if idx==0 else 4)and p["whole_prefix_unchanged"],"complete original self and vector prefix")
 need(row["whole_prefix"]+row["whole_original_suffix"]+"end\n"==row["whole_before"]and row["whole_prefix"]+row["whole_new_suffix"]+"end\n"==row["whole_after"]and row["whole_inverse_verified"],"complete function inverse")
 need(len(row["cutpoints"])==5,"all five original cutpoints")
 for z in row["cutpoints"].values():need(z["old_trace"]["events"]==z["helper_trace"]["events"]and z["all_original_and_hidden_parameters_arbitrary"],"arbitrary ordered effects")
need(B["whole_helper"].encode()==bind(CH["all_whole_functions"]["new"][helper]["path"],CH["all_whole_functions"]["new"][helper]),"complete helper bytes")
need(B["no_FP_reassociation_geometry_or_native_evaluation"]and G["no_float_computation_or_sample_execution"]and V["no_concrete_nonzero_rank_length_or_node_samples"]and V["separate_rank_and_length_opaque_return_tokens_preserved"],"bounded symbolic scope")
need([len(G[k])for k in("terror_two_partitions","valid_eight_partitions","valid_f32_four_partitions")]==[2,8,4],"full14 original guard partitions")
need(SC["no_geometry_or_F64_or_high_rank_expansion"]and SC["no_CE_or_wrapped_scalar_change_or_expansion"]and SC["all_other_old4394_functions_whole_unchanged"],"opaque boundary preservation")
need(set(SC["helper_callers"])=={"scan3920v1_19::"+n for n in names}and all(v["call_count"]==1 for v in SC["helper_callers"].values()),"only two guarded helper callers")
need(all(set(SC["actual_callers"][n])=={"scan3920v1_22::softmin_protocol_previous_command"}for n in names),"unchanged complete public callers")
need(len(SC["whole_guards"])==len(SC["guard_pins"])==10 and len(SC["all7_original_intake_bodies"])==7,"original7 intake and full10 transitive guards")
for n,row in SC["guard_pins"].items():need(pin(SC["whole_guards"][n].encode())=={k:row[k]for k in("bytes","sha256")},"true owner whole guards")
for n,row in SC["all7_original_intake_bodies"].items():need(row["whole_body"].encode()==bind(row["file"]["path"],row["file"]),"original complete seven bodies")
need(V["whole_body"]==SC["whole_guards"]["vector_shape"],"complete vector guard identity")
for n,row in SC["protected"]["client14"].items():need(pin(row["whole_utf8"].encode())==row["pin"]==D["client14"][n],"complete14 clients")
TR=j(CH["whole_transform_inverse"]);need(TR["names"]==list(names)and TR["helper"]==helper and TR["whole_helper"]==B["whole_helper"],"complete transform identity")
for n,row in TR["records"].items():
 need(row["whole_before"]==B["functions"][n]["whole_before"]and row["whole_after"]==B["functions"][n]["whole_after"],"complete transformation HIA")
 need(row["whole_retained_prefix"]+row["whole_original_tail"]+"end\n"==row["whole_before"]and row["whole_retained_prefix"]+row["whole_new_tail"]+"end\n"==row["whole_after"],"whole split-block inverse")
 need(row["fixed_mode"]==names.index(n),"fixed wrapper literal")
 need(row["prefix_opaque_calls"]==(["reduce_axis","binary","binary","reduce_axis"]if n=="layernorm"else["channel_view","channel_view","binary"]),"original means variances and views")
need(TR["all_validation_and_shape_eps_mean_variance_paths_unchanged"]and TR["all_existing_math_and_layout_callees_unchanged"],"complete pre-affine contract")
for field,qfield in(("transform","transform"),("independent_verifier","verifier"),("independent_guard_verifier","guard_verifier")):need(bind(CH[field]["path"],CH[field]).decode()==CQ[qfield],"executed creator helper")
need(bind(H["independent_checker"]["path"],H["independent_checker"]).decode()==IQ["independent_engine"],"executed independent checker")
def inverse(record):
 work=record["whole_before"]
 for e in record["edits"]:need(work.count(e["before"])==e["count"],"edit preimage");work=work.replace(e["before"],e["after"])
 need(work==record["whole_after"],"whole forward")
 for e in reversed(record["edits"]):
  if "after_positions"in e:
   for p in reversed(e["after_positions"]):
    need(work[p:p+len(e["after"])]==e["after"],"inverse position");work=work[:p]+e["before"]+work[p+len(e["after"]):]
  else:need(work.count(e["after"])==e["count"],"inverse preimage");work=work.replace(e["after"],e["before"])
 need(work==record["whole_before"],"whole inverse")
for ep in(CH["controller_template_inverse"],CH["guard_owner_wording_inverse"],H["seal_full_template_inverse"]):inverse(j(ep))
parser=j(CH["typed_parser_inverse"]);need(parser["whole_before"].count(parser["before"])==1 and parser["whole_before"].replace(parser["before"],parser["after"])==parser["whole_after"]and parser["whole_after"].replace(parser["after"],parser["before"])==parser["whole_before"],"only readbuf whole parser change")
need(parser["whole_after"].encode()==bind(CH["typed_parser"]["path"],CH["typed_parser"]),"whole parser")
reqinv=j(CH["request_template_inverse"]);work=json.loads(reqinv["whole_before_utf8"]);afterq=json.loads(reqinv["whole_after_utf8"])
for k,v in reqinv["removed"].items():need(work.pop(k)==v,"request removed")
for k,v in reqinv["added"].items():need(k not in work,"request new");work[k]=v
for k,r in reqinv["changed"].items():need(work[k]==r["before"],"request old value");work[k]=r["after"]
need(work==afterq==CQ and enc(CQ)==bind(CH["request"]["path"],CH["request"]),"whole request forward")
for k,r in reqinv["changed"].items():need(work[k]==r["after"],"request reverse after");work[k]=r["before"]
for k,v in reqinv["added"].items():need(work.pop(k)==v,"request reverse added")
for k,v in reqinv["removed"].items():need(k not in work,"request reverse removed");work[k]=v
need(enc(work)==reqinv["whole_before_utf8"].encode()==bind(CQ["request_parent"]["path"],CQ["request_parent"]),"whole request inverse")
SI=j(CH["seal_template_inverse"])
need(SI["common_complete_prefix"]+SI["old_suffix"]==SI["whole_before"]and SI["common_complete_prefix"]+SI["new_suffix"]==SI["whole_after"],"whole creator seal inverse")
need(SI["whole_after"].encode()==bind(CH["seal_controller"]["path"],CH["seal_controller"])and SI["whole_before"].encode()==bind(SI["parent"]["path"],SI["parent"]),"whole seal controllers")
CI=j(R["independent_checker_full_reuse_inverse"])
need(CI["original_prefix"]==CI["derived_prefix"].replace("r43_local_getw_scan3920v1_19","r43_local_getw_scan3920v1_05",1)and CI["derived_prefix"]+CI["complete_new_suffix"]==CI["whole_new_checker"]==IQ["independent_engine"],"complete independent checker prefix adaptation")
need(CI["whole_template"].encode()==bind(CI["template"]["path"],CI["template"]),"whole checker template")
replay=j(H["original_replay"]);inverse(replay)
need(replay["only_two_IO_changes"]and len(replay["edits"])==2 and len(replay["all_outputs_compared"])==45 and replay["whole_before"].encode()==bind(CH["controller"]["path"],CH["controller"]),"full original45 replay")
for path,e in replay["all_outputs_compared"].items():bind(path,e)
need(bind(replay["stderr"]["path"],replay["stderr"])==b""and replay["stdout"]["bytes"]==2652,"whole original producer streams")
repair=j(H["reviewer_failed_attempt_and_full_repair"]);inverse(repair);refs(repair)
need(repair["whole_after"].encode()==bind(H["controller"]["path"],H["controller"])and len(repair["edits"])==5,"whole five reviewer repairs")
history=j(H["original_history_and_pre_dispatch_correction"]);refs(history);refs(j(CH["original_intake_history"]));refs(j(H["complete_review_files"]))
need(history["original_failed_jobs"]==history["new_proof_failures"]==0 and history["no_undispatched_attempt_relabelled_as_runtime_failure"],"original runtime history")
pre=history["only_pre_dispatch_verifier_correction"];e=pre["edit"]
need(pre["original_before"].count(e["before"])==1 and pre["actual_after"].count(e["after"])==1 and pre["original_before"].replace(e["before"],e["after"],1)==pre["actual_after"]and pre["actual_after"].replace(e["after"],e["before"],1)==pre["original_before"],"whole predispatch verifier correction")
need(pre["actual_after"].encode()==bind(CH["independent_verifier"]["path"],CH["independent_verifier"]),"exact deployed verifier")
raw_auth=j(H["authorities"]);need(len(raw_auth)==5 and {k for k,v in raw_auth.items()if v["exit_code"]!=0}=={"independent_review_v1_failure"},"complete original/reviewer authorities")
archived={};original_raw={}
for role,row in raw_auth.items():
 need(row["complete_streams"],"archived complete streams");raw={n:bind(e["path"],e)for n,e in row["runtime_files"].items()}
 receipt,launchq=authority(row["job_id"],row["nonce"],row["exit_code"],j(row["status"]),j(row["pages"]),raw)
 need(launchq["program"].encode()==bind(row["controller"]["path"],row["controller"]),"archived whole executed code")
 if role=="independent_review_v1_failure":need(raw["stdin.bin"].decode()==repair["original_request_utf8"]and launchq["program"]==repair["whole_before"]and b"AssertionError"in raw["stderr.log"],"original reviewer cardinality failure")
 archived[role]=receipt;original_raw[role]=raw
root_receipts={}
for role,row in q["root_live"].items():
 s=json.loads(row["status_raw"]);pages=[json.loads(v)for v in row["pages_raw"]];raw={n:bind(Path(q["job_root"])/row["job"]/n)for n in("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json")}
 receipt,launchq=authority(row["job"],row["nonce"],row["exit"],s,pages,raw)
 if role in original_raw:need(raw==original_raw[role],"direct current runtime equals sealed six files")
 if row.get("controller"):need(launchq["program"].encode()==bind(row["controller"]["path"],row["controller"]),"executed controller "+role)
 if row.get("request"):need({k:v for k,v in launchq.items()if k!="program"}==j(row["request"]),"whole actual request "+role)
 if role=="new_static_proof":
  need(json.loads(raw["stdout.log"].splitlines()[-1])["result"]["report"]==CH["report"],"producer result")
  need(raw["stdout.log"]==bind(replay["stdout"]["path"],replay["stdout"])and raw["stdin.bin"]==bind(replay["raw_original_stdin"]["path"],replay["raw_original_stdin"]),"whole actual replay stdin stdout")
 if role=="original_intake":need(json.loads(raw["stdout.log"].splitlines()[-1])["report"]==CH["original_intake"],"original intake result")
 if role=="original_seal":need(json.loads(raw["stdout.log"])["handoff"]==H["creator_handoff"],"creator seal result")
 if role=="independent_review_v2":need(json.loads(raw["stdout.log"].splitlines()[-1])["result"]["report"]==H["report"],"independent result")
 if role=="independent_seal":need(json.loads(raw["stdout.log"])["handoff"]==q["handoff"],"independent seal result")
 root_receipts[role]=receipt
need(len(root_receipts)==6,"all six direct authority checks")
need(R["no_source_admission_or_ancestor_gate_or_cold_or_native_or_Torch_execution"]and R["no_machine_or_behavior_qualification"]and R["retained_actual_common_deficit_bytes"]==86016,"no behavior image admission claim")
for path,e in list(watch.items()):bind(path,e);need(watch[path]==e,"unchanged final physical identity")
ip=put(O/"ALL_INPUTS.json",enc(watch))
result=dict(status="ACCEPTED_STATIC_ONLY_SELF_GUARDED_F32_NORMALIZATION_AFFINE_TAIL_SHARING",controller=cp,request=qp,creator_handoff=H["creator_handoff"],independent_handoff=q["handoff"],independent_review=H["report"],independent_checker=H["independent_checker"],independent_effect_guard_proof=H["all_u64_effect_and_guard"],whole_functions=CH["all_whole_functions"],complete_double_parent_inverse=CH["complete_double_parent_inverse"],complete_tree=H["complete_tree"],original_history=H["original_history_and_pre_dispatch_correction"],reviewer_failure_and_whole_repair=H["reviewer_failed_attempt_and_full_repair"],archived_authorities=archived,root_original_authorities=root_receipts,all_inputs=ip,functions=4397,units=64,external_calls=24164,source_files=82,clients=14,old_ABIs_owners_preserved=4396,old_changed=2,new_helpers=1,unchanged_other_bodies=4394,unchanged_other_units=63,original_body_cutpoints=10,helper_blocks=11,input_self_guard_cases=[2,2],rank_re_read_cases=[2,2],vector_guard_cases=8,required_or_optional_vector_guard_sites=[2,4],guard_partitions=14,owner_before=CR["owner_before"],owner_after=CR["owner_after"],no_source_or_ancestor_or_cold_execution=True,no_machine_or_behavior_qualification=True,retained_common_deficit_bytes=86016,all_raw_uint64_and_physical_identity_fields_preserved=True,source_static_hia_only=True)
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(report=rp,controller=cp,request=qp,all_inputs=ip,status=result["status"],functions=4397,external_calls=24164),sort_keys=True),flush=True)
