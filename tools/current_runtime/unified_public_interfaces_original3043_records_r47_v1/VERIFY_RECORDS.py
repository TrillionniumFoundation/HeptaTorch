"""Recompute complete original3043 comparisons and verify exact recorded execution evidence."""
import ast,hashlib,json,math
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def actual(a,expected):
 six=a["whole_six_utf8"];need(set(six)==set(a["six"])=={"request.json","stdin.bin","exit.json","exit.witness.json","stdout.log","stderr.log"},"six original records")
 b={n:v.encode()for n,v in six.items()}
 for n,v in b.items():need(pin(v)==ident(a["six"][n]),"whole original raw "+n)
 r=json.loads(b["request.json"]);e=json.loads(b["exit.json"]);w=json.loads(b["exit.witness.json"]);s=a["api_status"]
 for x in(r,e,w,s):need(x["job_id"]==a["job_id"]and x["launch_nonce"]==a["nonce"],"actual job and nonce")
 need(w["exit_sha256"]==pin(b["exit.json"])["sha256"],"terminal witness")
 for k,v in expected["request"].items():need(r[k]==v,"original execution request "+k)
 need(pin(b["stdin.bin"])==expected["stdin"],"original full input")
 need(r["stdin_path"]==a["six"]["stdin.bin"]["path"],"original stdin path")
 for x in(e,s):
  need(x["exit_code"]==expected["exit_code"]and x["output_complete"]and x["output_durable"]and not x["cancelled"]and not x["timed_out"],"actual full terminal")
  for n in("stdout","stderr"):need(x["log_synced"][n]and not x["log_truncated"][n]and x["log_errors"][n]is None and x["log_bytes"][n]==dict(seen=len(b[n+".log"]),stored=len(b[n+".log"])),"whole durable logs")
 need(s["terminal_publication_confirmed"]and s["automatic_retry"]is False and a["api_streams"]["job_id"]==a["job_id"],"actual API completion")
 for n in("stdout","stderr"):
  v=a["api_streams"][n];need(v["offset"]==0 and v["eof"]and v["size"]==v["next_offset"]==len(b[n+".log"])and bytes.fromhex(v["bytes_hex"])==v["text"].encode()==b[n+".log"],"whole API byte streams")
 if expected.get("preserved_failure"):
  need(expected["exit_code"]==1 and bool(b["stderr.log"])and not b["stdout.log"],"preserved package preparation failure");return None
 need(not b["stderr.log"],"empty actual stderr")
 return json.loads(b["stdout.log"].splitlines()[-1])

