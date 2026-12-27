"""Verify complete recorded originals; this module launches no native process."""
import ast,hashlib,json,math,struct,types
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def body(text,name):
 ns=[n for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name];need(len(ns)==1,"unique original function")
 n=ns[0];return "".join(text.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
def functions(text):
 lines=text.splitlines(keepends=True);out={}
 for n in ast.walk(ast.parse(text)):
  if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
   k=(n.name,n.col_offset);need(k not in out,"unique original method");out[k]="".join(lines[n.lineno-1:n.end_lineno])
 return out
def replay(obj,changes,reverse=False):
 x=json.loads(json.dumps(obj))
 for e in(reversed(changes)if reverse else changes):
  p=x
  for k in e["path"][:-1]:p=p[k]
  k=e["path"][-1];op=e["operation"]
  if reverse:op={"add":"remove","remove":"add","replace":"replace"}[op]
  before=e.get("after"if reverse else"before");after=e.get("before"if reverse else"after")
  if op=="add":need(k not in p,"new key");p[k]=after
  elif op=="remove":need(p[k]==before,"removed exact field");del p[k]
  else:need(p[k]==before,"exact field before");p[k]=after
 return x
def actual(a,wanted):
 need(set(a["six"])==set(a["whole_six_utf8"])=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"},"complete original six")
 raw={n:s.encode()for n,s in a["whole_six_utf8"].items()}
 for n,b in raw.items():need(pin(b)==ident(a["six"][n]),"original bytes "+n)
 rq=json.loads(raw["request.json"]);ex=json.loads(raw["exit.json"]);wi=json.loads(raw["exit.witness.json"]);api=a["api_status"]
 for x in(rq,ex,wi,api):need(x["job_id"]==a["job_id"]and x["launch_nonce"]==a["nonce"],"actual identity")
 need(wi["exit_sha256"]==pin(raw["exit.json"])["sha256"],"actual witness")
 for k,v in wanted["request"].items():need(rq[k]==v,"original request "+k)
 need(pin(raw["stdin.bin"])==wanted["stdin"]and rq["stdin_path"]==a["six"]["stdin.bin"]["path"],"original stdin")
 for x in(ex,api):
  need(x["exit_code"]==wanted["exit_code"]and x["output_complete"]and x["output_durable"]and not x["cancelled"]and not x["timed_out"],"complete actual terminal")
  for n in("stdout","stderr"):
   need(x["log_synced"][n]and not x["log_truncated"][n]and x["log_errors"][n]is None and x["log_bytes"][n]==dict(seen=len(raw[n+".log"]),stored=len(raw[n+".log"])),"complete original logs")
 need(api["terminal_publication_confirmed"]and api["automatic_retry"]is False,"actual API terminal")
 for n in("stdout","stderr"):
  s=a["api_streams"][n];b=raw[n+".log"]
  need(s["offset"]==0 and s["eof"]and s["next_offset"]==s["size"]==len(b)and bytes.fromhex(s["bytes_hex"])==s["text"].encode()==b,"whole API bytes")
 return raw
def preserved_cli_failure(a):
 names={"request.json","exit.json","exit.witness.json","stdout.log","stderr.log"}
 need(set(a["six"])==set(a["whole_six_utf8"])==names and a["original_stdin_absent"],"original CLI had no stdin")
 raw={n:s.encode()for n,s in a["whole_six_utf8"].items()}
 for n,b in raw.items():need(pin(b)==ident(a["six"][n]),"complete failed CLI raw file")
 rq=json.loads(raw["request.json"]);ex=json.loads(raw["exit.json"]);w=json.loads(raw["exit.witness.json"]);api=a["api_status"]
 for x in(rq,ex,w,api):need(x["job_id"]==a["job_id"]and x["launch_nonce"]==a["nonce"],"same preserved failed CLI")
 need("stdin_path"not in rq and w["exit_sha256"]==pin(raw["exit.json"])["sha256"],"original no-stdin and witness")
 for k in("executable","args","cwd","env","timeout_seconds","memory_max_bytes"):need(rq[k]==a["requested_launch"][k],"failed CLI exact original request")
 for x in(ex,api):
  need(x["exit_code"]==1 and x["output_complete"]and x["output_durable"]and not x["timed_out"]and not x["cancelled"],"complete failed CLI terminal")
  for n in("stdout","stderr"):need(x["log_bytes"][n]==dict(seen=len(raw[n+".log"]),stored=len(raw[n+".log"]))and x["log_synced"][n]and not x["log_truncated"][n]and x["log_errors"][n]is None,"failed CLI full logs")
 need(api["terminal_publication_confirmed"]and raw["stdout.log"]==b""and raw["stderr.log"].endswith(b"KeyError: 'api_status'\n"),"precise preserved record-reader failure")
 for n in("stdout","stderr"):
  s=a["api_streams"][n];b=raw[n+".log"]
  need(s["offset"]==0 and s["eof"]and s["next_offset"]==s["size"]==len(b)and bytes.fromhex(s["bytes_hex"])==s["text"].encode()==b,"full failed API stream")
 return True
def verify(files,before,after,spec,T,V):
 preserved_cli_failure(json.loads(files["PRESERVED_PUBLIC_CLI_V1_FAILURE.json"]))
 producer_failure=json.loads(files["PRESERVED_REVISION_PRODUCER_V2_FAILURE.json"]);actual(producer_failure,producer_failure["expected"])
 repair=json.loads(files["PUBLIC_RECORD_READER_FORWARD_INVERSE.json"]);v=repair["whole_before_utf8"].encode();current=repair["whole_after_utf8"].encode()
 need(current==open(__file__,"rb").read(),"exact final reader identity")
 for e in repair["changes"]:
  x=e["before"].encode();y=e["after"].encode();need(v.count(x)==1,"reader forward unique");v=v.replace(x,y,1)
 need(v==current,"whole reader forward")
 for e in reversed(repair["changes"]):
  x=e["before"].encode();y=e["after"].encode();need(v.count(y)==1,"reader inverse unique");v=v.replace(y,x,1)
 need(v==repair["whole_before_utf8"].encode(),"whole reader inverse")
 def J(n):return json.loads(files[n])
 H=J("FINAL_HANDOFF.json");R=J("FINAL_REPORT.json");N=J("NATIVE_REPORT.json");P=J("PARENT_NATIVE_REPORT.json")
 need(pin(files["FINAL_REPORT.json"])==ident(H["report"]),"collector final report")
 A=J("ACTUAL_AUTHORITIES.json");EA=J("EXPECTED_ACTUALS.json")
 labels={"parent_native","product_static_v1_failure","product_static_v2","control_preparation_v1_failure","control_preparation_v2","native_current","collector"}
 need(set(A)==set(EA)==labels,"seven complete actual stages")
 raw={n:actual(A[n],EA[n])for n in sorted(A)}
 need(EA["parent_native"]["exit_code"]==EA["native_current"]["exit_code"]==1,"original remaining differences preserved")
 crq=json.loads(raw["collector"]["request.json"]);need(crq["args"]==["-I","-S","-B","-c",files["COLLECTOR.py"].decode()]and raw["collector"]["stdin.bin"]==files["COLLECTOR_REQUEST.json"],"actual complete collector code and input")
 for n in("product_static_v1_failure","control_preparation_v1_failure"):need(EA[n]["exit_code"]==1 and raw[n]["stderr.log"],"preserved preparation failure")
 for n in("product_static_v2","control_preparation_v2","collector"):need(EA[n]["exit_code"]==0 and not raw[n]["stderr.log"],"complete actual success")
 need(pin(files["NATIVE_REPORT.json"])==ident(H["actual_native_report"])and pin(files["PARENT_NATIVE_REPORT.json"])==ident(H["parent_native_report"]),"whole old and new3043 reports")
 need(json.loads(raw["native_current"]["stdout.log"].splitlines()[-1])["report"]==H["actual_native_report"],"actual new report binding")
 need(json.loads(raw["parent_native"]["stdout.log"].splitlines()[-1])["report"]==H["parent_native_report"],"actual old report binding")
 need(json.loads(raw["collector"]["stdout.log"].splitlines()[-1])["report"]==H["report"],"actual complete readback")
 Q=J("NATIVE_REQUEST.json");L=J("NATIVE_LAUNCH.json");X=J("CQL_INVERSE.json")
 need(raw["native_current"]["stdin.bin"]==files["NATIVE_REQUEST.json"]and L["stdin"].encode()==files["NATIVE_REQUEST.json"],"whole actual input")
 need(L["timeout_seconds"]==1200 and L["memory_max_bytes"]==4294967296 and L["env"]=={"PYTHONHASHSEED":"0"}and L["cwd"]=="/home/qq/HeptaTorch-work","original native resources")
 need(L["args"]==["-I","-S","-B",Q["worker"]["path"]]and pin(files["NATIVE_CONTROLLER.py"])==ident(Q["worker"]),"original controller pin")
 for key in("controller","request","launch"):
  row=X[key];a=row["whole_before_utf8"].encode();b=row["whole_after_utf8"].encode()
  need(pin(a)==ident(row["before"])and pin(b)==ident(row["after"]),"whole CQL endpoints")
  if key=="controller":
   v=a
   for e in row["changes"]:
    x=e["before"].encode();y=e["after"].encode();need(v.count(x)==1,"unique control edit");v=v.replace(x,y,1)
   need(v==b,"whole control forward")
   for e in reversed(row["changes"]):
    x=e["before"].encode();y=e["after"].encode();need(v.count(y)==1,"unique control inverse");v=v.replace(y,x,1)
   need(v==a and functions(a.decode())==functions(b.decode()),"whole control inverse and original functions")
  else:
   need(replay(json.loads(a),row["changes"])==json.loads(b)and replay(json.loads(b),row["changes"],True)==json.loads(a),"all CQL field changes both ways")
 need([len(X[k]["changes"])for k in("controller","request","launch")]==[1,18,3],"exact explicit control change set")
 need(X["controller"]["whole_after_utf8"].encode()==files["NATIVE_CONTROLLER.py"]and X["request"]["whole_after_utf8"].encode()==files["NATIVE_REQUEST.json"]and X["launch"]["whole_after_utf8"].encode()==files["NATIVE_LAUNCH.json"],"actual CQL after")
 need(X["request"]["whole_before_utf8"].encode()==raw["parent_native"]["stdin.bin"],"actual unchanged parent input")
 PH=J("PRODUCT_HANDOFF.json");PI=J("PARENT_SOURCE_INDEX.json");CI=J("EFFECTIVE_SOURCE_INDEX.json");CX=J("CLIENT_INVERSE.json");IX=J("INDEX_INVERSE.json")
 need(N["native"]==P["native"]==Q["native"]==H["native"]==PH["native"],"same immutable native image")
 need(N["source_index"]==P["source_index"]==Q["source_index"]==PH["parent_source_index"],"original source/cold index unchanged")
 need(pin(files["PARENT_SOURCE_INDEX.json"])==ident(PH["parent_source_index"])and pin(files["EFFECTIVE_SOURCE_INDEX.json"])==ident(PH["effective_source_index"]),"actual full source indexes")
 need(IX["whole_before_utf8"].encode()==files["PARENT_SOURCE_INDEX.json"]and IX["whole_after_utf8"].encode()==files["EFFECTIVE_SOURCE_INDEX.json"],"whole index inverse")
 need(CI["source82"]==PI["source82"]==CX["source82_before"]==CX["source82_after"]and CI["limits"]==PI["limits"],"all82 and original14 limits unchanged")
 need(CX["native_before"]==CX["native_after"]==H["native"],"no native substitution")
 for group in("source82","client14","canonical_client14"):
  need(set(before[group])==set(after[group])==set(PI[group])==set(CI[group])and len(before[group])==(82 if group=="source82"else 14),"complete110 membership")
  for n,b in before[group].items():
   a=after[group][n];need(pin(b)==ident(PI[group][n])and pin(a)==ident(CI[group][n]),"every actual endpoint")
   if group=="source82":need(a==b,"no source change");continue
   row=CX[group][n];need(row["before"]==PI[group][n]and row["after"]==CI[group][n],"exact full client index")
   need(row["whole_before_utf8"].encode()==b and row["whole_after_utf8"].encode()==a,"whole client forward/inverse")
   if group=="client14"and n=="heptatorch/_tensor.py":
    need(row["changed"]and T.apply(b,spec)==a and T.inverse(a,spec)==b,"single method transform");V.verify(b,a,spec)
   else:need(a==b and not row["changed"],"other27 clients unchanged")
 need(CI["client14"]==N["client14"]and PI["client14"]==P["client14"],"actual14 before and after")
 oldq=json.loads(X["request"]["whole_before_utf8"])
 for k in("plan","reference","reference_authority","reference_controller","fixed_reference_controller","strict_comparer","owner_dependencies","common","python","native","source_index","cold_report","cold_authority","binding","binding_request"):need(Q[k]==oldq[k],"unchanged original gate "+k)
 ref=J("REFERENCE_REPORT.json");need(pin(files["REFERENCE_REPORT.json"])==ident(Q["reference"]),"fixed original reference")
 need(ref["status"]=="PASS_FIXED_TORCH_CAST_AUTOGRAD_OBSERVATIONS_ONLY"and len(ref["eleven_checks"])==11 and all(ref["eleven_checks"].values())and not ref["native_executed"],"original11 reference checks")
 ra=Q["reference_authority"];rr=json.loads(ra["whole_six_utf8"]["request.json"])
 rw=dict(request={k:rr[k]for k in("executable","args","cwd","env","timeout_seconds","memory_max_bytes","nice","cpu_quota_percent")},stdin=ident(ra["six"]["stdin.bin"]),exit_code=0)
 bound_reference=J("FIXED_REFERENCE_EXISTING_ACTUAL_API.json");need({k:bound_reference[k]for k in ra}==ra,"unchanged original reference six and report")
 rb=actual(bound_reference,rw);need(rr["timeout_seconds"]==300 and rr["memory_max_bytes"]==4294967296,"original reference resource")
 need(json.loads(rb["stdout.log"].splitlines()[-1])["report"]==Q["reference"],"original reference actual result")
 for name,e in(("PLAN.json",Q["plan"]),("REFERENCE_OBSERVATIONS.json",ref["observations"]),("STRICT_COMPARER.py",Q["strict_comparer"]),("FIXED_REFERENCE_CONTROLLER.py",Q["fixed_reference_controller"]),("COMMON.py",Q["common"])):need(pin(files[name])==ident(e),"original whole test "+name)
 plan=J("PLAN.json");expected=J("REFERENCE_OBSERVATIONS.json");oldobs=J("PARENT_OBSERVATIONS.json");newobs=J("CURRENT_OBSERVATIONS.json")
 olddiff=J("PARENT_DIFFERENCES.json");newdiff=J("CURRENT_DIFFERENCES.json")
 for name,e in(("CURRENT_OBSERVATIONS.json",N["observations"]),("CURRENT_DIFFERENCES.json",N["differences"]),("PARENT_OBSERVATIONS.json",P["observations"]),("PARENT_DIFFERENCES.json",P["differences"])):need(pin(files[name])==ident(e),"original complete observation "+name)
 need(len(plan["cases"])==len(expected)==len(oldobs)==len(newobs)==3043,"whole original population")
 need([c["id"]for c in plan["cases"]]==[c["case_id"]for c in oldobs]==[c["case_id"]for c in newobs]==[c["case_id"]for c in expected]==list(range(3043)),"original order")
 S=types.ModuleType("whole_original_diff");S.__dict__.update(math=math,struct=struct,json=json)
 code=body(files["STRICT_COMPARER.py"].decode(),"diff");exec(compile(code,"original_strict_diff","exec"),S.__dict__)
 need(pin(code.encode())==R["strict_comparer_body"],"original diff body")
 targets=[2788,2789,2790,2791];changed=[];opass=[];npass=[];od=[];nd=[];index=[];target_rows=[]
 allowed={"/backward/0/result/error/"+n for n in("message","qualified_type","type")}
 for i,(c,w,b,a)in enumerate(zip(plan["cases"],expected,oldobs,newobs)):
  x=S.diff(w,b);y=S.diff(w,a);z=S.diff(b,a);same=enc(b)==enc(a)
  if x:od.append(dict(case=c,fields=x,expected=w,actual=b))
  else:opass.append(i)
  if y:nd.append(dict(case=c,fields=y,expected=w,actual=a))
  else:npass.append(i)
  if not same:changed.append(dict(case_id=i,whole_before=b,whole_after=a,before=pin(enc(b)),after=pin(enc(a)),changed_fields=z))
  if i in targets:
   need(len(x)==3 and not y and len(z)==3 and {f["path"]for f in z}==allowed,"four complete original error cases")
   target_rows.append(dict(case=c,expected=w,before=b,after=a,before_fields=x,after_fields=y,changed_fields=z))
  else:need(same,"all3039 other original observations byte-identical")
  index.append(dict(case_id=i,old_matched=not x,matched=not y,old_fields=len(x),fields=len(y),whole_observation_byte_equal=same,kind=a["kind"]))
 need(od==olddiff and nd==newdiff and index==J("ALL3043_INDEX.json"),"both entire original comparisons")
 need(changed==J("OBSERVATION_INVERSE.json")and target_rows==J("FOUR_CASES.json"),"all four complete observation inverses")
 need(sorted(set(npass)-set(opass))==targets and not(set(opass)-set(npass)),"exact4 improvement no regression")
 count=dict(cases=3043,observed=3043,matched=len(npass),mismatched=len(nd),fields=sum(len(x["fields"])for x in nd),values=sum(x["kind"]=="value"for x in newobs),errors=sum(x["kind"]=="error"for x in newobs))
 oldcount=dict(cases=3043,observed=3043,matched=len(opass),mismatched=len(od),fields=sum(len(x["fields"])for x in od),values=sum(x["kind"]=="value"for x in oldobs),errors=sum(x["kind"]=="error"for x in oldobs))
 need(count==N["counts"]==H["counts"]==R["counts"]and oldcount==P["counts"]==H["parent_counts"]==R["parent_counts"],"complete actual counts")
 need(count["matched"]==163 and oldcount["matched"]==159 and count["fields"]==5380,"exact limited result")
 W=J("OWNER_WIRE_VERIFICATION.json");need(pin(files["OWNER_WIRE_VERIFICATION.json"])==ident(H["full_Owner_wire_verification"]),"original full readback proof")
 need(J("HOST_ARTIFACT_INDEX.json")==N["artifacts"]and len(N["artifacts"])==17015 and sum(e["bytes"]for e in N["artifacts"].values())==521638787,"all retained original artifacts")
 need(len(N["batches"])==len(W["batches"])==24 and len(N["actual_children"])==48,"all original batches")
 frames=owners=0
 for b,w in zip(N["batches"],W["batches"]):
  need(b["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"and b["replay"]["all_wire_bytes_equal"],"original full wire replay")
  need(w["index"]==b["index"]and w["frames"]==b["replay"]["frames"]and w["Owner_reads"]==b["replay"]["owner_reads"],"complete batch readback identity")
  need(w["all_owner_raw_bytes_redecoded"]and w["all_eight_tables_and_all_live84_descriptors_equal"]and w["request_and_response_bytes_equal"]and w["two_clean_processes"]and w["only_descriptor_pages_remain"],"complete original readback obligations")
  for t in(b["native_terminal"],b["replay"]["terminal"]):
   need(t["exit_code"]==0 and t["clean_eof"]and t["process_stopped"]and t["error"]is None and t["cleanup_errors"]==[]and t["stderr"]["bytes"]==t["stdout_after_responses"]["bytes"]==0,"all48 original clean terminals")
  owner=b["replay"]["owner"];need(owner["status"]=="PASS"and len(owner["records"])==owner["reads"]==owner["expected_reads"]==w["Owner_reads"],"all original Owner replay rows")
  need(all(r["equal"]for r in owner["records"]),"all original Owner bytes compared")
  frames+=w["frames"];owners+=w["Owner_reads"]
 need(frames==W["frames"]==R["frames"]==231159 and owners==W["Owner_reads"]==R["Owner_reads"]==12957,"all original complete counts")
 need(R["all3039_other_observations_byte_equal"]and R["regressed_ids"]==[]and R["full_SOURCE"]is None and R["full_PyTorch_qualification"]is False,"limited acceptance")
 return dict(status="PASS_RECORDED_FOUR_BACKWARD_ERRORS_AND_COMPLETE3043_DELTA",counts=count,parent_counts=oldcount,newly_matched_ids=targets,other3039_observations_byte_equal=True,regressed_ids=[],recorded_frames=frames,recorded_Owner_reads=owners,recorded_clean_processes=48,raw_frame_and_owner_files_in_package=False,native_executed=False,compiler_executed=False,Torch_executed=False,full_SOURCE=None,full_PyTorch_qualification=False)
