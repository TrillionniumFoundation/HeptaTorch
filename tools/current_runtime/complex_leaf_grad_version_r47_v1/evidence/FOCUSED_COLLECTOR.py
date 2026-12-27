"""Read-only complete collection of both clients sixteen fixed complex identity cases."""
import ast,hashlib,json,lzma,os,stat,struct,sys,types,zlib
from pathlib import Path
raw=sys.stdin.buffer.read();q=json.loads(raw);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
watched={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
  before=(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns);b=f.read();t=os.fstat(f.fileno())
  assert before==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns)
 assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 watched[str(p)]=dict(e);return b
def put(n,v):
 b=v if isinstance(v,bytes)else enc(v);p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def mod(e,n):
 m=types.ModuleType(n);m.__file__=e["path"];sys.modules[n]=m;exec(compile(read(e),e["path"],"exec"),m.__dict__);return m
def whole_def(text,name):
 n=[x for x in ast.parse(text).body if isinstance(x,(ast.FunctionDef,ast.ClassDef))and x.name==name];assert len(n)==1
 return "".join(text.splitlines(keepends=True)[n[0].lineno-1:n[0].end_lineno])
def actual(a):
 six={n:read(e)for n,e in a["six"].items()}
 assert set(six)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"}
 assert all(six[n]==s.encode()for n,s in a["whole_six_utf8"].items())
 r=json.loads(six["request.json"]);e=json.loads(six["exit.json"]);w=json.loads(six["exit.witness.json"])
 assert all(x["job_id"]==a["job_id"]and x["launch_nonce"]==a["nonce"]for x in(r,e,w,a["api_status"]))
 assert e["exit_code"]==a["expected_exit_code"]==a["api_status"]["exit_code"]and w["exit_sha256"]==pin(six["exit.json"])["sha256"]
 for x in(e,a["api_status"]):
  assert x["output_complete"]and x["output_durable"]and not x["cancelled"]and not x["timed_out"]
  assert all(x["log_synced"].values())and not any(x["log_truncated"].values())and not any(x["log_errors"].values())
 assert not six["stderr.log"]and six["stdin.bin"]==read(a["request"])
 L=json.loads(read(a["launch"]));assert L["stdin"].encode()==six["stdin.bin"]
 for k in("args","executable","cwd","env","timeout_seconds","memory_max_bytes"):assert r[k]==L[k],k
 assert r["timeout_seconds"]==1200 and r["memory_max_bytes"]==4294967296 and r["env"]=={"PYTHONHASHSEED":"0"}and r["nice"]==0 and r["cpu_quota_percent"]is None
 assert r["args"]==["-I","-S","-B",a["controller"]["path"]]
 for n,k in(("stdout.log","stdout"),("stderr.log","stderr")):
  b=six[n];v=a["api_complete_streams"][k]
  assert v["offset"]==0 and v["eof"]and v["size"]==v["next_offset"]==len(b)and v["text"].encode()==b and bytes.fromhex(v["bytes_hex"])==b
  assert e["log_bytes"][k]["seen"]==e["log_bytes"][k]["stored"]==len(b)
 assert json.loads(six["stdout.log"].splitlines()[-1])==a["terminal"]
 return r
