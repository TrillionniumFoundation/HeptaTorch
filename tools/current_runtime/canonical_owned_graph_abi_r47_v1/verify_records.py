"""Recheck the frozen before/after four-case records, exact controls, wire bytes and complete Owner states."""
import ast,hashlib,json,lzma,struct
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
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
 assert inv["outer_timeout_seconds"]==1200 and inv["outer_memory_bytes"]==4294967296 and inv["native_request_timeout_seconds"]==30 and inv["replay_timeout_seconds"]==10
 return dict(inverse=ctrl["inverse"],whole_unchanged_definitions=defs,exact_forward_and_reverse=True)

def verify(recorded,state,endpoints):
 global read
 read=recorded
 H=json.loads(read(state["handoff"]));Rreview=json.loads(read(H["report"]));authorities=json.loads(read(H["actual_authorities"]))
 assert H["native"]==state["native"]and H["cold_source_index"]==state["cold_source_index"]and H["effective_source_index"]==state["effective_source_index"]
 assert H["status"]=="PASS_CANONICAL_GRAPH_ABI_ORIGINAL_FOUR_COMPLETE_READBACK"and H["full3043"]is None and H["full_SOURCE"]is None
 assert H["high_rank_matching_graph_fix"]is None and H["all_non_graph_observations_identical"]and H["matching14_unchanged"]and H["source82_unchanged"]
 SH=json.loads(read(state["static_handoff"]));SA=json.loads(read(state["static_authority"]));ss={n:read(e)for n,e in SA["six"].items()}
 assert set(ss)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"}and all(ss[n]==b.encode()for n,b in SA["whole_six_utf8"].items())
 sr=json.loads(ss["request.json"]);se=json.loads(ss["exit.json"]);sw=json.loads(ss["exit.witness.json"]);sapi=SA["api_status"]
 assert all(x["job_id"]==SA["job_id"]and x["launch_nonce"]==SA["nonce"]for x in(sr,se,sw,sapi))
 assert se["exit_code"]==sapi["exit_code"]==0 and sw["exit_sha256"]==pin(ss["exit.json"])["sha256"]
 for x in(se,sapi):
  assert x["output_complete"]and x["output_durable"]and not x["cancelled"]and not x["timed_out"]and all(x["log_synced"].values())and not any(x["log_truncated"].values())and not any(x["log_errors"].values())
 assert sr["args"]==["-I","-S","-B","-c",read(SH["controller"]).decode()]
 assert sr["executable"]=="/usr/bin/python3"and sr["cwd"]=="/home/qq/HeptaTorch-work"and sr["env"]=={}and sr["timeout_seconds"]==300 and sr["memory_max_bytes"]==2147483648
 assert json.loads(ss["stdin.bin"])==json.loads(read(SH["request"]))and not ss["stderr.log"]
 for n in("stdout","stderr"):
  a=SA["api_complete_streams"][n];b=ss[n+".log"];assert a["offset"]==0 and a["eof"]and a["size"]==a["next_offset"]==len(b)and a["text"].encode()==bytes.fromhex(a["bytes_hex"])==b
 assert json.loads(ss["stdout.log"].splitlines()[-1])["handoff"]==state["static_handoff"]
 F=json.loads(read(H["preserved_collection_failure"]));fs={n:read(e)for n,e in F["six"].items()}
 assert all(fs[n]==b.encode()for n,b in F["whole_six_utf8"].items())
 fe=json.loads(fs["exit.json"]);fw=json.loads(fs["exit.witness.json"]);fr=json.loads(fs["request.json"])
 assert all(x["job_id"]==F["job_id"]and x["launch_nonce"]==F["nonce"]for x in(fe,fw,fr,F["api_status"]))
 assert fe["exit_code"]==F["api_status"]["exit_code"]==1 and fw["exit_sha256"]==pin(fs["exit.json"])["sha256"]and fe["output_complete"]and fe["output_durable"]
 repair=json.loads(read(H["collector_representation_repair"]));ed=repair["semantic_binding_edit"]
 assert repair["controller_before"].count(ed["before"])==1 and repair["controller_before"].replace(ed["before"],ed["after"],1)==repair["controller_after_binding_before_failure_preservation"]
 assert repair["controller_after_binding_before_failure_preservation"].replace(ed["after"],ed["before"],1)==repair["controller_before"]
 original_collector=json.loads(read(state["collector_authority"]));cs={n:read(e)for n,e in original_collector["six"].items()}
 assert set(cs)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"}
 assert all(cs[n]==s.encode()for n,s in original_collector["whole_six_utf8"].items())
 cr=json.loads(cs["request.json"]);ce=json.loads(cs["exit.json"]);cw=json.loads(cs["exit.witness.json"]);ca=original_collector["api_status"]
 assert all(x["job_id"]==original_collector["job_id"]and x["launch_nonce"]==original_collector["nonce"]for x in(cr,ce,cw,ca))
 assert ce["exit_code"]==ca["exit_code"]==0 and cw["exit_sha256"]==pin(cs["exit.json"])["sha256"]
 for x in(ce,ca):
  assert x["output_complete"]and x["output_durable"]and not x["cancelled"]and not x["timed_out"]
  assert all(x["log_synced"].values())and not any(x["log_truncated"].values())and not any(x["log_errors"].values())
 assert not cs["stderr.log"]and cr["args"]==["-I","-S","-B","-c",read(original_collector["controller"]).decode()]
 assert cr["executable"]=="/usr/bin/python3"and cr["cwd"]=="/home/qq/HeptaTorch-work"and cr["env"]=={}and cr["timeout_seconds"]==300 and cr["memory_max_bytes"]==2147483648 and cr["nice"]==0 and cr["cpu_quota_percent"]is None
 for n in("stdout","stderr"):
  a=original_collector["api_complete_streams"][n];b=cs[n+".log"];assert a["offset"]==0 and a["eof"]and a["next_offset"]==a["size"]==len(b)
  assert a["text"].encode()==bytes.fromhex(a["bytes_hex"])==b and ce["log_bytes"][n]["seen"]==ce["log_bytes"][n]["stored"]==len(b)
 assert json.loads(cs["stdout.log"].splitlines()[-1])==original_collector["terminal"]and original_collector["terminal"]["handoff"]==state["handoff"]and original_collector["terminal"]["report"]==H["report"]
 assert cs["stdin.bin"]==read(original_collector["request"])
 q=json.loads(cs["stdin.bin"]);ids=[1,19,199,217]
 compare=read(q["comparer"]).decode();diff_source=whole_def(compare,"diff");ns={};exec(compile(diff_source,"original_strict_diff","exec"),ns);diff=ns["diff"]
 plan=json.loads(read(q["plan"]));ref=json.loads(read(q["reference"]))
 assert len(plan["cases"])==ref["calls"]==3043 and len(ref["eleven_checks"])==11 and all(ref["eleven_checks"].values())
 fixed_cases={c["id"]:c for c in plan["cases"]};frozen_expected=None
 allobs={};totals={}
 for version in("baseline","candidate"):
  A=authorities[version];actual(A);R=json.loads(read(q["reports"][version]));ctrl=q["controls"][version];nq=json.loads(read(ctrl["request"]))
  assert R["native"]==state["native"]and R["source_index"]==state["cold_source_index"]and R["client_kind"]=="canonical"
  expect=endpoints["after"if version=="candidate"else"before"]["canonical_client14"]
  assert {n:{k:e[k]for k in("bytes","sha256")}for n,e in R["client14"].items()}==expect
  assert R["counts"]["cases"]==R["counts"]["observed"]==4 and R["selected_case_ids"]==ids and R["full_original_population"]==3043
  assert not R["SOURCE_admission"]and not R["full_PyTorch_qualification"]and not R["Torch_executed"]and not R["Python_numerical_fallback"]
  assert A["terminal"]["report"]==q["reports"][version]and A["terminal"]["counts"]==R["counts"]and A["terminal"]["failure"]is None
  assert R["counts"]==Rreview["results"][version]["counts"]
  assert ctrl["controller"]==A["controller"]and ctrl["request"]==A["request"]and ctrl["launch"]==A["launch"]and nq["worker"]==ctrl["controller"]
  unchanged_controls(ctrl,nq)
  assert len(R["actual_children"])==2 and len(R["batches"])==R["expected_native_sessions"]==1 and R["batch_size"]==128
  for child in R["actual_children"]:assert child==dict(executable=state["native"]["path"],argv=[state["native"]["path"]],cwd=None,env={"PATH":""})
  artifacts={k:read(e)for k,e in R["artifacts"].items()}
  assert all(Path(e["path"]).relative_to(Path(q["reports"][version]["path"]).parent).as_posix()==k for k,e in R["artifacts"].items())
  selection=json.loads(artifacts["EXACT_FOUR_ORIGINAL_CASES_AND_EXPECTED.json"])
  assert selection["full_plan"]==q["plan"]and selection["full_reference"]==q["reference"]and selection["full_original_population"]==3043 and selection["selection_ids"]==ids and not selection["projection_or_normalization"]
  cases={c["id"]:c for c in selection["selected_cases"]};expected={o["case_id"]:o for o in selection["selected_expected"]}
  assert list(cases)==list(expected)==ids and selection["selected_cases"]==[fixed_cases[i]for i in ids]
  if frozen_expected is None:frozen_expected=selection["selected_expected"]
  else:assert selection["selected_expected"]==frozen_expected
  obs=json.loads(read(R["observations"]));recorded_diffs=json.loads(read(R["differences"]));assert [x["case_id"]for x in obs]==ids
  ds=[dict(case=cases[o["case_id"]],fields=diff(expected[o["case_id"]],o),expected=expected[o["case_id"]],actual=o)for o in obs];ds=[d for d in ds if d["fields"]]
  assert ds==recorded_diffs and sum(len(d["fields"])for d in ds)==R["counts"]["fields"]
  assert all(len(o["backward"])==3 and all(x["result"]=={"kind":"value","value":None,"warnings":[]}for x in o["backward"])for o in obs)
  if version=="candidate":assert not ds and R["counts"]["matched"]==4 and A["expected_exit_code"]==0
  else:
   assert len(ds)==4 and R["counts"]["fields"]==16 and R["counts"]["matched"]==0 and A["expected_exit_code"]==1
   for d in ds:
    assert {v["path"]for v in d["fields"]}=={"/graph_before","/backward/0/graph_after","/backward/1/graph_after","/backward/2/graph_after"}
    for v in d["fields"]:assert v["reason"]=="keys"and v["actual"]["error"]==dict(message="invalid native grad_fn result",qualified_type="heptatorch._native.ProtocolError",type="ProtocolError")
  custody=json.loads(artifacts["ORIGINAL_FUNCTION_CUSTODY.json"]);assert custody["whole_original_diff"]==diff_source and custody["whole_common"].encode()==read(nq["common"])
  refc=read(nq["fixed_reference_controller"]).decode();original=read(nq["original_worker"]).decode()
  for n,body in custody["functions"].items():assert body==whole_def(refc,n)
  for n,body in custody["unchanged_owner_functions"].items():assert body==whole_def(original,n)
  br=R["batches"][0];prefix="batches/0000/"
  assert br["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"and br["audit_after_release"]and br["owner_summary"]["all_eight_tables_checked"]and br["owner_summary"]["only_descriptor_pages_remain"]
  index=json.loads(artifacts[prefix+"native/owners/index.json"]);replayed=json.loads(artifacts[prefix+"replay/full-owner-replay.json"])
  assert len(index)==br["owner_summary"]["full_owner_reads"]==br["replay"]["owner_reads"]==replayed["reads"]==replayed["expected_reads"]==42 and replayed["status"]=="PASS"
  assert replayed==br["replay"]["owner"]and len(replayed["records"])==42
  for row,rep in zip(index,replayed["records"]):
   dec=lzma.LZMADecompressor();owner=dec.decompress(artifacts[prefix+"native/owners/"+row["raw"]],max_length=row["length"]+1)
   assert dec.eof and not dec.unused_data and pin(owner)==dict(bytes=row["length"],sha256=row["sha256"])
   cb=artifacts[prefix+"native/owners/"+row["census"]["path"]];assert pin(cb)=={k:row["census"][k]for k in("bytes","sha256")}and json.loads(cb)["frame"]==row["frame"]
   assert rep==dict(bytes=row["length"],equal=True,frame=row["frame"],sha256=row["sha256"])
  for name in("frames.jsonl","requests.frames.bin","responses.frames.bin"):assert artifacts[prefix+"native/"+name]==artifacts[prefix+"replay/"+name]
  wire=artifacts[prefix+"native/requests.frames.bin"];at=count=0
  while at<len(wire):
   magic,n=struct.unpack_from("<8sQ",wire,at);assert magic==b"HTOWNR01"and at+16+n<=len(wire);at+=16+n;count+=1
  assert at==len(wire)and count==br["replay"]["frames"]==(5211 if version=="candidate"else 657)
  for stage,t in(("native",br["native_terminal"]),("replay",br["replay"]["terminal"])):
   assert t==json.loads(artifacts[prefix+stage+"/transport.json"])
   assert t["exit_code"]==0 and t["clean_eof"]and t["process_stopped"]and t["error"]is None and t["cleanup_errors"]==[]
   assert t["attempted_frames"]==t["completed_frames"]==count and not t["automatic_request_retry"]
   assert t["binary_before"]==t["binary_after"]=={k:state["native"][k]for k in("bytes","sha256")}
   for n in("stderr.bin","stdout-after-responses.bin"):assert artifacts[prefix+stage+"/"+n]==b""
  allobs[version]=obs;totals[version]=dict(frames=count,owner_reads=42,artifacts=len(artifacts),matched=R["counts"]["matched"],fields=R["counts"]["fields"],actual_exit=A["expected_exit_code"])
 for a,b in zip(allobs["baseline"],allobs["candidate"]):
  aa=json.loads(json.dumps(a));bb=json.loads(json.dumps(b));aa.pop("graph_before");bb.pop("graph_before")
  for x,y in zip(aa["backward"],bb["backward"]):x.pop("graph_after");y.pop("graph_after")
  assert aa==bb
 assert not[n for n in __import__("sys").modules if n in("torch","numpy")or n.startswith(("torch.","numpy."))]
 return dict(selected_ids=ids,original_population=3043,baseline=totals["baseline"],candidate=totals["candidate"],all_non_graph_observations_identical=True,all24_backward_calls_success=True,full3043=None,full_SOURCE=None,high_rank_matching_graph_fix=None)
