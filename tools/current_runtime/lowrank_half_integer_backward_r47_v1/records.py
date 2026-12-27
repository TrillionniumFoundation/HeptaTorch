"""Verify immutable recorded evidence; never execute native code or Torch."""
import ast,base64,hashlib,json,lzma,math,struct,types
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def verify(root):
 ix=json.loads((root/"RECORDS_INDEX.json").read_bytes());assert ix["schema"]=="half17.recorded-evidence.v1"
 files=ix["files"]
 needed={"actual17_report","previous16_report","original15_report","observations17","observations16","observations15","reference_report","reference_observations","plan","population","strict_comparer","summary","target12","observation_delta","authorities","cold_report","static_handoff","collector_authority"}
 assert needed<=set(files)
 def read(name):
  row=files[name];parts=[]
  for p in row["parts"]:
   raw=(root/p["path"]).read_bytes();assert pin(raw)==ident(p);parts.append(raw)
  coded=b"".join(parts);data=base64.b64decode(coded,validate=True);assert pin(data)==row["compressed"]
  dec=lzma.LZMADecompressor();raw=dec.decompress(data);assert dec.eof and not dec.unused_data
  assert pin(raw)==ident(row["original"]),name
  return raw
 for name in files:read(name)
 R=json.loads(read("actual17_report"));old=json.loads(read("previous16_report"));fifteen=json.loads(read("original15_report"));S=json.loads(read("summary"))
 obs=json.loads(read("observations17"));prior=json.loads(read("observations16"));prior15=json.loads(read("observations15"))
 ref=json.loads(read("reference_report"));expected=json.loads(read("reference_observations"));plan=json.loads(read("plan"));scope=json.loads(read("population"))
 def exact(name,e):assert ident(files[name]["original"])==ident(e)
 for n,e in (("observations17",R["observations"]),("observations16",old["observations"]),("observations15",fifteen["observations"]),("reference_report",R["reference"]),("reference_observations",ref["observations"]),("plan",R["plan"]),("population",R["scope"]["selected_population"]),("strict_comparer",R["strict_comparer"])):exact(n,e)
 ids=scope["original_case_ids"];assert len(ids)==318 and [x["case_id"]for x in obs]==[x["case_id"]for x in prior]==[x["case_id"]for x in prior15]==ids
 text=read("strict_comparer").decode();nodes=[n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name=="diff"];assert len(nodes)==1
 n=nodes[0];body="".join(text.splitlines(keepends=True)[n.lineno-1:n.end_lineno]);assert pin(body.encode())==S["strict_comparer_body"]
 m=types.ModuleType("original_strict_diff");m.__dict__.update(math=math,struct=struct);exec(compile(body,"recorded-original-comparer","exec"),m.__dict__)
 new_pass=[];old_pass=[];old15_pass=[];fields=0
 targets=[2412,2415,2418,2421,2424,2427,2430,2433,2436,2439,2442,2445]
 changes=[]
 for i,a,b,c in zip(ids,obs,prior,prior15):
  assert plan["cases"][i]["id"]==expected[i]["case_id"]==i
  diff=m.diff(expected[i],a);fields+=len(diff)
  if not diff:new_pass.append(i)
  if not m.diff(expected[i],b):old_pass.append(i)
  if not m.diff(expected[i],c):old15_pass.append(i)
  if a!=b:changes.append(i)
  if i not in targets:assert a==b
  else:assert not diff
 assert new_pass==sorted(new_pass)and len(new_pass)==94 and len(old_pass)==len(old15_pass)==82 and fields==255
 assert sorted(set(new_pass)-set(old_pass))==targets and not set(old_pass)-set(new_pass)and changes==targets
 assert R["counts"]==S["counts"]==dict(cases=318,observed=318,matched=94,mismatched=224,fields=255,values=99,errors=219)
 rows=json.loads(read("target12"));assert [r["case"]["id"]for r in rows]==targets
 for row in rows:
  i=row["case"]["id"];at=ids.index(i);assert row["case"]==plan["cases"][i]and row["expected"]==expected[i]and row["after"]==obs[at]and row["before"]==prior[at]
  assert row["after_fields"]==m.diff(expected[i],obs[at])==[] and row["before_fields"]==m.diff(expected[i],prior[at])
 assert S["integer12_missing_gradient_contract"]["full_target_contract_pass"]and S["integer12_missing_gradient_contract"]["all306_non_target_observations_byte_equal"]
 for row in json.loads(read("observation_delta")):
  at=ids.index(row["case_id"]);assert row["whole_before"]==prior[at]and row["whole_after"]==obs[at]
 A=json.loads(read("authorities"))
 for label,a in A.items():
  whole=a["whole_six_utf8"];api=a["api_status"]
  for name,raw in whole.items():assert pin(raw.encode())==ident(a["six"][name])
  ex=json.loads(whole["exit.json"]);w=json.loads(whole["exit.witness.json"]);rq=json.loads(whole["request.json"])
  assert all(x["job_id"]==a["job_id"]and x["launch_nonce"]==api["launch_nonce"]for x in(ex,w,rq))
  assert ex["exit_code"]==api["exit_code"]==a["expected_exit"] and ex["output_complete"]and ex["output_durable"]and not ex["timed_out"]and not ex["cancelled"]
  assert w["exit_sha256"]==pin(whole["exit.json"].encode())["sha256"] and api["terminal_publication_confirmed"]and whole["stderr.log"]==""
  assert len(whole["stdout.log"].encode())==api["log_bytes"]["stdout"]["stored"]
 assert A["native17"]["expected_exit"]==1 and A["cold17"]["expected_exit"]==0 and A["static17"]["expected_exit"]==0
 cq=json.loads(A["native17"]["whole_six_utf8"]["stdin.bin"]);assert cq["output"]==str(__import__("pathlib").Path(files["actual17_report"]["original"]["path"]).parent)
 C=json.loads(read("collector_authority"));assert C["api_status"]["exit_code"]==0
 for name,raw in C["whole_six_utf8"].items():assert pin(raw.encode())==ident(C["six"][name])
 ce=json.loads(C["whole_six_utf8"]["exit.json"]);cw=json.loads(C["whole_six_utf8"]["exit.witness.json"])
 assert ce["job_id"]==C["api_status"]["job_id"]and ce["launch_nonce"]==C["api_status"]["launch_nonce"]and ce["exit_code"]==0 and ce["output_complete"]and ce["output_durable"]and not ce["timed_out"]
 assert cw["exit_sha256"]==pin(C["whole_six_utf8"]["exit.json"].encode())["sha256"]and not C["whole_six_utf8"]["stderr.log"]
 cold=json.loads(read("cold_report"));assert cold["native"]==R["native"]==S["native"]and cold["status"]=="PASS_LOW_RANK_HALF_REAL_CAST_ORIGINAL64_COLD_BUILD_ONLY"
 frames=owners=0
 for batch in R["batches"]:
  assert batch["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"and batch["replay"]["all_wire_bytes_equal"]and batch["replay"]["owner"]["status"]=="PASS"
  for terminal in(batch["native_terminal"],batch["replay"]["terminal"]):assert terminal["exit_code"]==0 and terminal["clean_eof"]and terminal["process_stopped"]and terminal["error"]is None and terminal["cleanup_errors"]==[]
  frames+=batch["replay"]["frames"];owners+=batch["replay"]["owner_reads"]
 assert frames==S["frames"]and owners==S["Owner_reads"]and len(R["batches"])==3
 assert len(R["artifacts"])==S["all_artifacts"]["files"]
 assert ix["large_native_artifacts"]["uploaded"]is False and ix["large_native_artifacts"]["files"]==len(R["artifacts"])
 return dict(status="PASS_RECORDED_INTEGER12_AND318_DIFF_RECOMPUTATION",integer12_pass=True,matched=94,mismatched=224,fields=255,old_matched=82,regressions=0,all306_non_target_observations_unchanged=True,Owner_reads=owners,frames=frames,raw_host_artifacts_uploaded=False,raw_host_artifacts_complete_index_in_actual_report=True,native_executed=False,compiler_executed=False,full_SOURCE_admission=None)
