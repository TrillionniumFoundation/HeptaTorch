"""Reconstruct and check immutable recorded evidence; never execute native code or Torch."""
import ast,base64,hashlib,json,lzma,math,pathlib,struct,types
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def verify(root):
 ix=json.loads((root/"RECORDS_INDEX.json").read_bytes());assert ix["schema"]=="half18.recorded-evidence.v1"
 files=ix["files"]
 needed={"actual18_report","previous17_report","observations18","observations17","differences18","reference_report","reference_observations","plan","population","strict_comparer","summary","float8_targets","observation_delta","authorities","cold_report","static_handoff","collector_authority","preserved_enospc_failure","native_cql_inverse","native_v1_v2_inverse"}
 assert needed<=set(files) and ix["logical_files"]==len(files)
 def read(name):
  row=files[name];parts=[]
  for p in row["parts"]:
   raw=(root/p["path"]).read_bytes();assert pin(raw)==ident(p);parts.append(raw)
  coded=b"".join(parts);data=base64.b64decode(coded,validate=True);assert pin(data)==row["compressed"]
  dec=lzma.LZMADecompressor();raw=dec.decompress(data);assert dec.eof and not dec.unused_data
  assert pin(raw)==ident(row["original"]),name
  return raw
 for name in files:read(name)
 assert ix["logical_bytes"]==sum(row["original"]["bytes"]for row in files.values())
 def exact(name,e):assert ident(files[name]["original"])==ident(e)
 R=json.loads(read("actual18_report"));old=json.loads(read("previous17_report"));S=json.loads(read("summary"))
 obs=json.loads(read("observations18"));prior=json.loads(read("observations17"));recorded=json.loads(read("differences18"))
 ref=json.loads(read("reference_report"));expected=json.loads(read("reference_observations"));plan=json.loads(read("plan"));scope=json.loads(read("population"))
 for n,e in(("observations18",R["observations"]),("observations17",old["observations"]),("differences18",R["differences"]),("reference_report",R["reference"]),("reference_observations",ref["observations"]),("plan",R["plan"]),("population",R["scope"]["selected_population"]),("strict_comparer",R["strict_comparer"])):exact(n,e)
 ids=scope["original_case_ids"];assert len(ids)==318 and [x["case_id"]for x in obs]==[x["case_id"]for x in prior]==ids
 text=read("strict_comparer").decode();nodes=[n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name=="diff"];assert len(nodes)==1
 n=nodes[0];body="".join(text.splitlines(keepends=True)[n.lineno-1:n.end_lineno]);assert pin(body.encode())==S["strict_comparer_body"]
 m=types.ModuleType("original_strict_diff");m.__dict__.update(math=math,struct=struct);exec(compile(body,"recorded-original-comparer","exec"),m.__dict__)
 targets=[i for i in ids if plan["cases"][i].get("target")in("float8_e4m3fn","float8_e4m3fnuz","float8_e5m2","float8_e5m2fnuz")]
 new_pass=[];old_pass=[];recomputed=[];changed=[];target_rows=[]
 for i,a,b in zip(ids,obs,prior):
  case=plan["cases"][i];want=expected[i];assert case["id"]==want["case_id"]==i
  diff=m.diff(want,a);old_diff=m.diff(want,b)
  if not diff:new_pass.append(i)
  if not old_diff:old_pass.append(i)
  if diff:recomputed.append(dict(case=case,fields=diff,expected=want,actual=a))
  if enc(a)!=enc(b):changed.append(dict(case_id=i,before=pin(enc(b)),after=pin(enc(a)),whole_before=b,whole_after=a))
  if i in targets:target_rows.append(dict(case=case,expected=want,before=b,after=a,before_fields=old_diff,after_fields=diff))
 assert recorded==recomputed and json.loads(read("observation_delta"))==changed and json.loads(read("float8_targets"))==target_rows
 counts=dict(cases=318,observed=318,matched=len(new_pass),mismatched=len(recomputed),fields=sum(len(x["fields"])for x in recomputed),values=sum(x["kind"]=="value"for x in obs),errors=sum(x["kind"]=="error"for x in obs))
 assert counts==R["counts"]==S["counts"] and len(old_pass)==94
 gained=sorted(set(new_pass)-set(old_pass));regressed=sorted(set(old_pass)-set(new_pass))
 assert gained==S["newly_matched_ids"]and regressed==S["regressed_ids"]
 tf=S["Float8_target_contract"];assert tf["case_ids"]==targets and tf["cases"]==len(targets)
 assert tf["matched"]==sum(not x["after_fields"]for x in target_rows)and tf["before_matched"]==sum(not x["before_fields"]for x in target_rows)
 assert tf["whole_changed_ids"]==[x["case_id"]for x in changed]
 unchanged_non_targets=all(enc(a)==enc(b)for i,a,b in zip(ids,obs,prior)if i not in targets)
 assert tf["all_non_target_observations_byte_equal"]==unchanged_non_targets and tf["only_Float8_target_observations_changed"]==all(x["case_id"]in targets for x in changed)
 assert tf["full_target_contract_pass"]==(tf["matched"]==len(targets)and unchanged_non_targets)
 A=json.loads(read("authorities"))
 def authority(a):
  whole=a["whole_six_utf8"];api=a["api_status"]
  for name,raw in whole.items():assert pin(raw.encode())==ident(a["six"][name])
  ex=json.loads(whole["exit.json"]);w=json.loads(whole["exit.witness.json"]);rq=json.loads(whole["request.json"])
  assert all(x["job_id"]==api["job_id"]and x["launch_nonce"]==api["launch_nonce"]for x in(ex,w,rq))
  assert ex["exit_code"]==api["exit_code"] and ex["output_complete"]and ex["output_durable"]and not ex["timed_out"]and not ex["cancelled"]
  assert w["exit_sha256"]==pin(whole["exit.json"].encode())["sha256"]and api["terminal_publication_confirmed"]and whole["stderr.log"]==""
  for stream in("stdout","stderr"):
   assert api["log_bytes"][stream]==dict(seen=len(whole[stream+".log"].encode()),stored=len(whole[stream+".log"].encode()))
  return ex,rq,whole
 for label,a in A.items():
  ex,rq,whole=authority(a);assert ex["exit_code"]==a["expected_exit"]
 ex,nrq,nwhole=authority(A["native18"])
 assert ex["exit_code"]==(1 if counts["mismatched"]else 0) and nrq["timeout_seconds"]==1200 and nrq["memory_max_bytes"]==4294967296 and nrq["cpu_quota_percent"]is None and nrq["nice"]==0
 assert A["cold18"]["expected_exit"]==A["static18"]["expected_exit"]==0
 nq=json.loads(nwhole["stdin.bin"]);assert nq["output"]==str(pathlib.Path(files["actual18_report"]["original"]["path"]).parent)
 C=json.loads(read("collector_authority"));ex,_,_=authority(C);assert ex["exit_code"]==0
 inv=json.loads(read("native_cql_inverse"));assert inv["controller"]["whole_after_utf8"]==read("native_controller").decode()
 text=inv["controller"]["whole_before_utf8"]
 for e in inv["controller"]["exact_edits"]:
  assert text.count(e["before"])==1;text=text.replace(e["before"],e["after"],1)
 assert text==inv["controller"]["whole_after_utf8"]
 for e in reversed(inv["controller"]["exact_edits"]):
  assert text.count(e["after"])==1;text=text.replace(e["after"],e["before"],1)
 assert text==inv["controller"]["whole_before_utf8"]
 for section in("request","launch"):
  row=inv[section];b=json.loads(row["whole_before_utf8"]);a=json.loads(row["whole_after_utf8"]);x=dict(b)
  for e in row["changes"]:
   assert(e["key"]in x)==e["before_present"]and x.get(e["key"])==e["before"]
   if e["after_present"]:x[e["key"]]=e["after"]
   else:x.pop(e["key"])
  assert x==a
  for e in reversed(row["changes"]):
   assert(e["key"]in x)==e["after_present"]and x.get(e["key"])==e["after"]
   if e["before_present"]:x[e["key"]]=e["before"]
   else:x.pop(e["key"])
  assert x==b
 assert inv["request"]["whole_after_utf8"]==nwhole["stdin.bin"]
 cold=json.loads(read("cold_report"));assert cold["native"]==R["native"]==S["native"]
 assert cold["status"]==ix["cold_status"]=="PASS_LOW_RANK_HALF_FLOAT8_CAST_ORIGINAL64_COLD_BUILD_ONLY"and cold["native"]["sha256"]=="c377ba348a864dc0e0f5a72d551eaa4b3e62b601f66b8ba2f830e2843663a3d1"
 exact("original65",cold["original65"]);build=json.loads(read("original65"));E=json.loads((root/"EXPECTED_SOURCE_INDEX.json").read_bytes())
 assert build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["units_planned"]==len(build["units"])==64 and len(build["processes"])==len(cold["children"])==65
 assert build["limits"]==cold["all14limits"]==E["limits"]and len(build["limits"])==14 and build["objects_reused"]is False and build["all_inputs_unchanged"]is True
 assert build["compiler_sha256"]=="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"and build["linker_sha256"]=="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
 assert build["native_bytes"]==R["native"]["bytes"]<=build["limits"]["image_bytes"]and build["native_sha256"]==R["native"]["sha256"]and build["link_exit"]==0
 assert build["source_sha256"]==E["source82"]["tools/current_runtime/source/runtime.hepta"]["sha256"]
 assert build["stack"]["maximum_path_bytes"]<=build["limits"]["stack_path_bytes"]and build["stack"]["required_stack_bytes"]<=build["limits"]["stack_bytes"]and build["stack"]["reserved_helper_and_startup_bytes"]==build["limits"]["stack_reserve_bytes"]
 assert len({x["name"]for x in build["units"]})==64
 for unit,proc in zip(build["units"],build["processes"][:-1]):
  assert unit["name"]==proc["name"]and unit["compiler_exit"]==0 and unit["compiler_stderr_bytes"]==0
  assert unit["object_bytes"]==proc["stdout_bytes"]<=build["limits"]["object_bytes"]and unit["object_sha256"]==proc["stdout_sha256"]
  assert unit["source_sha256"]==proc["input_sha256"]and proc["input_bytes"]<=build["limits"]["source_bytes"]
  assert unit["functions"]<=build["limits"]["functions"]and unit["blocks"]<=build["limits"]["blocks"]and unit["instructions"]<=build["limits"]["instructions"]
 for proc in build["processes"]:
  assert proc["started"]and proc["exit_code"]==0 and proc["stderr_EOF"]and proc["stdout_EOF"]and proc["stderr_bytes"]==0
 link=build["processes"][-1];assert link["name"]=="link"and link["input_bytes"]<=build["limits"]["link_bytes"]and link["stdout_bytes"]==R["native"]["bytes"]and link["stdout_sha256"]==R["native"]["sha256"]
 frames=owners=0
 for batch in R["batches"]:
  assert batch["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"and batch["replay"]["all_wire_bytes_equal"]and batch["replay"]["owner"]["status"]=="PASS"
  for t in(batch["native_terminal"],batch["replay"]["terminal"]):
   assert t["exit_code"]==0 and t["clean_eof"]and t["process_stopped"]and t["error"]is None and t["cleanup_errors"]==[]
   assert t["stderr"]["bytes"]==t["stdout_after_responses"]["bytes"]==0
  frames+=batch["replay"]["frames"];owners+=batch["replay"]["owner_reads"]
 assert frames==S["frames"]and owners==S["Owner_reads"]and len(R["batches"])==3 and len(R["actual_children"])==6
 assert len(R["artifacts"])==S["all_artifacts"]["files"]
 assert ix["large_native_artifacts"]["uploaded"]is False and ix["large_native_artifacts"]["files"]==len(R["artifacts"])and ix["large_native_artifacts"]["bytes"]==sum(e["bytes"]for e in R["artifacts"].values())
 failure=json.loads(read("preserved_enospc_failure"));fa=failure["api_status"];fw=failure["whole_six_utf8"];fs=failure["six"]
 assert fa["job_id"]=="1a2b779e84e-d253-3d971"and fa["exit_code"]==1 and not fa["timed_out"]and fa["output_complete"]is False and fa["output_durable"]is False
 for name,body in fw.items():assert pin(body.encode())==ident(fs[name])
 fe=json.loads(fw["exit.json"]);fr=json.loads(fw["request.json"]);fwi=json.loads(fw["exit.witness.json"])
 assert all(x["job_id"]==fa["job_id"]and x["launch_nonce"]==fa["launch_nonce"]for x in(fe,fr,fwi))
 assert fwi["exit_sha256"]==fs["exit.json"]["sha256"]and fe["output_complete"]is False and fe["output_durable"]is False
 assert fe["log_bytes"]["stderr"]==fa["log_bytes"]["stderr"]==dict(seen=897,stored=0)and fw["stderr.log"]==""
 assert fe["log_errors"]["stderr"]=="write: [Errno 28] No space left on device"
 assert failure["original_stderr_seen_but_unavailable_bytes"]==897 and failure["complete_native_report"]is None and failure["native318_qualification"]is None
 assert failure["artifact_files"]==len(failure["artifact_snapshot"])==1499 and failure["artifact_bytes"]==sum(x["bytes"]for x in failure["artifact_snapshot"])==79346831
 assert ident(files["preserved_enospc_failure"]["original"])==ident(nq["preserved_enospc_failure"])
 revision=json.loads(read("native_v1_v2_inverse"));assert revision["native_controller_bytes_unchanged"]and revision["all_original_resources_unchanged"]and revision["all_original_population_and_comparer_unchanged"]
 assert ident(revision["preserved_failure"])==ident(files["preserved_enospc_failure"]["original"])
 for label,row in revision["records"].items():
  assert pin(row["whole_before_utf8"].encode())==row["before"]and pin(row["whole_after_utf8"].encode())==row["after"]
  if label=="controller":assert row["whole_before_utf8"]==row["whole_after_utf8"]==read("native_controller").decode()and row["changes"]==[];continue
  b=json.loads(row["whole_before_utf8"]);a=json.loads(row["whole_after_utf8"]);x=dict(b)
  for e in row["changes"]:
   assert(e["key"]in x)==e["before_present"]and x.get(e["key"])==e["before"]
   if e["after_present"]:x[e["key"]]=e["after"]
   else:x.pop(e["key"])
  assert x==a
  for e in reversed(row["changes"]):
   assert(e["key"]in x)==e["after_present"]and x.get(e["key"])==e["after"]
   if e["before_present"]:x[e["key"]]=e["before"]
   else:x.pop(e["key"])
  assert x==b
 assert revision["records"]["request"]["whole_before_utf8"]==fw["stdin.bin"]and revision["records"]["request"]["whole_after_utf8"]==nwhole["stdin.bin"]
 bl=json.loads(revision["records"]["launch"]["whole_before_utf8"]);al=json.loads(revision["records"]["launch"]["whole_after_utf8"])
 assert {k:v for k,v in bl.items()if k not in("args","stdin","idempotency_key")}=={k:v for k,v in al.items()if k not in("args","stdin","idempotency_key")}
 assert bl["idempotency_key"]!=al["idempotency_key"]and bl["stdin"]==fw["stdin.bin"]and al["stdin"]==nwhole["stdin.bin"]
 return dict(status="PASS_RECORDED_HALF18_AND_ORIGINAL318_DIFF_RECOMPUTATION",counts=counts,old_matched=94,newly_matched_ids=gained,regressions=regressed,Float8_target_cases=len(targets),Float8_target_matched=tf["matched"],all_non_target_observations_unchanged=unchanged_non_targets,Owner_reads=owners,frames=frames,prior_incomplete_log_failure_preserved=True,raw_host_artifacts_uploaded=False,raw_host_artifacts_complete_index_in_actual_report=True,native_executed=False,compiler_executed=False,full_SOURCE_admission=None)
