#!/usr/bin/env python3
"""Verify complete published execution records only; never execute native, compiler, linker or Torch."""
import argparse,ast,base64,hashlib,json,lzma,pathlib,re as field_regex,struct,sys,types,zlib
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def no_execution(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("record verifier forbids process/network execution")
def main(argv=None):
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--verify-host-artifacts",action="store_true");args=ap.parse_args(argv)
 sys.addaudithook(no_execution)
 root=pathlib.Path(__file__).resolve().parent
 lock=json.loads((root/"LOCK.json").read_bytes());mraw=(root/"MANIFEST.json").read_bytes();assert pin(mraw)==lock["manifest"];M=json.loads(mraw)
 actual={str(p.relative_to(root))for p in root.rglob("*")if p.is_file()}
 assert actual==set(M["files"])|{"MANIFEST.json","LOCK.json"}
 for rel,e in M["files"].items():
  p=pathlib.PurePosixPath(rel);assert not p.is_absolute()and ".."not in p.parts
  assert not(root/rel).is_symlink()and pin((root/rel).read_bytes())==e,rel
 idx=json.loads((root/"RECORDS_INDEX.json").read_bytes());parts=[]
 for row in idx["chunks"]:
  raw=(root/row["file"]).read_bytes();assert pin(raw)==row["file_pin"]and raw.endswith(b"\n")
  b=base64.b64decode(raw[:-1],validate=True);assert base64.b64encode(b)==raw[:-1]and pin(b)==row["decoded_pin"];parts.append(b)
 compressed=b"".join(parts);assert pin(compressed)==idx["compressed"]
 dec=zlib.decompressobj();decoded=dec.decompress(compressed,idx["decoded"]["bytes"]+1)
 assert dec.eof and not dec.unused_data and not dec.unconsumed_tail and pin(decoded)==idx["decoded"]
 del compressed,parts
 assert decoded[:8]==b"HTREC001"
 n=struct.unpack_from("<Q",decoded,8)[0];at=16+n
 H=json.loads(decoded[16:at]);assert H["schema"]=="r47.two16-full3043.raw-pooled-records.v1"
 assert H["files"]==idx["original_files"]and H["payloads"]==idx["payloads"]
 expected_payloads={e["sha256"]:e["bytes"]for e in H["files"].values()}
 assert expected_payloads=={e["sha256"]:e["bytes"]for e in H["payloads"]}
 payloads={}
 for e in H["payloads"]:
  size=struct.unpack_from("<Q",decoded,at)[0];sha=decoded[at+8:at+40].hex();at+=40
  assert(size,sha)==(e["bytes"],e["sha256"])and sha not in payloads
  b=decoded[at:at+size];at+=size;assert pin(b)==e;payloads[sha]=b
 assert at==len(decoded)and len(H["files"])==idx["original_files_count"]
 files={p:payloads[e["sha256"]]for p,e in H["files"].items()}
 del decoded,payloads,H
 def read(e):
  b=files[e["path"]];assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
 def load(e):return json.loads(read(e))
 def get(name):return json.loads(files[M["semantic_files"][name]])
 def efile(name):
  p=M["semantic_files"][name];return{"path":p,**pin(files[p])}
 def fnbody(text,name):
  ns=[n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name==name];assert len(ns)==1
  n=ns[0];return"".join(text.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
 CONFIG=get("collector_input");rd=get("complete_readback_report")
 assert rd["status"]=="PASS_COMPLETE_ORIGINAL_RECORDS_VERIFIED"and not rd["native_executed"]and not rd["Torch_executed"]
 act=get("complete_readback_actual");assert act["exit_code"]==0 and act["output_complete"]and not act["timed_out"]and not act["native_execution"]
 failure=get("preserved_v1_failure");assert failure["schema"]==M["preserved_v1_schema"]
 oldact=get("v1_actual");oldreport=get("v1_report")
 assert oldact["exit_code"]==1 and not oldact["timed_out"]and oldreport["status"]=="FAIL_COMPLETE_ORIGINAL_RECORDS_VERIFICATION"
 assert oldreport["error"]=={"type":"AttributeError","text":"'dict' object has no attribute 'sub'"}
 v_inv=get("public_verifier_inverse");assert pin(v_inv["whole_after_utf8"].encode())==M["files"]["VERIFY.py"]
 assert v_inv["whole_after_utf8"].encode()==(root/"VERIFY.py").read_bytes()
 assert pin(v_inv["whole_before_utf8"].encode())==v_inv["before"]
 assert v_inv["exact_edits"]==[{"before":v_inv["whole_before_utf8"],"after":v_inv["whole_after_utf8"]}]
 body=get("original_function_custody")["whole_original_diff"]
 nodes=ast.parse(body).body;assert len(nodes)==1 and isinstance(nodes[0],ast.FunctionDef)and nodes[0].name=="diff"
 scope={};exec(compile(body,"original_strict_diff","exec"),scope);diff=scope["diff"]
 reports={j["kind"]+"-"+j["client_kind"]:load(j["actual"]["report"])for j in CONFIG["jobs"]}
 cold=get("cold_report");build=get("cold_build");products=get("cold_products")
 assert cold["status"]=="PASS_CUMULATIVE_SOURCE_ORIGINAL64_COLD_BUILD_ONLY"and build["status"]=="PASS_NATIVE_BUILD_ONLY"
 assert len(build["processes"])==len(build["units"])+1==len(cold["children"])==65
 assert build["processes"]==products["all65_original_records"]and cold["children"]==products["children"]
 assert cold["native"]==M["native"]and cold["source_index"]==M["source_index"]
 for p in build["processes"]:assert p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 and not p.get("timed_out",False)
 Q=load(CONFIG["jobs"][0]["request"]);ref=load(Q["reference"]);plan=load(Q["plan"]);expected=load(ref["observations"])
 assert ref["status"]=="PASS_FIXED_TORCH_CAST_AUTOGRAD_OBSERVATIONS_ONLY"and len(ref["eleven_checks"])==11 and all(ref["eleven_checks"].values())
 assert len(plan["cases"])==len(expected)==3043 and [c["id"]for c in plan["cases"]]==[x["case_id"]for x in expected]==list(range(3043))
 assert{ k:ref["observations"][k]for k in("bytes","sha256")}==CONFIG["original_reference_observations"]
 for e in Q["reference_authority"]["six"].values():read(e)
 for name,raw in Q["reference_authority"]["whole_six_utf8"].items():assert raw.encode()==read(Q["reference_authority"]["six"][name])
 OR=types.ModuleType("published_genuine_operator_records");OR.__file__=CONFIG["operator_verifier"]["path"]
 exec(compile(read(CONFIG["operator_verifier"]),OR.__file__,"exec"),OR.__dict__)
 operators={};OBS_BY_JOB={};DIFF_BY_JOB={}
 for job in CONFIG["jobs"]:
  role=job["kind"]+"-"+job["client_kind"];r=reports[role];Q=load(job["request"])
  ids=CONFIG["original_sixteen_ids"]if job["kind"]=="focused16"else list(range(3043))
  if job["kind"]=="focused16":assert Q["case_ids"]==ids
  assert r["status"]==M["behavioral_status"][role]==job["actual"]["status"]and r.get("failure")is None
  assert r["source_index"]==M["source_index"]and r["native"]==M["native"]
  assert r["cold_report"]==efile("cold_report")
  custody=load(r["artifacts"]["ORIGINAL_FUNCTION_CUSTODY.json"])
  assert custody["numeric_fallback"]is False and custody["numeric_or_diagnostic_normalization"]is False
  assert read(Q["common"]).decode()==custody["whole_common"]
  reference_code=read(custody["fixed_reference_controller"]).decode()
  for name,b in custody["functions"].items():assert fnbody(reference_code,name)==b
  oldworker=read(custody["original_native_worker"]).decode();worker=read(job["controller"]).decode()
  for name,b in custody["unchanged_owner_functions"].items():assert fnbody(oldworker,name)==fnbody(worker,name)==b
  assert fnbody(read(Q["strict_comparer"]).decode(),"diff")==custody["whole_original_diff"]==body
  obs=load(r["observations"]);assert[x["case_id"]for x in obs]==ids
  ds=[{"case":plan["cases"][i],"fields":f,"expected":expected[i],"actual":got}for i,got in zip(ids,obs)if(f:=diff(expected[i],got))]
  assert enc(ds)==read(r["differences"])
  counts={"cases":len(ids),"observed":len(ids),"matched":len(ids)-len(ds),"mismatched":len(ds),"fields":sum(len(x["fields"])for x in ds),"values":sum(x["kind"]=="value"for x in obs),"errors":sum(x["kind"]=="error"for x in obs)}
  assert counts==r["counts"]==M["counts"][role]==job["actual"]["counts"]
  sessions=(len(ids)+127)//128
  assert r["batch_size"]==128 and r["expected_native_sessions"]==len(r["batches"])==sessions and len(r["actual_children"])==2*sessions
  for child in r["actual_children"]:assert child=={"executable":M["native"]["path"],"argv":[M["native"]["path"]],"cwd":None,"env":{"PATH":""}}
  for batch in r["batches"]:
   assert batch["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"and batch["audit_after_release"]is True
   assert batch["replay"]["all_wire_bytes_equal"]is True and batch["replay"]["owner"]["status"]=="PASS"
   for t in(batch["native_terminal"],batch["replay"]["terminal"]):
    assert t["exit_code"]==0 and t["error"]is None and t["clean_eof"]and t["process_stopped"]and t["cleanup_errors"]==[]
    assert t["stderr"]["bytes"]==t["stdout_after_responses"]["bytes"]==0 and t["attempted_frames"]==t["completed_frames"]
    assert t["binary_before"]==t["binary_after"]=={k:M["native"][k]for k in("bytes","sha256")}
  re=job["receipt"];rc=load(re);rq=load(rc["request"])
  for e in load(job["operator_index"])["files"].values():read(e)
  ex={k:rq[k]for k in("command","cwd","timeout_seconds","memory_max_bytes","env","unit","controller","execution_mode","interpreter","original_launch")}
  ex.update(task_kind=job["operator_task_kind"],stdin=rc["stdin"],exit_code=M["native_exit_codes"][role])
  assert rq["original_launch"]=={k:job["launch"][k]for k in("path","bytes","sha256")}and rq["controller"]==job["controller"]
  assert read(rc["stdin"])==read(job["request"])
  operators[role]=OR.verify(read,{"receipt":re,"observer":CONFIG["native_observer"]},ex)
  assert operators[role]==rd["actual_operator_checks"][role]
  OBS_BY_JOB[role]=obs;DIFF_BY_JOB[role]=ds
 assert enc(OBS_BY_JOB["focused16-canonical"])==enc(OBS_BY_JOB["focused16-matching"])
 assert DIFF_BY_JOB["focused16-canonical"]==DIFF_BY_JOB["focused16-matching"]==[]
 rc=get("cold_receipt");rq=load(rc["request"])
 ex={k:rq[k]for k in("command","cwd","timeout_seconds","memory_max_bytes","env","unit","controller","execution_mode","interpreter","original_launch")}
 ex.update(task_kind="cold",stdin=rc["stdin"],exit_code=0)
 assert OR.verify(read,{"receipt":efile("cold_receipt"),"observer":CONFIG["cold_observer"]},ex)==rd["actual_operator_checks"]["cold"]
 collector=files[M["semantic_files"]["collector_code"]].decode()
 a=collector.index(' oldobs=load(restored["MATCHING_OBSERVATIONS.json"])');z=collector.index("\n for path,e in list(INDEX.items()):",a)
 block="\n".join(x[1:]if x.startswith(" ")else x for x in collector[a:z].split("\n"))+"\n"
 assert pin(block.encode())==M["census_block"]
 restored={"MATCHING_OBSERVATIONS.json":efile("old179_observations"),"MATCHING_READBACK.json":efile("old179_readback")}
 baseline_index=load(CONFIG["baseline_index"])
 assert baseline_index["schema"]=="heptatorch.unified-original3043.complete-xz-records.r47.v1"
 assert baseline_index["members"]["REFERENCE_OBSERVATIONS.json"]["original"]==CONFIG["original_reference_observations"]
 assert baseline_index["members"]["STRICT_COMPARER.py"]["original"]=={k:Q["strict_comparer"][k]for k in("bytes","sha256")}
 for name,e in CONFIG["baseline_xz"].items():
  member=baseline_index["members"][name];packed=read(e);assert pin(packed)==member["xz"]
  xz=lzma.LZMADecompressor();b=xz.decompress(packed)
  assert xz.eof and not xz.unused_data and pin(b)==member["original"]and b==read(restored[name])
 destinations={"COMPLETE2499_DIFFERENCE_CENSUS.json":efile("complete_census"),"COMPLETE_OLD179_TO_CURRENT544_DELTA.json":efile("complete_delta")}
 def put(name,value):
  e=destinations[name];assert enc(value)==read(e);return e
 recalc={"CONFIG":CONFIG,"load":load,"read":read,"restored":restored,"OBS_BY_JOB":OBS_BY_JOB,"DIFF_BY_JOB":DIFF_BY_JOB,"field_regex":field_regex,"pin":pin,"enc":enc,"diff":diff,"expected":expected,"plan":plan,"ref":ref,"Q":Q,"reports":reports,"put":put,"REPORT":{}}
 exec(compile(block,"original_collector_census_delta_block","exec"),recalc)
 for key,value in recalc["REPORT"].items():assert value==rd[key],key
 assert rd["old179_delta_counts"]=={"retained_match":179,"new_match":365,"regression":0,"still_mismatched_unchanged":2302,"still_mismatched_changed":197}
 assert rd["focused16_full3043_overlap_difference_ids"]==[]
 census=get("complete_census");delta=get("complete_delta");summary=get("census_summary")
 for key in("source_dtype","target_dtype","source_rank","view_operation","top_level_stage","error_type","native_status_message","error_message","field_reason"):assert summary[key]==census["groups"][key]
 assert summary["all_field_patterns"]=={k:{"cases":v["cases"],"occurrences":v["occurrences"]}for k,v in census["groups"]["field_pattern"].items()}
 assert summary["delta_categories"]==delta["categories"]and summary["delta_counts"]==rd["old179_delta_counts"]
 assert summary["case_count"]==census["case_count"]==2499 and summary["field_count"]==census["field_count"]==4543
 work=get("next_work");seen=[]
 for cluster in work["disjoint_failure_clusters"]:
  seen+=cluster["case_ids"];assert cluster["count"]==len(cluster["case_ids"])
 assert sorted(seen)==sorted(x["case_id"]for x in census["cases"])and len(set(seen))==2499
 host_count=0
 if args.verify_host_artifacts:
  for path,e in get("complete_physical_read_index")["files"].items():
   p=pathlib.Path(path);assert p.is_file()and not p.is_symlink();h=hashlib.sha256();n=0
   with p.open("rb")as f:
    for b in iter(lambda:f.read(1048576),b""):h.update(b);n+=len(b)
   assert{"bytes":n,"sha256":h.hexdigest()}=={k:e[k]for k in("bytes","sha256")};host_count+=1
 result={"schema":"r47.two16-full3043.published-record-check.v1","status":"PASS_RECORD_VERIFICATION_ONLY","original_behavioral_status":M["behavioral_status"],"counts":M["counts"],"old179_delta":rd["old179_delta_counts"],"complete_census_cases":2499,"complete_census_fields":4543,"original_metadata_files":len(files),"unique_payloads":len(idx["payloads"]),"host_artifacts_checked":host_count,"raw_owner_wire_in_package":False,"all_original_owner_wire_preserved":True,"native_executed":False,"compiler_executed":False,"Torch_executed":False,"new_qualification":False}
 print(json.dumps(result,sort_keys=True));return 0
if __name__=="__main__":raise SystemExit(main())