def unchanged_controls(ctrl,nq):
 inv=json.loads(read(ctrl["inverse"]));old=read(nq["previous_full_worker"]);new=read(ctrl["controller"])
 assert inv["controller_before"].encode()==old and inv["controller_after"].encode()==new
 assert inv["request_before"].encode()==read(nq["previous_full_request"])
 assert inv["request_after_without_inverse_pin"]=={k:v for k,v in nq.items()if k!="focused_control_inverse"}
 out=old.decode()
 for ed in inv["controller_edits"]:
  assert out.count(ed["before"])==ed["count"];out=out.replace(ed["before"],ed["after"],ed["count"])
 assert out.encode()==new
 for ed in reversed(inv["controller_edits"]):
  assert out.count(ed["after"])==ed["count"];out=out.replace(ed["after"],ed["before"],ed["count"])
 assert out.encode()==old
 defs=[]
 for x in ast.parse(old.decode()).body:
  if isinstance(x,(ast.FunctionDef,ast.ClassDef)):
   assert whole_def(old.decode(),x.name)==whole_def(new.decode(),x.name);defs.append(x.name)
 prior_request=json.loads(read(inv["previous_focused_request"]));resources=json.loads(read(inv["previous_focused_inverse"]))
 assert prior_request["focused_control_inverse"]==inv["previous_focused_inverse"]and resources["request_after_without_inverse_pin"]=={k:v for k,v in prior_request.items()if k!="focused_control_inverse"}
 assert resources["controller_after"].encode()==read(prior_request["worker"])
 assert resources["outer_timeout_seconds"]==1200 and resources["outer_memory_bytes"]==4294967296 and resources["native_request_timeout_seconds"]==30 and resources["replay_timeout_seconds"]==10
 return dict(inverse=ctrl["inverse"],whole_unchanged_definitions=defs,exact_forward_and_reverse=True)

put("REQUEST.raw.json",raw);put("CONTROLLER.py",q["collector_code"].encode())
lp=put("DECLARED_LAUNCH.json",dict(q["launch_fields"],args=["-I","-S","-B","-c",q["collector_code"]],stdin=raw.decode()))
old_collector=q["previous_collector"]
for name in ("pin","enc","read","put","mod","whole_def","actual"):
 assert whole_def(old_collector,name)==whole_def(q["collector_code"],name),name
cp=put("COMPLETE_COLLECTOR_FORWARD_INVERSE.json",dict(controller_before=old_collector,controller_after=q["collector_code"],whole_unchanged_functions=["pin","enc","read","put","mod","whole_def","actual"],new_launch=lp,scope="Explicit sixteen fixed complex identity cases on each unchanged client; all original observer and strict comparisons retained"))
def forbid(event,args):
 if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("read-only collection forbids native/compiler/network execution")
 if event=="import"and(str(args[0])in("torch","numpy")or str(args[0]).startswith(("torch.","numpy."))):raise RuntimeError("no numerical fallback")
sys.addaudithook(forbid)
failure=q["preserved_collector_failure"]
assert all(read(e)==failure["whole_six_utf8"][n].encode()for n,e in failure["six"].items())
assert json.loads(failure["whole_six_utf8"]["exit.json"])["exit_code"]==1 and "KeyError: 'outer_timeout_seconds'"in failure["whole_six_utf8"]["stderr.log"]
assert json.loads(failure["whole_six_utf8"]["request.json"])["args"]==["-I","-S","-B","-c",q["previous_complex_collector"]]
fp=put("PRESERVED_COLLECTOR_FAILURE.json",failure)
put("RESOURCE_SCHEMA_REPAIR_WHOLE_FORWARD_INVERSE.json",dict(before_controller=q["previous_complex_collector"],after_controller=q["collector_code"],before_request=failure["whole_six_utf8"]["stdin.bin"],after_request=raw.decode(),failure=fp,original_resource_equalities_unchanged=True))
SH=json.loads(read(q["static_handoff"]));CH=json.loads(read(q["cold_handoff"]))
read(q["static_authority"]);read(q["cold_authority"])
B=mod(q["binding"],"complex_sixteen_final_exact_binding");bq=json.loads(read(q["binding_request"]));M,I,fact=B.verify(read,bq)
assert (I["functions"],I["blocks"],I["instructions"],I["external_calls"],I["unit_count"])==(4443,45429,214836,24994,64)
assert len(I["source82"])==82 and len(I["canonical_client14"])==len(I["client14"])==14 and len(I["limits"])==14
assert SH["index"]==CH["source_index"]==bq["source_index"]and CH["native"]==bq["native"]
plan=json.loads(read(q["plan"]));ref=json.loads(read(q["reference"]));assert len(plan["cases"])==ref["calls"]==3043
assert len(ref["eleven_checks"])==11 and all(ref["eleven_checks"].values())
all_expected=json.loads(read(ref["observations"]));assert len(all_expected)==3043
ids=[2268,2270,2271,2273,2274,2276,2277,2279,2286,2288,2289,2291,2292,2294,2295,2297]
assert ids==q["selected_ids"]
cases={c["id"]:c for c in plan["cases"]};expected={r["case_id"]:r for r in all_expected if r["case_id"]in ids};del all_expected
assert len(expected)==16
compare=read(q["comparer"]).decode();diff_source=whole_def(compare,"diff");ns={};exec(compile(diff_source,q["comparer"]["path"],"exec"),ns);diff=ns["diff"]
parent_R=json.loads(read(q["parent_matching_report"]));parent_obs=json.loads(read(parent_R["observations"]))
assert [o["case_id"]for o in parent_obs]==list(range(3043))and parent_R["counts"]["matched"]==139
version_paths={"/after/root_grad/value/version","/backward/0/after/root_grad/value/version","/backward/1/after/root_grad/value/version","/backward/1/before/root_grad/value/version","/backward/2/after/root_grad/value/version","/backward/2/before/root_grad/value/version"}
parent_version_differences=[]
for i in ids:
 d=diff(expected[i],parent_obs[i]);assert len(d)==6 and {v["path"]for v in d}==version_paths
 assert all(v["reason"]=="value"and type(v["expected"])is int and type(v["actual"])is int and v["expected"]==v["actual"]+1 for v in d)
 parent_version_differences.append(dict(case_id=i,fields=d))
