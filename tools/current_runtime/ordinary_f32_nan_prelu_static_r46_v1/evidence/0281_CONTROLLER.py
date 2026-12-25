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

import re,itertools
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
cp=put(O/"CONTROLLER.py",q["program"].encode());qp=put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
def audit(event,args):
 if event.startswith(("subprocess.","socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("readonly inventory only",event))
 if event=="open":
  p,mode,flags=args;w=isinstance(mode,str)and any(c in mode for c in"wax+")or isinstance(flags,int)and bool(flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))
  if w:assert isinstance(p,(str,bytes,os.PathLike))and Path(p).absolute().is_relative_to(O)
sys.addaudithook(audit)
def j(e):return json.loads(read(e["path"],e))
def plain(v):
 if isinstance(v,dict):
  if all(isinstance(k,str)for k in v):return {k:plain(x)for k,x in v.items()}
  return {"arbitrary_symbol_domain_pairs":[[plain(k),plain(x)]for k,x in v.items()]}
 if isinstance(v,(tuple,list)):return [plain(x)for x in v]
 return v
old=Path(q["previous_failed"]["directory"])
oldc=read(old/"CONTROLLER.py").decode();oldq=read(old/"REQUEST.json")
fail_records={}
for leaf in("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"):
 b=read(Path(q["job_root"])/q["previous_failed"]["job_id"]/leaf);fail_records[leaf]=put(O/"previous-failed"/leaf,b)
assert b"the JSON object must be str, bytes or bytearray" in read(fail_records["stderr.log"]["path"],fail_records["stderr.log"])
repair=put(O/"RAW_AUTHORITY_SCHEMA_REPAIR_WHOLE_INVERSE.json",enc(dict(reason="First readonly screen reached authority serialization after its scope assertions, then treated complete MCP objects as JSON text. This sibling supplies their exact content text and preserves the full previous process and controller/request.",original_controller=oldc,current_controller=q["program"],original_request_utf8=oldq.decode(),current_request_utf8=enc({k:v for k,v in q.items()if k!="program"}).decode(),old_job=q["previous_failed"],records=fail_records)))
R=j(q["intake"]);U=j(q["unary_handoff"]);scope=j(U["scope"]);guard_evidence=j(U["independent_effect_guard_proof"])
for p,v in j(R["all_inputs"]).items():read(p,v)
bodies={n:read(v["file"]["path"],v["file"]).decode()for n,v in R["rows"].items()}
for n in q["guard_names"]:
 assert bodies[n]==scope["complete_guard_caller_bodies"][n]
 assert pin(bodies[n].encode())=={k:scope["guard_body_pins"][n][k]for k in("bytes","sha256")}
I=types.ModuleType("unchanged_typed_syntax_parser");exec(compile(read(q["parser"]["path"],q["parser"]),"syntax-only","exec"),I.__dict__)
E=types.ModuleType("independent_existing_guard_and_prefix_interpreter");exec(compile(read(U["independent_checker"]["path"],U["independent_checker"]),"independent-prefix","exec"),E.__dict__)
targets={n:I.parse_whole(bodies[n])for n in q["targets"]}
rows={}
for name,p,starts in [
 ("native_f32_nan_to_num",targets["native_f32_nan_to_num"],[("admit","refresh",["s","input"])]),
 ("native_f32_prelu",targets["native_f32_prelu"],[("admit_input","admit_weight",["s","input"]),("admit_weight","shape",["ws","ww"])])]:
 rr=[]
 for start,success,args in starts:
  for zero in(False,True):
   b=p["blocks"][start];env={n:("screen_arbitrary_entry",i,t)for i,(n,t)in enumerate(b["params"])}
   z=E.trace_region(p,start,env,{success},call_domains={"valid_f32":((0,0),)if zero else((1,2**64-1),)})
   assert len(z["events"])==1 and z["events"][0]["callee"]=={"function":"valid_f32"}and z["events"][0]["arguments"]==[env[x]for x in args]
   if zero:assert z["boundary"]=={"kind":"ret","values":[E.lit("u64",0)]}
   else:assert z["boundary"]["kind"]=="jump"and z["boundary"]["edges"][0]["to"]==success
   rr.append(dict(start=start,valid_return="zero"if zero else"all_nonzero_u64",trace=plain(z)))
 required={"admit"}if name.endswith("nan_to_num")else{"admit_input","admit_weight","weight_rank","refresh_input","refresh_weight"}
 for b in("allocate","layout","prepare","loop","element","complete","record_node"):assert required<=set(p["dominators"][b])
 rows[name]=dict(whole=R["rows"][name]["file"],callers=R["rows"][name]["callers"],prefix_partitions=rr,dominators=p["dominators"],typed_parameters=p["params"],operation_counts=dict(blocks=len(p["blocks"]),instructions=sum(len(b["ops"])for b in p["blocks"].values())))
P=targets["native_f32_prelu"];wr=[]
for accepted in(False,True):
 b=P["blocks"]["weight_rank"];env={n:("screen_arbitrary_weight_rank",i,t)for i,(n,t)in enumerate(b["params"])}
 z=E.trace_region(P,"weight_rank",env,{"refresh_input"},call_domains={"r43_local_getw_scan3920v1_16":((0,1),)if accepted else((2,2**64-1),)},terror_is_zero=True)
 assert [e["callee"]["function"]for e in z["events"]]==["r43_local_getw_scan3920v1_16"]+([]if accepted else["terror"])
 if accepted:assert z["boundary"]["edges"][0]["to"]=="refresh_input"
 else:assert z["boundary"]=={"kind":"ret","values":[E.lit("u64",0)]}
 wr.append(dict(weight_rank_closed_interval=[0,1]if accepted else[2,2**64-1],accepted=accepted,trace=plain(z)))
helper=targets["capacity_f32_elu_celu_gelu_forward_r46_v1"]
assert len({tuple(t["params"][i][1]for i in range(len(t["params"])))for t in targets.values()})==3
def calls(p,b):return [o["attrs"]["function"]for o in p["blocks"][b]["ops"]if o["op"]=="call"]
nan=targets["native_f32_nan_to_num"];pre=targets["native_f32_prelu"]
assert calls(nan,"allocate")==["dptr","r43_local_getw_scan3920v1_16","r43_local_getw_scan3920v1_16","tnew"]
assert calls(pre,"allocate")==["dptr","dptr","r43_local_getw_scan3920v1_16","r43_local_getw_scan3920v1_16","r43_local_getw_scan3920v1_16","tnew"]
assert calls(nan,"layout")==calls(pre,"layout")==["native_clamp_empty_layout"]
assert "native_clamp_empty_layout"not in R["rows"][helper["name"]]["callees"]
assert calls(nan,"record_node")==calls(pre,"record_node")==["record"]and"putw"in R["rows"][helper["name"]]["callees"]
diff=dict(status="DIRECT_WHOLE_DELEGATE_REJECTED_NO_NEW_TRANSFORM",distinct_full_ABIs={n:R["rows"][n]["ABI"]for n in q["targets"]},ordered_allocation_calls={n:calls(targets[n],"allocate")for n in q["targets"][:2]},nan_record=nan["blocks"]["record_node"]["raw"],prelu_record=pre["blocks"]["record_node"]["raw"],helper_whole=R["rows"][helper["name"]]["file"],all_helper_callers=R["rows"][helper["name"]]["callers"],reasons=["Nan and Prelu perform output-descriptor count reads after allocation and native_clamp_empty_layout.","Existing shared helper reads input count before allocation and selects different layout callees.","Prelu reads and records a real weight parent and performs weight-index and phase calls.","Existing shared helper performs parameter storage before record; Nan and Prelu do not.","A new sharing design would need a new full ordered opaque-event and arbitrary-mode proof; none is produced here."])
authority={}
live=q["intake_authority"];st=json.loads(live["status_raw"]);pr=json.loads(live["read_raw"])
assert st["job_id"]==live["job_id"]and st["launch_nonce"]==live["nonce"]and st["exit_code"]==0 and st["output_complete"]and st["output_durable"]
for key in("status_raw","read_raw"):authority[key]=put(O/"intake-authority"/(key+".json"),live[key].encode())
for leaf in("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"):
 raw=read(Path(q["job_root"])/live["job_id"]/leaf);authority[leaf]=put(O/"intake-authority"/leaf,raw)
 if leaf in("stdout.log","stderr.log"):
  s=pr[leaf.split(".")[0]];assert s["offset"]==0 and s["eof"]and s["size"]==len(raw)and bytes.fromhex(s["bytes_hex"])==raw
proof=put(O/"SELF_GUARDS_AND_DELEGATION_BOUNDARY.json",enc(dict(status="PASS_READONLY_EXISTING_SCOPE_AND_REJECT_DIRECT_DELEGATE",roots=rows,prelu_weight_rank=wr,prior_complete_guard_proof=U["independent_effect_guard_proof"],same_guard_whole_bodies=q["guard_names"],guard_semantics_bound_to_unchanged_bodies=True,comparison=diff,unchanged_all18_intake_bodies=R["rows"],no_new_optimization_or_qualification=True)))
au=put(O/"INTAKE_AUTHORITY.json",enc(authority));finish_watch();ap=put(O/"ALL_INPUTS.json",enc(watch))
out=dict(status="SEALED_READONLY_NAN_PRELU_SCOPE_DIRECT_DELEGATE_REJECTED",intake=q["intake"],context=R["current_whole_contexts"],controller=cp,request=qp,proof=proof,authority=au,previous_failure_and_full_repair=repair,all_inputs=ap,original_whole_functions=R["rows"],frozen_functions=4396,source_inverse82_client14=R["complete82_14_common_roundtrip"],no_candidate_or_source_cold_native_execution=True,no_machine_capacity_or_behavior_claim=True,helper_unchanged=True,retained_common_deficit_bytes=86016)
rp=put(O/"REPORT.json",enc(out));hp=put(O/"HANDOFF.json",enc(dict(status=out["status"],report=rp,proof=proof,authority=au,previous_failure_and_full_repair=repair,controller=cp,request=qp,intake=q["intake"],context=R["current_whole_contexts"],whole_functions={n:R["rows"][n]for n in q["targets"]})));print(json.dumps(dict(report=rp,handoff=hp,proof=proof,status=out["status"]),sort_keys=True),flush=True)
