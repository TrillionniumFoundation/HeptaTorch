"""Recompute complete canonical original3043 observations and verify recorded actual jobs."""
import ast,hashlib,json,math,struct
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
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

def verify(F,before,graph,after,parent_records,strict_source):
 J=lambda n:json.loads(F[n])
 need(pin(strict_source)==dict(bytes=1881,sha256="e71ee956c56406a0de899a88205994fb5f4a3714ad4c95182e63d96218160976"),"frozen source-owned comparer")
 nodes=[n for n in ast.parse(strict_source).body if isinstance(n,ast.FunctionDef)and n.name=="diff"];need(len(nodes)==1,"one original comparer")
 n=nodes[0];diff_code="".join(strict_source.decode().splitlines(keepends=True)[n.lineno-1:n.end_lineno]);ns=dict(math=math,struct=struct,json=json);exec(compile(diff_code,"original_strict_diff","exec"),ns);diff=ns["diff"]
 P=J("PLAN.json");reference=J("REFERENCE_REPORT.json");W=J("REFERENCE_OBSERVATIONS.json")
 need(pin(F["PLAN.json"])==dict(bytes=4563016,sha256="2df008a1a3b446bd001f854f7ac799825a1c7d6b516559b0b0beed9b97800069"),"whole frozen3043 plan")
 need(pin(F["REFERENCE_REPORT.json"])==dict(bytes=10905,sha256="10bf72735330a0df5a92a8545a6962e4f5dd6b10720b8151d9570401a92f2472"),"original reference report")
 need(pin(F["REFERENCE_OBSERVATIONS.json"])==ident(reference["observations"])and len(P["cases"])==len(W)==3043,"whole reference population")
 need([r["case_id"]for r in W]==[c["id"]for c in P["cases"]]==list(range(3043)),"all original order")
 need(reference["status"]=="PASS_FIXED_TORCH_CAST_AUTOGRAD_OBSERVATIONS_ONLY"and len(reference["eleven_checks"])==11 and all(reference["eleven_checks"].values()),"original reference checks")
 A=J("ACTUALS.json");E=J("EXPECTED_ACTUALS.json");names={"prepare_graph","baseline_native","graph_native","baseline_delta","graph_delta","baseline_readback","graph_readback","prepare_errors","final_native","final_delta","matching_delta","final_readback","reference"}
 need(set(A)==set(E)==names,"all13 actual records")
 terminals={name:actual(A[name],E[name])for name in sorted(names)}
 extra=J("PACKAGE_RECOVERY_ACTUALS.json");extra_expected=J("PACKAGE_RECOVERY_EXPECTED.json")
 need(set(extra)==set(extra_expected)=={"missing_observation_failure","exact_observation_restoration"},"preserved package recovery population")
 extra_terminals={n:actual(extra[n],extra_expected[n])for n in sorted(extra)}
 restoration=J("EXACT_OBSERVATION_RESTORATION.json");need(pin(F["EXACT_OBSERVATION_RESTORATION.json"])==ident(extra_terminals["exact_observation_restoration"]["report"])and restoration["status"]=="PASS_EXACT_ORIGINAL_OBSERVATION_RESTORATION"and restoration["all_original_recorded_bytes_and_sha256_equal"]and not restoration["new_observations_generated"]and not restoration["native_executed"],"exact restoration only")
 need(terminals["reference"]["report"]==J("REFERENCE_ACTUAL.json")["report"],"actual reference")
 reference_rq=json.loads(A["reference"]["whole_six_utf8"]["request.json"])
 need(reference_rq["timeout_seconds"]==300 and reference_rq["memory_max_bytes"]==4294967296,"original reference resources")
 peer=json.loads(parent_records["NATIVE3043_REPORT.json"]);peer_actual=json.loads(parent_records["ACTUALS.json"])["native3043"];peer_q=json.loads(peer_actual["whole_six_utf8"]["stdin.bin"])
 need(peer["counts"]==dict(cases=3043,observed=3043,matched=175,mismatched=2868,fields=5302,values=384,errors=2659),"complete recorded E peer")
 native=peer["native"];need(native["bytes"]==16769024 and native["sha256"]=="a88b8cfb043916c019f7830a6b5da61ed8811d18472c9b5976d1ab8556e481d4","same E image")
 worker=F["NATIVE_CANONICAL_WORKER.py"];oldworker=F["PARENT_MATCHING_WORKER.py"];projection=J("WORKER_SELECTION_FORWARD_INVERSE.json")
 need(pin(oldworker)==dict(bytes=14916,sha256="86fca0999f5845c09bf3d4647e1b7d677c89a7dac5999298b508ae39e255e04e")and pin(worker)==dict(bytes=14972,sha256="113f0f358f24080c238e9ff60705c056ecc3eecdc467f323b60d674b21e8816d"),"whole original and selected controller")
 need(projection["whole_before_utf8"].encode()==oldworker and projection["whole_after_utf8"].encode()==worker,"whole selection proof")
 a,b=projection["literal_edit"]["before"],projection["literal_edit"]["after"]
 need(oldworker.decode().count(a)==worker.decode().count(b)==1 and oldworker.decode().replace(a,b,1)==worker.decode()and worker.decode().replace(b,a,1)==oldworker.decode(),"selection inverse")
 need(oldworker.split(b"batch_size=128;",1)[1]==worker.split(b"batch_size=128;",1)[1],"original whole comparison and Owner tail")
 def functions(raw):return{n.name:ast.dump(n,include_attributes=False)for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 need(functions(oldworker)==functions(worker),"all original functions and classes")
 source_groups={"baseline":before["canonical_client14"],"graph":graph["canonical_client14"],"final":after["canonical_client14"]}
 expected_counts={"baseline":(24,3019,6327),"graph":(122,2921,5815),"final":(175,2868,5302)}
 reports={};obs={};rows={};rebuilt={};qualifications={}
 for name in("baseline","graph","final"):
  N=J(name.upper()+"_REPORT.json");reports[name]=N
  need(pin(F[name.upper()+"_REPORT.json"])==ident(terminals[name+"_native"]["report"]),"whole original native report")
  q=json.loads(A[name+"_native"]["whole_six_utf8"]["stdin.bin"]);rq=json.loads(A[name+"_native"]["whole_six_utf8"]["request.json"])
  need(rq["args"]==["-I","-S","-B",q["worker"]["path"]]and pin(worker)==ident(q["worker"]),"actual unchanged observer")
  need(rq["timeout_seconds"]==1200 and rq["memory_max_bytes"]==4294967296 and rq["env"]=={"PYTHONHASHSEED":"0"}and rq["cwd"]=="/home/qq/HeptaTorch-work"and rq["nice"]==0 and rq["cpu_quota_percent"]is None,"all original native resources")
  for k in("plan","reference","reference_authority","reference_controller","fixed_reference_controller","strict_comparer","common","owner_dependencies","python","native","source_index","cold_report","cold_authority","binding","binding_request","original_worker","original_native_actual_request"):
   need(q[k]==peer_q[k],"unchanged original native input "+k)
  inverse=J(name.upper()+"_CQL_INVERSE.json")
  need(pin(F[name.upper()+"_CQL_INVERSE.json"])==ident(q["cast_controller_request_inverse"]),"actual full CQL inverse")
  previous_input=A["graph_native"]["whole_six_utf8"]["stdin.bin"].encode()if name=="final"else peer_actual["whole_six_utf8"]["stdin.bin"].encode()
  previous_worker=worker if name=="final"else oldworker
  for part,before_bytes,after_bytes in(("controller",previous_worker,worker),("request",previous_input,enc({k:v for k,v in q.items()if k!="cast_controller_request_inverse"}))):
   x=inverse[part];need(x["whole_before_utf8"].encode()==before_bytes and x["whole_after_utf8"].encode()==after_bytes and pin(before_bytes)==ident(x["before"])and pin(after_bytes)==ident(x["after"]),"whole CQL endpoints")
   at=x["before_offset"];removed=x["removed_utf8"].encode();inserted=x["inserted_utf8"].encode()
   need(before_bytes[at:at+len(removed)]==removed and before_bytes[:at]+inserted+before_bytes[at+len(removed):]==after_bytes and after_bytes[:at]+removed+after_bytes[at+len(inserted):]==before_bytes,"complete CQL forward inverse")
  need(inverse["request"]["after_without_inverse_pin"]=={k:v for k,v in q.items()if k!="cast_controller_request_inverse"},"whole original request binding")
  need(q["client_kind"]==N["client_kind"]=="canonical"and N["native"]==native and N["source_index"]==peer["source_index"]and N["cold_report"]==peer["cold_report"],"same canonical native/source")
  need({n:ident(e)for n,e in N["client14"].items()}=={n:pin(b)for n,b in source_groups[name].items()},"all actual canonical14")
  need(N["status"]=="FAIL_NATIVE_CAST_AUTOGRAD_DIFFERENCES"and N.get("failure")is None and not N["Python_numerical_fallback"]and not N["Torch_executed"]and not N["SOURCE_admission"],"original partial comparison preserved")
  ob=F[name.upper()+"_OBSERVATIONS.json"];need(pin(ob)==ident(N["observations"]),"all original observation bytes");O=json.loads(ob);obs[name]=O
  need(len(O)==3043 and[o["case_id"]for o in O]==list(range(3043)),"complete original observation order")
  dr=[diff(w,g)for w,g in zip(W,O)];rows[name]=dr
  counts=dict(cases=3043,observed=3043,matched=sum(not d for d in dr),mismatched=sum(bool(d)for d in dr),fields=sum(map(len,dr)),values=sum(g["kind"]=="value"for g in O),errors=sum(g["kind"]!="value"for g in O))
  need(counts==N["counts"]and(counts["matched"],counts["mismatched"],counts["fields"])==expected_counts[name]and counts["values"]==384 and counts["errors"]==2659,"entire original comparison")
  complete_diff=[dict(case=c,fields=d,expected=w,actual=g)for c,w,g,d in zip(P["cases"],W,O,dr)if d]
  diff_bytes=enc(complete_diff);need(pin(diff_bytes)==ident(N["differences"]),"exact original DIFFERENCES bytes reconstructed")
  rebuilt[name]=pin(diff_bytes);del diff_bytes,complete_diff
  R=J(name.upper()+"_READBACK.json");need(pin(F[name.upper()+"_READBACK.json"])==ident(terminals[name+"_readback"]["report"]),"complete actual readback report")
  readq=json.loads(A[name+"_readback"]["whole_six_utf8"]["stdin.bin"]);rr=json.loads(A[name+"_readback"]["whole_six_utf8"]["request.json"])
  need(rr["args"]==["-I","-S","-B","-c",F["FULL_READBACK.py"].decode()]and rr["timeout_seconds"]==600 and rr["memory_max_bytes"]==4294967296,"unchanged actual full collector")
  need(readq["native_actual"]==A[name+"_native"]and readq["native_report"]==terminals[name+"_native"]["report"],"actual collector input binding")
  need(R["native_report"]==terminals[name+"_native"]["report"]and R["native_actual_job"]==A[name+"_native"]["job_id"]and R["native_actual_exit_code"]==1 and R["native"]==native and R["counts"]==counts,"same-image readback")
  need(R["status"]=="PASS_ORIGINAL3043_FULL_ARTIFACT_WIRE_OWNER_READBACK_ONLY"and R["all48_children_exit0"]and R["owner_reads"]==12957,"all Owner reads")
  need(R["complete_frames"]==({"baseline":79586,"graph":184471,"final":184471}[name])and R["artifacts_fully_read"]==({"baseline":17009,"graph":17015,"final":17015}[name]),"complete original extent")
  need(len(N["batches"])==len(R["batches"])==24 and len(N["actual_children"])==48,"all24 batches and48 processes")
  for c in N["actual_children"]:need(c==dict(executable=native["path"],argv=[native["path"]],cwd=None,env={"PATH":""}),"only the original native process")
  for nb,rb in zip(N["batches"],R["batches"]):
   need(nb["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"and nb["audit_after_release"]is True and nb["replay"]["all_wire_bytes_equal"],"whole native execution and release")
   need(all(rb[k]for k in("all84_and_all8_redecoded","whole_wire_replay_equal","both_processes_exit0","descriptor_only_after_release")),"complete Owner and wire proof")
   for t in(nb["native_terminal"],nb["replay"]["terminal"]):
    need(t["exit_code"]==0 and t["clean_eof"]and t["process_stopped"]and t["error"]is None and not t["cleanup_errors"]and t["stderr"]["bytes"]==t["stdout_after_responses"]["bytes"]==0,"all48 clean terminals")
  qualifications[name]=dict(counts=counts,frames=R["complete_frames"],owner_reads=R["owner_reads"],artifacts=R["artifacts_fully_read"],native_job=A[name+"_native"]["job_id"])
 need(pin(F["FINAL_OBSERVATIONS.json"])==ident(peer["observations"]),"complete matching/canonical observation byte equality")
 obs["matching"]=obs["final"];rows["matching"]=rows["final"];reports["matching"]=peer
 pairs=(("baseline_delta","matching","baseline",173,2870,0,151),("graph_delta","baseline","graph",104,2939,98,0),("final_delta","graph","final",69,2974,53,0),("matching_delta","matching","final",0,3043,0,0))
 for label,old,new,changed,unchanged,new_matches,regressions in pairs:
  D=J(label.upper()+".json");need(pin(F[label.upper()+".json"])==ident(terminals[label]["report"]),"complete actual delta report")
  dq=json.loads(A[label]["whole_six_utf8"]["stdin.bin"]);drq=json.loads(A[label]["whole_six_utf8"]["request.json"])
  need(dq["candidate"]==terminals[new+"_native"]["report"]and dq["plan"]==peer["plan"]and dq["reference"]==peer["reference"]and dq["comparer"]==peer["strict_comparer"],"original delta inputs")
  need(drq["args"]==["-I","-S","-B","-c",F["DELTA_CONTROLLER.py"].decode()]and drq["timeout_seconds"]==120 and drq["memory_max_bytes"]==1073741824,"original delta code and resources")
  changes=[dict(case=P["cases"][i],expected=W[i],before=a,after=b,before_fields=rows[old][i],after_fields=rows[new][i],observation_fields=diff(a,b))for i,(a,b)in enumerate(zip(obs[old],obs[new]))if a!=b]
  nm=[i for i,(a,b)in enumerate(zip(rows[old],rows[new]))if a and not b];reg=[i for i,(a,b)in enumerate(zip(rows[old],rows[new]))if not a and b]
  need(D["original_diff"]==diff_code and D["all_changed_case_records"]==changes and D["counts"]==[reports[old]["counts"],reports[new]["counts"]],"all changed cases and complete comparison")
  need(D["newly_matched"]==nm and D["matched_to_mismatched"]==reg and len(nm)==new_matches and len(reg)==regressions and len(changes)==D["changed_observations"]==changed and D["unchanged_observations"]==unchanged,"complete delta exact scope")
 need(before["source82"]==after["source82"]and before["client14"]==after["client14"],"all82 and matching14 unchanged")
 return dict(status="PASS_CANONICAL_SOURCE_AND_COMPLETE_RECORDED3043",recorded_native=native,qualifications=qualifications,graph_newly_matched=98,error_methods_newly_matched=53,matching_canonical_all3043_observation_bytes_equal=True,remaining_original_mismatches=2868,rebuilt_original_differences=rebuilt,all_original_resources_preserved=True,all_original_failures_preserved=True,raw_owner_and_wire_files_in_package=False,native_executed=False,Torch_executed=False,full_SOURCE_admission=None,full_PyTorch_qualification=None)