authorities={};results={};all_products={};total_frames=total_owner=0
for side in("matching","canonical"):
 a=q["authorities"][side];actual(a);authorities[side]=a
 R=json.loads(read(q["reports"][side]));ctrl=q["controls"][side];nq=json.loads(read(ctrl["request"]))
 assert nq["worker"]==ctrl["controller"]and nq["binding"]==q["binding"]and nq["binding_request"]==q["binding_request"]
 assert R["static_binding"]==fact and R["source_index"]==bq["source_index"]and R["native"]==bq["native"]
 assert R["client14"]==I["canonical_client14"if side=="canonical"else"client14"]and R["client_kind"]==side
 assert R["counts"]==dict(cases=16,observed=16,matched=16,mismatched=0,fields=0,values=16,errors=0)
 assert R["selected_case_ids"]==ids and R["full_original_population"]==3043
 assert R["status"]=="PASS_NATIVE_COMPLEX_LEAF_SIXTEEN_ORIGINAL_CASES"and not R.get("failure")and not R.get("cleanup_failure")
 assert not R["SOURCE_admission"]and not R["full_PyTorch_qualification"]and not R["Torch_executed"]and not R["Python_numerical_fallback"]
 assert a["expected_exit_code"]==0 and a["terminal"]["report"]==q["reports"][side]and a["terminal"]["counts"]==R["counts"]and a["terminal"]["status"]==R["status"]and a["terminal"]["failure"]is None
 assert len(R["actual_children"])==2 and len(R["batches"])==R["expected_native_sessions"]==1 and R["batch_size"]==128
 for c in R["actual_children"]:assert c==dict(executable=bq["native"]["path"],argv=[bq["native"]["path"]],cwd=None,env={"PATH":""})
 control_fact=unchanged_controls(ctrl,nq)
 for e in R["watched_inputs"].values():read(e)
 artifacts=R["artifacts"]
 for k,e in artifacts.items():
  assert Path(e["path"]).relative_to(Path(q["reports"][side]["path"]).parent).as_posix()==k;read(e)
 def art(s):return read(artifacts[s])
 original_selection=json.loads(art("EXACT_SIXTEEN_ORIGINAL_CASES_AND_EXPECTED.json"))
 assert original_selection["full_plan"]==q["plan"]and original_selection["full_reference"]==q["reference"]and original_selection["full_original_population"]==3043 and original_selection["selection_ids"]==ids
 assert original_selection["selected_cases"]==[cases[i]for i in ids]and original_selection["selected_expected"]==[expected[i]for i in ids]and not original_selection["projection_or_normalization"]
 obs=json.loads(read(R["observations"]));recorded_diffs=json.loads(read(R["differences"]));assert [x["case_id"]for x in obs]==ids
 ds=[dict(case=cases[o["case_id"]],fields=diff(expected[o["case_id"]],o),expected=expected[o["case_id"]],actual=o)for o in obs]
 ds=[x for x in ds if x["fields"]];assert ds==recorded_diffs==[]
 assert all(len(o["backward"])==3 and all(b["result"]=={"kind":"value","value":None,"warnings":[]}for b in o["backward"])for o in obs)
 for o in obs:
  assert [b["after"]["root_grad"]["value"]["version"]for b in o["backward"]]==[1,2,3]
  assert o["after"]["root_grad"]["value"]["version"]==3
 custody=json.loads(art("ORIGINAL_FUNCTION_CUSTODY.json"));assert custody["whole_original_diff"]==diff_source and custody["whole_common"].encode()==read(nq["common"])
 refc=read(nq["fixed_reference_controller"]).decode();original=read(nq["original_worker"]).decode()
 for n,body in custody["functions"].items():assert body==whole_def(refc,n)
 for n,body in custody["unchanged_owner_functions"].items():assert body==whole_def(original,n)
 br=R["batches"][0];prefix="batches/0000/"
 assert br["index"]==0 and br["first_child"]==0 and br["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"and br["audit_after_release"]and br["owner_summary"]["all_eight_tables_checked"]and br["owner_summary"]["only_descriptor_pages_remain"]
 index=json.loads(art(prefix+"native/owners/index.json"));replayed=json.loads(art(prefix+"replay/full-owner-replay.json"))
 assert len(index)==br["owner_summary"]["full_owner_reads"]==br["replay"]["owner_reads"]==replayed["reads"]==replayed["expected_reads"]==10*len(ids)+2 and replayed["status"]=="PASS"
 assert replayed==br["replay"]["owner"]and len(replayed["records"])==len(index)
 for row,rep in zip(index,replayed["records"]):
  packed=art(prefix+"native/owners/"+row["raw"]);dec=lzma.LZMADecompressor();owner=dec.decompress(packed,max_length=row["length"]+1)
  assert dec.eof and not dec.unused_data and pin(owner)==dict(bytes=row["length"],sha256=row["sha256"])
  census_raw=art(prefix+"native/owners/"+row["census"]["path"]);assert pin(census_raw)=={k:row["census"][k]for k in("bytes","sha256")}
  census=json.loads(census_raw);assert census["frame"]==row["frame"]
  assert rep==dict(bytes=row["length"],equal=True,frame=row["frame"],sha256=row["sha256"])
 for name in("frames.jsonl","requests.frames.bin","responses.frames.bin"):assert art(prefix+"native/"+name)==art(prefix+"replay/"+name)
 wire=art(prefix+"native/requests.frames.bin");at=count=0
 while at<len(wire):
  magic,n=struct.unpack_from("<8sQ",wire,at);assert magic==b"HTOWNR01"and at+16+n<=len(wire);at+=16+n;count+=1
 assert at==len(wire)and count==br["replay"]["frames"]
 for stage,t in(("native",br["native_terminal"]),("replay",br["replay"]["terminal"])):
  assert t==json.loads(art(prefix+stage+"/transport.json"))
  assert t["exit_code"]==0 and t["clean_eof"]and t["process_stopped"]and t["error"]is None and t["cleanup_errors"]==[]
  assert t["attempted_frames"]==t["completed_frames"]==count and not t["automatic_request_retry"]
  assert t["binary_before"]==t["binary_after"]=={k:bq["native"][k]for k in("bytes","sha256")}
  for n in("stderr.bin","stdout-after-responses.bin"):assert art(prefix+stage+"/"+n)==b""
 total_frames+=count;total_owner+=len(index);all_products[side]=artifacts
 results[side]=dict(report=q["reports"][side],status=R["status"],counts=R["counts"],actual_job=a["job_id"],nonce=a["nonce"],actual_exit=0,
  observations=R["observations"],differences=R["differences"],evidence=R["evidence"],owner_checkpoints=R["autograd_owner_checkpoints"],
  complete_native_frames=count,owner_reads=len(index),all_eight_tables=True,whole_wire_and_owner_replay=True,all_artifacts_read=len(artifacts),
  all48_backwards_per_client_success=True,first_and_accumulated_gradient_versions=[1,2,3],strict_original_diff_preserved=True,control=control_fact)
 print(json.dumps(dict(stage="complete_recorded_side",side=side,frames=count,owner_reads=len(index),matched=16)),flush=True)
ap=put("ACTUAL_SIXTEEN_CASE_AUTHORITIES.json",authorities);pp=put("ALL_ORIGINAL_ARTIFACT_PINS.json",all_products)
bp=put("PARENT_MATCHING_SIXTEEN_COMPLETE_VERSION_DIFFERENCES.json",dict(parent_report=q["parent_matching_report"],case_ids=ids,fields=parent_version_differences,total_version_fields=96,all_other_original_fields_equal=True))
rp=put("REPORT.json",dict(schema="r47.complex-direct-leaf-version.complete-recorded-sixteen-review.v1",status="PASS_COMPLETE_RECORDED_SIXTEEN_BOTH_CLIENTS",
 native=bq["native"],source_index=bq["source_index"],static_handoff=q["static_handoff"],cold_handoff=q["cold_handoff"],
 original_population=3043,selected_ids=ids,results=results,total_original_frames=total_frames,total_owner_reads=total_owner,actual_authorities=ap,artifact_index=pp,
 original_reference=q["reference"],plan=q["plan"],strict_comparer=q["comparer"],parent_matching_version_differences=bp,full3043=None,full_SOURCE=None,new_native_executed=False,new_compiler_executed=False,new_Torch_executed=False))
inputs=put("COMPLETE_READ_INPUT_INDEX.json",watched)
for e in list(watched.values()):read(e)
H=dict(schema="r47.complex-direct-leaf-version.actual-focused-increment.v1",status="ACTUAL_COLD65_AND_BOTH_CLIENTS16_PASS",
 static_handoff=q["static_handoff"],cold_handoff=q["cold_handoff"],actual_static_authority=q["static_authority"],actual_cold_authority=q["cold_authority"],source_index=bq["source_index"],native=bq["native"],
 original65=CH["original65"],transform=SH["transform"],independent_verifier=SH["verifier"],functions=SH["functions"],whole_source82_client28_inverse=SH["whole_inverse"],static_proof=SH["proof"],
 collector_control_inverse=cp,preserved_collector_failure=fp,native_controls=q["controls"],actual_native_authorities=ap,complete_artifact_index=pp,complete_read_input_index=inputs,report=rp,
 results=results,total_original_frames=total_frames,total_owner_reads=total_owner,source_delta=dict(function="complex_ad_backward_r46_v1",instructions=12,blocks=2,external_calls=4,owner="complex_ad_high_r46_v1",clients_changed=0),
 full3043=None,full_SOURCE=None,final_combined_native=None,merge_contract="Apply exact whole-function T to runtime and owning unit in the selected parent; all other source and both client maps remain unchanged. Revalidate original64/14 and explicit final image qualification.")
hp=put("FINAL_HANDOFF.json",H)
print(json.dumps(dict(status="PASS_COMPLETE_RECORDED_SIXTEEN_BOTH_CLIENTS",handoff=hp,report=rp,authorities=ap,artifacts=pp,frames=total_frames,owner_reads=total_owner),sort_keys=True),flush=True)