def verify(F):
 get=lambda n:json.loads(F[n])
 A=get("ACTUALS.json");E=get("EXPECTED_ACTUALS.json");Q=get("RECORD_INPUTS.json")
 need(set(A)==set(E)=={"reference","base_native","matching_native","canonical_native","matching_delta","canonical_delta","matching_readback","canonical_readback","failed_delta"},"complete actual stage set")
 terminal={k:actual(a,E[k])for k,a in A.items()}
 ref=get("REFERENCE_REPORT.json");plan=get("PLAN.json");wanted=get("REFERENCE_OBSERVATIONS.json")
 need(ref["status"]=="PASS_FIXED_TORCH_CAST_AUTOGRAD_OBSERVATIONS_ONLY"and len(ref["eleven_checks"])==11 and all(ref["eleven_checks"].values()),"original fixed reference")
 need(terminal["reference"]["report"]==Q["reference"]and pin(F["REFERENCE_REPORT.json"])==ident(Q["reference"]),"reference actual report")
 need(pin(F["REFERENCE_OBSERVATIONS.json"])==ident(ref["observations"])and len(wanted)==len(plan["cases"])==3043,"whole fixed reference population")
 need(pin(F["PLAN.json"])==ident(Q["plan"])and pin(F["STRICT_COMPARER.py"])==ident(Q["strict_comparer"]),"whole original plan/comparer")
 tree=ast.parse(F["STRICT_COMPARER.py"]);nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="diff"];need(len(nodes)==1,"unique original comparer")
 n=nodes[0];diffcode="".join(F["STRICT_COMPARER.py"].decode().splitlines(keepends=True)[n.lineno-1:n.end_lineno]);env=dict(math=math);exec(compile(diffcode,"original_strict_diff","exec"),env);diff=env["diff"]
 need([c["id"]for c in plan["cases"]]==[x["case_id"]for x in wanted]==list(range(3043)),"complete ordered original cases")
 runs={};observations={};fields={}
 for role in("base","matching","canonical"):
  R=get(role.upper()+"_REPORT.json");obs=get(role.upper()+"_OBSERVATIONS.json");runs[role]=R;observations[role]=obs
  need(terminal[role+"_native"]["report"]==Q[role+"_report"]and pin(F[role.upper()+"_REPORT.json"])==ident(Q[role+"_report"]),"whole native report")
  need(R["status"]=="FAIL_NATIVE_CAST_AUTOGRAD_DIFFERENCES"and R["plan"]==Q["plan"]and R["reference"]==Q["reference"]and R["strict_comparer"]==Q["strict_comparer"],"unchanged native population/reference/comparer")
  need(R["native"]["sha256"]==Q["native"]["sha256"]and R["source_index"]==Q["source_index"],"same bound native image/source")
  need(not R["Python_numerical_fallback"]and not R["Torch_executed"]and not R["SOURCE_admission"]and not R["full_PyTorch_qualification"],"native observation scope")
  need(pin(F[role.upper()+"_OBSERVATIONS.json"])==ident(R["observations"])and len(obs)==3043 and [o["case_id"]for o in obs]==list(range(3043)),"all original observations")
  ds=[diff(w,g)for w,g in zip(wanted,obs)];fields[role]=ds
  expected=[dict(case=c,fields=d,expected=w,actual=g)for c,w,g,d in zip(plan["cases"],wanted,obs,ds)if d]
  need(pin(enc(expected))==ident(R["differences"]),"reconstruct complete original differences bytes")
  counts=dict(cases=3043,observed=3043,matched=sum(not d for d in ds),mismatched=sum(bool(d)for d in ds),fields=sum(map(len,ds)),values=sum(o["kind"]=="value"for o in obs),errors=sum(o["kind"]!="value"for o in obs))
  need(counts==R["counts"],"all original counts")
  need(counts["matched"]==(175 if role=="base"else 179),"recorded exact finite counts")
  aq=json.loads(A[role+"_native"]["whole_six_utf8"]["stdin.bin"]);r=json.loads(A[role+"_native"]["whole_six_utf8"]["request.json"])
  need(r["timeout_seconds"]==1200 and r["memory_max_bytes"]==4294967296 and r["env"]=={"PYTHONHASHSEED":"0"}and r["cwd"]=="/home/qq/HeptaTorch-work","original native resources")
  need(r["args"]==["-I","-S","-B",aq["worker"]["path"]]and aq["plan"]==Q["plan"]and aq["reference"]==Q["reference"],"original native control")
  need(pin(F[role.upper()+"_WORKER.py"])==ident(aq["worker"]),"whole original worker")
  need(len(R["batches"])==R["expected_native_sessions"]==24 and len(R["actual_children"])==48,"complete original native/replay population")
  for child in R["actual_children"]:need(child==dict(executable=R["native"]["path"],argv=[R["native"]["path"]],cwd=None,env={"PATH":""}),"direct native child")
  for batch in R["batches"]:need(batch["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"and batch["audit_after_release"]is True,"original batch release/replay")
  if role!="base":
   target=Q["interface_effective_index"]["client14"if role=="matching"else"canonical_client14"]
   need(R["client14"]==target,"exact unified actual client interface")
   need(R["client_overlay"]["status"]=="PASS_BOUND_UNIFIED_DEFAULT_GRAPH_AND_SEED_INTERFACES","bound unified selector")
   rb=get(role.upper()+"_READBACK.json")
   need(terminal[role+"_readback"]["report"]==Q[role+"_readback"]and pin(F[role.upper()+"_READBACK.json"])==ident(Q[role+"_readback"]),"whole actual readback report")
   need(rb["status"]=="PASS_ORIGINAL3043_FULL_ARTIFACT_WIRE_OWNER_READBACK_ONLY"and rb["native_report"]==Q[role+"_report"]and rb["native_actual_job"]==A[role+"_native"]["job_id"],"actual collector identity")
   need(rb["counts"]==counts and rb["artifacts_fully_read"]==len(R["artifacts"])==17015 and rb["watched_inputs_fully_read"]==len(R["watched_inputs"])==1707,"complete original collector counts")
   need(rb["all48_children_exit0"]and len(rb["batches"])==24 and rb["owner_reads"]==12957,"complete children/Owner collection")
   need(sum(b["frames"]for b in rb["batches"])==rb["complete_frames"]==(239705 if role=="matching"else 184551),"complete recorded frame counts")
   need(sum(b["owner_reads"]for b in rb["batches"])==12957,"complete recorded Owner population")
   for b in rb["batches"]:need(b["all84_and_all8_redecoded"]and b["whole_wire_replay_equal"]and b["both_processes_exit0"]and b["descriptor_only_after_release"],"recorded complete Owner/wire invariants")
 for name,left,right in(("matching","base","matching"),("canonical","matching","canonical")):
  D=get(name.upper()+"_DELTA.json")
  need(terminal[name+"_delta"]["report"]==Q[name+"_delta"]and pin(F[name.upper()+"_DELTA.json"])==ident(Q[name+"_delta"]),"whole actual complete delta")
  need(D["parent"]==Q[left+"_report"]and D["candidate"]==Q[right+"_report"]and D["original_diff"]==diffcode,"exact original delta targets/comparer")
  changes=[]
  for i,(a,b)in enumerate(zip(observations[left],observations[right])):
   if a!=b:changes.append(dict(case=plan["cases"][i],expected=wanted[i],before=a,after=b,before_fields=fields[left][i],after_fields=fields[right][i],observation_fields=diff(a,b)))
  new=[i for i,(a,b)in enumerate(zip(fields[left],fields[right]))if a and not b];reg=[i for i,(a,b)in enumerate(zip(fields[left],fields[right]))if not a and b]
  need(changes==D["all_changed_case_records"]and len(changes)==D["changed_observations"]and 3043-len(changes)==D["unchanged_observations"],"all complete changed/unchanged records")
  need(new==D["newly_matched"]==([2788,2789,2790,2791]if name=="matching"else[])and reg==D["matched_to_mismatched"]==[],"exact gains and no matched regressions")
 need(F["MATCHING_OBSERVATIONS.json"]==F["CANONICAL_OBSERVATIONS.json"],"all3043 interface observations byte-identical")
 inv=get("FAILED_DELTA_REQUEST_INVERSE.json");old,new=inv["before"],inv["after"]
 need(old["args"]==new["args"]and old["timeout_seconds"]==new["timeout_seconds"]==120 and old["memory_max_bytes"]==new["memory_max_bytes"]==1073741824,"unchanged original delta control/resources")
 oq=json.loads(old["stdin"]);nq=json.loads(new["stdin"])
 need({k for k in old if old[k]!=new[k]}=={"stdin","idempotency_key"}and {k for k in oq if oq[k]!=nq[k]}=={"parent","output"},"explicit path/output correction only")
 need(ident(oq["parent"])==ident(nq["parent"])==ident(Q["base_report"])and nq["parent"]==Q["base_report"],"original complete parent identity retained")
 need(json.loads(A["failed_delta"]["whole_six_utf8"]["stdin.bin"])==oq and json.loads(A["matching_delta"]["whole_six_utf8"]["stdin.bin"])==nq,"actual failed/corrected input identity")
 return dict(status="PASS_UNIFIED_ORIGINAL3043_COMPLETE_COMPARISONS_AND_RECORDED_READBACK",base_counts=runs["base"]["counts"],matching_counts=runs["matching"]["counts"],canonical_counts=runs["canonical"]["counts"],newly_matched=[2788,2789,2790,2791],matched_regressions=[],unchanged_from_base=3039,both_interface_observations_byte_identical=True,matching_frames=239705,canonical_frames=184551,Owner_snapshots_each=12957,clean_children_each=48,artifacts_each=17015,original_case_population=3043,complete_actual_jobs=len(A),native_executed=False,Torch_executed=False,compiler_executed=False,raw_wire_and_Owner_rerun=False,full_SOURCE_admission=None,full_PyTorch_qualification=None,default_profile_changed=False)
