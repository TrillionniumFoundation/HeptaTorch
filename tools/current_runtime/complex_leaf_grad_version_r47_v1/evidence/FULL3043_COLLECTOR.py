"""Read-only original3043 collection for the complex direct-leaf version increment."""
import ast,hashlib,json,lzma,os,stat,struct,sys,types,zlib
from pathlib import Path
raw=sys.stdin.buffer.read();q=json.loads(raw);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
watched={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with p.open("rb")as f:
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode)and s.st_nlink==1,str(p)
  a=(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns);b=f.read();t=os.fstat(f.fileno())
  assert a==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns)
 assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 watched[str(p)]=dict(e);return b
def put(n,x):
 b=x if isinstance(x,bytes)else enc(x);p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def mod(e,n):
 m=types.ModuleType(n);m.__file__=e["path"];sys.modules[n]=m;exec(compile(read(e),e["path"],"exec"),m.__dict__);return m
def whole(text,name):
 ns=[x for x in ast.parse(text).body if isinstance(x,(ast.FunctionDef,ast.ClassDef))and x.name==name];assert len(ns)==1,name
 n=ns[0];return "".join(text.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
def actual(a):
 six={n:read(e)for n,e in a["six"].items()};assert set(six)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"}
 assert all(six[n]==a["whole_six_utf8"][n].encode()for n in six)
 r=json.loads(six["request.json"]);e=json.loads(six["exit.json"]);w=json.loads(six["exit.witness.json"])
 assert all(x["job_id"]==a["job_id"]and x["launch_nonce"]==a["nonce"]for x in(r,e,w,a["api_status"]))
 assert e["exit_code"]==a["api_status"]["exit_code"]==1 and w["exit_sha256"]==pin(six["exit.json"])["sha256"]
 for x in(e,a["api_status"]):
  assert x["output_complete"]and x["output_durable"]and not x["cancelled"]and not x["timed_out"]
  assert all(x["log_synced"].values())and not any(x["log_truncated"].values())and not any(x["log_errors"].values())
 assert r["executable"]==q["python"]["path"]and r["args"]==["-I","-S","-B",a["controller"]["path"]]
 assert r["timeout_seconds"]==1200 and r["memory_max_bytes"]==4294967296 and r["cwd"]=="/home/qq/HeptaTorch-work"and r["env"]=={"PYTHONHASHSEED":"0"}and r["nice"]==0 and r["cpu_quota_percent"]is None
 assert not six["stderr.log"]
 for n,k in(("stdout.log","stdout"),("stderr.log","stderr")):
  v=a["api_complete_streams"][k];b=six[n]
  assert v["offset"]==0 and v["eof"]and v["size"]==v["next_offset"]==len(b)and v["text"].encode()==b and bytes.fromhex(v["bytes_hex"])==b
  assert e["log_bytes"][k]["seen"]==e["log_bytes"][k]["stored"]==len(b)
 assert json.loads(six["stdout.log"].splitlines()[-1])==a["terminal"]
 return json.loads(six["stdin.bin"])
def framing(wire):
 at=count=0
 while at<len(wire):
  magic,n=struct.unpack_from("<8sQ",wire,at);assert magic==b"HTOWNR01"and at+16+n<=len(wire);at+=16+n;count+=1
 assert at==len(wire);return count
put("REQUEST.raw.json",raw);put("CONTROLLER.py",q["collector_code"].encode())
put("DECLARED_LAUNCH.json",dict(q["launch_fields"],args=["-I","-S","-B","-c",q["collector_code"]],stdin=raw.decode()))
forbid=[]
def audit(event,args):
 if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("read-only collector forbids new execution")
 if event=="import"and(str(args[0])in("torch","numpy")or str(args[0]).startswith(("torch.","numpy."))):raise RuntimeError("no numerical fallback")
sys.addaudithook(audit)
old_collector=q["previous_collector"];projected=old_collector
for ed in q["collector_edits"]:
 assert projected.count(ed["before"])==ed["count"];projected=projected.replace(ed["before"],ed["after"],ed["count"])
assert projected==q["collector_base_without_added_custody"]
for ed in reversed(q["collector_edits"]):
 assert projected.count(ed["after"])==ed["count"];projected=projected.replace(ed["after"],ed["before"],ed["count"])
assert projected==old_collector
names=[x.name for x in ast.parse(old_collector).body if isinstance(x,(ast.FunctionDef,ast.ClassDef))]
for name in names:assert whole(old_collector,name)==whole(q["collector_code"],name),name
cip=put("COMPLETE_COLLECTOR_FORWARD_INVERSE.json",dict(whole_before_utf8=old_collector,whole_after_utf8=q["collector_code"],whole_middle_utf8=q["collector_base_without_added_custody"],edits=q["collector_edits"],all_original_functions_byte_equal=names,request_after=raw.decode(),only_explicit_endpoint_expected_delta_and_custody_changes=True))
B=mod(q["binding"],"complex_version_full3043_exact_candidate_binding");BQ=json.loads(read(q["binding_request"]));M,I,fact=B.verify(read,BQ)
assert len(I["source82"])==82 and len(I["canonical_client14"])==len(I["client14"])==14 and len(I["limits"])==14
assert (I["functions"],I["blocks"],I["instructions"],I["external_calls"],I["unit_count"])==(4443,45429,214836,24994,64)
plan=json.loads(read(q["plan"]));ref=json.loads(read(q["reference"]));assert len(ref["eleven_checks"])==11 and all(ref["eleven_checks"].values())
expected=json.loads(read(ref["observations"]));assert [c["id"]for c in plan["cases"]]==[e["case_id"]for e in expected]==list(range(3043))
diff_source=whole(read(q["comparer"]).decode(),"diff");ns={};exec(compile(diff_source,q["comparer"]["path"],"exec"),ns);diff=ns["diff"]
requests={s:actual(a)for s,a in q["authorities"].items()};assert set(requests)=={"parent","candidate"}
assert read(q["authorities"]["parent"]["controller"])==read(q["authorities"]["candidate"]["controller"])
nq=requests["candidate"];pq=requests["parent"]
assert nq["worker"]==q["authorities"]["candidate"]["controller"]and nq["binding"]==q["binding"]and nq["binding_request"]==q["binding_request"]
inv=json.loads(read(nq["cast_controller_request_inverse"]))
assert inv["controller"]["whole_before_utf8"].encode()==read(pq["worker"])and inv["controller"]["whole_after_utf8"].encode()==read(nq["worker"])
assert inv["request"]["whole_before_utf8"].encode()==q["authorities"]["parent"]["whole_six_utf8"]["stdin.bin"].encode()
assert inv["request"]["after_without_inverse_pin"]=={k:v for k,v in nq.items()if k!="cast_controller_request_inverse"}
assert json.loads(inv["request"]["whole_before_utf8"])==pq
for k in("plan","common","reference","reference_controller","fixed_reference_controller","strict_comparer","owner_dependencies","python","original_worker","original_native_actual_request"):
 assert nq[k]==pq[k],k
R={s:json.loads(read(e))for s,e in q["reports"].items()}
assert R["candidate"]["static_binding"]==fact and R["candidate"]["source_index"]==BQ["source_index"]and R["candidate"]["native"]==BQ["native"]and R["candidate"]["client14"]==I["client14"]
assert {k:(v["bytes"],v["sha256"])for k,v in R["parent"]["client14"].items()}=={k:(v["bytes"],v["sha256"])for k,v in I["client14"].items()}
assert read(pq["native"])!=read(nq["native"])
observations={};diff_summaries={};results={};artifact_tables={}
for side in("parent","candidate"):
 r=R[side];rq=requests[side];a=q["authorities"][side]
 assert r["counts"]["cases"]==r["counts"]["observed"]==3043 and r["client_kind"]=="matching"
 assert r["plan"]==q["plan"]and r["reference"]==q["reference"]and r["strict_comparer"]==q["comparer"]and r["common"]==rq["common"]
 assert r["status"]=="FAIL_NATIVE_CAST_AUTOGRAD_DIFFERENCES"and a["terminal"]["status"]==r["status"]and a["terminal"]["counts"]==r["counts"]and a["terminal"]["report"]==q["reports"][side]and a["terminal"]["failure"]is None
 assert not r.get("failure")and not r.get("cleanup_failure")and not r["SOURCE_admission"]and not r["full_PyTorch_qualification"]and not r["Torch_executed"]and not r["Python_numerical_fallback"]
 assert len(r["actual_children"])==48 and len(r["batches"])==r["expected_native_sessions"]==24 and r["batch_size"]==128
 for c in r["actual_children"]:assert c==dict(executable=rq["native"]["path"],argv=[rq["native"]["path"]],cwd=None,env={"PATH":""})
 for e in r["watched_inputs"].values():read(e)
 artifacts=r["artifacts"];artifact_tables[side]=artifacts
 for rel,e in artifacts.items():
  assert Path(e["path"]).relative_to(Path(q["reports"][side]["path"]).parent).as_posix()==rel
  read(e)
 obs=json.loads(read(r["observations"]));assert [o["case_id"]for o in obs]==list(range(3043));observations[side]=obs
 ds=json.loads(read(r["differences"]));at=0;fieldsum=0;summary=[];matched=[];mismatched=[]
 for c,want,got in zip(plan["cases"],expected,obs):
  fields=diff(want,got);fieldsum+=len(fields);summary.append(dict(case_id=c["id"],matched=not fields,fields=fields))
  if fields:
   assert ds[at]==dict(case=c,fields=fields,expected=want,actual=got);at+=1;mismatched.append(c["id"])
  else:matched.append(c["id"])
 assert at==len(ds)==r["counts"]["mismatched"]and len(matched)==r["counts"]["matched"]and fieldsum==r["counts"]["fields"]
 assert sum(o["kind"]=="value"for o in obs)==r["counts"]["values"]and sum(o["kind"]=="error"for o in obs)==r["counts"]["errors"]
 del ds
 diff_summaries[side]=summary
 custody=json.loads(read(artifacts["ORIGINAL_FUNCTION_CUSTODY.json"]));assert custody["whole_original_diff"]==diff_source and custody["whole_common"].encode()==read(rq["common"])
 refc=read(rq["fixed_reference_controller"]).decode();oldc=read(rq["original_worker"]).decode()
 for n,body in custody["functions"].items():assert body==whole(refc,n)
 for n,body in custody["unchanged_owner_functions"].items():assert body==whole(oldc,n)
 total_frames=total_owner=0;batchfacts=[]
 for bn,br in enumerate(r["batches"]):
  prefix="batches/%04d/"%bn
  def art(s):return read(artifacts[prefix+s])
  assert br["index"]==bn and br["first_child"]==2*bn and br["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"
  assert br["audit_after_release"]and br["owner_summary"]["all_eight_tables_checked"]and br["owner_summary"]["only_descriptor_pages_remain"]
  ix=json.loads(art("native/owners/index.json"));rp=json.loads(art("replay/full-owner-replay.json"))
  assert len(ix)==br["owner_summary"]["full_owner_reads"]==br["replay"]["owner_reads"]==rp["reads"]==rp["expected_reads"]and rp["status"]=="PASS"and rp==br["replay"]["owner"]
  assert len(rp["records"])==len(ix)
  for row,rep in zip(ix,rp["records"]):
   packed=art("native/owners/"+row["raw"]);dec=lzma.LZMADecompressor();owner=dec.decompress(packed,max_length=row["length"]+1)
   assert dec.eof and not dec.unused_data and pin(owner)==dict(bytes=row["length"],sha256=row["sha256"])
   cr=art("native/owners/"+row["census"]["path"]);assert pin(cr)=={k:row["census"][k]for k in("bytes","sha256")};census=json.loads(cr);assert census["frame"]==row["frame"]
   assert rep==dict(bytes=row["length"],equal=True,frame=row["frame"],sha256=row["sha256"])
  for name in("frames.jsonl","requests.frames.bin","responses.frames.bin"):assert art("native/"+name)==art("replay/"+name)
  frames=framing(art("native/requests.frames.bin"));assert frames==br["replay"]["frames"]
  for stage,t in(("native",br["native_terminal"]),("replay",br["replay"]["terminal"])):
   assert t==json.loads(art(stage+"/transport.json"))
   assert t["exit_code"]==0 and t["clean_eof"]and t["process_stopped"]and t["error"]is None and t["cleanup_errors"]==[]
   assert t["attempted_frames"]==t["completed_frames"]==frames and not t["automatic_request_retry"]
   assert t["binary_before"]==t["binary_after"]=={k:rq["native"][k]for k in("bytes","sha256")}
   assert art(stage+"/stderr.bin")==art(stage+"/stdout-after-responses.bin")==b""
  total_frames+=frames;total_owner+=len(ix);batchfacts.append(dict(index=bn,frames=frames,owner_reads=len(ix),native_and_replay_clean_exit0=True))
 results[side]=dict(report=q["reports"][side],native=rq["native"],source_index=rq["source_index"],counts=r["counts"],actual_job=a["job_id"],nonce=a["nonce"],actual_exit_code=1,
  status=r["status"],all_artifacts_fully_read=len(artifacts),all_watched_inputs_fully_read=len(r["watched_inputs"]),original_strict_diff_all3043_recomputed=True,
  complete_original_frames=total_frames,complete_owner_reads=total_owner,all48_native_processes_exit0=True,whole_wire_and_owner_replay=True,all_eight_tables=True,batches=batchfacts,
  observations=r["observations"],differences=r["differences"],evidence=r["evidence"],owner_checkpoints=r["autograd_owner_checkpoints"])
 print(json.dumps(dict(stage="complete_recorded_side",side=side,counts=r["counts"],frames=total_frames,owner_reads=total_owner),sort_keys=True),flush=True)
changed=[i for i in range(3043)if observations["parent"][i]!=observations["candidate"][i]]
improved=[i for i in range(3043)if not diff_summaries["parent"][i]["matched"]and diff_summaries["candidate"][i]["matched"]]
regressed=[i for i in range(3043)if diff_summaries["parent"][i]["matched"]and not diff_summaries["candidate"][i]["matched"]]
changed_still_failing=[i for i in changed if not diff_summaries["candidate"][i]["matched"]]
delta=dict(changed_case_ids=changed,newly_full_field_matched=improved,full_field_regressions=regressed,changed_still_failing=changed_still_failing,
 unchanged_observations=len(plan["cases"])-len(changed),all_original_cases_preserved=True,
 complete_changed_records=[dict(case=plan["cases"][i],expected=expected[i],before=observations["parent"][i],after=observations["candidate"][i],
  before_fields=diff_summaries["parent"][i]["fields"],after_fields=diff_summaries["candidate"][i]["fields"],whole_observation_delta=diff(observations["parent"][i],observations["candidate"][i]))for i in changed])
assert changed==improved==[2268,2270,2271,2273,2274,2276,2277,2279,2286,2288,2289,2291,2292,2294,2295,2297]and regressed==changed_still_failing==[]
assert results["parent"]["counts"]["matched"]==139 and results["candidate"]["counts"]["matched"]==155
assert results["parent"]["counts"]["fields"]==5454 and results["candidate"]["counts"]["fields"]==5358
ap=put("ACTUAL_PARENT_AND_CANDIDATE_AUTHORITIES.json",q["authorities"]);dp=put("COMPLETE_PARENT_TO_CANDIDATE_DELTA.json",delta)
sump=put("ALL3043_COMPLETE_ORIGINAL_DIFF_SUMMARIES.json",diff_summaries);ip=put("ALL_ORIGINAL_ARTIFACT_PINS.json",artifact_tables)
rp=put("REPORT.json",dict(schema="r47.complex-direct-leaf-version.full3043-recorded-delta.v1",status="PASS_RECORDED_COMPLETE3043_DELTA_WITH_REMAINING_FAILURES",
 native=BQ["native"],source_index=BQ["source_index"],original_plan=q["plan"],original_reference=q["reference"],original_comparer=q["comparer"],
 results=results,delta=dp,changed_case_ids=changed,newly_matched=improved,regressions=regressed,unchanged_observations=3027,
 authorities=ap,artifact_index=ip,all3043_diff_summaries=sump,candidate_full3043_pass=False,new_native_executed=False,new_Torch_executed=False,new_compiler_executed=False,full_SOURCE=None))
allread=put("COMPLETE_READ_INPUT_INDEX.json",watched)
hp=put("FINAL_HANDOFF.json",dict(schema="r47.complex-direct-leaf-version.actual-increment-fullpopulation.v1",status="ACTUAL_COLD65_AND_FULL3043_INCREMENT_VERIFIED",
 native=BQ["native"],source_index=BQ["source_index"],prior_focused_handoff=q["prior_handoff"],independent_increment=q["increment"],report=rp,
 complete_collector_inverse=cip,complete_delta=dp,actual_authorities=ap,artifact_index=ip,complete_read_input_index=allread,original_population=3043,matching_before=139,matching_after=155,
 newly_matched=improved,regressions=regressed,unchanged_observations=3027,remaining_mismatches=2888,remaining_field_differences=5358,
 original_actual_exit_code=1,actual_full3043_pass=False,canonical_focus=dict(matched=16,total=16,fields=0),full_SOURCE=None,final_merged_native=None))
print(json.dumps(dict(status="PASS_RECORDED_COMPLETE3043_DELTA_WITH_REMAINING_FAILURES",handoff=hp,report=rp,delta=dp,authorities=ap,changed=changed,newly_matched=improved,regressions=regressed,after=results["candidate"]["counts"]),sort_keys=True),flush=True)
