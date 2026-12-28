"""Read complete immutable original64 and original344 records; no native execution."""
import ast,base64,collections,hashlib,json,lzma,os,pathlib,re as field_regex,stat,struct,sys,time,traceback,types
P=pathlib.Path
CONFIG_RAW=P(sys.argv[1]).read_bytes();assert hashlib.sha256(CONFIG_RAW).hexdigest()==sys.argv[2]
CONFIG=json.loads(CONFIG_RAW)
N=P(CONFIG["native_root"]);F=P(CONFIG["cold_root"])
D=P(CONFIG["output"]);D.mkdir(parents=True,exist_ok=False)
START=time.monotonic();INDEX={};READS={};DECODED={};REPORT={"schema":"r47.original64-original344-complete-readback.v1","status":"RUNNING","native_executed":False,"Torch_executed":False,"qualification":CONFIG["behavioral_status"],"roles":{}}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def entry(path,expected=None):
 b=P(path).read_bytes();e={"path":str(path),**pin(b)}
 if expected is not None:assert {k:e[k]for k in ("bytes","sha256")}==expected,(str(path),"entry pin")
 return e
def physical(s):return {k:getattr(s,k)for k in ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def read(e):
 p=P(e["path"]);assert p.is_absolute()and not any(q.is_symlink()for q in(p,*p.parents)),str(p)
 with p.open("rb")as f:
  a=physical(os.fstat(f.fileno()));assert stat.S_ISREG(a["st_mode"])and a["st_nlink"]==1,str(p)
  b=f.read();assert a==physical(os.fstat(f.fileno()))==physical(p.stat()),str(p)
 assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 if str(p)in INDEX:assert INDEX[str(p)]=={k:e[k]for k in("path","bytes","sha256")}
 INDEX[str(p)]={k:e[k]for k in("path","bytes","sha256")};READS[str(p)]=a
 return b
def load(e):return json.loads(read(e))
def put(name,x):
 b=x if isinstance(x,bytes)else enc(x);p=D/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return {"path":str(p),**pin(b)}
def module(name,e):
 b=read(e);m=types.ModuleType(name);m.__file__=e["path"];sys.modules[name]=m;exec(compile(b,e["path"],"exec"),m.__dict__);return m
def no_native(event,args):
 if event in ("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("record-only verifier forbids process/network execution")
sys.addaudithook(no_native)
try:
 reports={}
 read({"path":sys.argv[1],**pin(CONFIG_RAW)})
 for job in CONFIG["jobs"]:
  role=job["kind"]+"-"+job["client_kind"];reports[role]=load(job["actual"]["report"])
 execution=load(CONFIG["jobs"][0]["request"])
 original_read=read
 rebindings=execution["read_rebindings"]
 for oldpath,row in rebindings.items():
  assert row["original"]["path"]==oldpath and {k:row["original"][k]for k in("bytes","sha256")}=={k:row["current"][k]for k in("bytes","sha256")}
 def read(e):
  row=rebindings.get(e["path"])
  if row is None:return original_read(e)
  assert {k:e[k]for k in("path","bytes","sha256")}==row["original"]
  return original_read(row["current"])
 Q=load(execution["original_request"])
 assert execution["current_runtime"]==CONFIG["current_runtime"]
 assert set(execution["owner_dependencies"])==set(Q["owner_dependencies"])
 for name,e in execution["owner_dependencies"].items():
  assert {k:e[k]for k in("bytes","sha256")}=={k:Q["owner_dependencies"][name][k]for k in("bytes","sha256")}
  assert read(e)==read(Q["owner_dependencies"][name])
 owner=module("complete_followup_original_owner",execution["owner_dependencies"]["observer"])
 custody=load(reports[CONFIG["jobs"][0]["kind"]+"-"+CONFIG["jobs"][0]["client_kind"]]["artifacts"]["ORIGINAL_FUNCTION_CUSTODY.json"])
 cr=read(Q["strict_comparer"]).decode()
 node=[n for n in ast.parse(cr).body if isinstance(n,ast.FunctionDef)and n.name=="diff"];assert len(node)==1
 diffbody="".join(cr.splitlines(keepends=True)[node[0].lineno-1:node[0].end_lineno]);assert diffbody==custody["whole_original_diff"]
 ns={};exec(compile(diffbody,"original_strict_diff","exec"),ns);diff=ns["diff"]
 ref=load(Q["reference"])
 assert ref["status"]=="PASS_FIXED_TORCH_CAST_AUTOGRAD_OBSERVATIONS_ONLY"and len(ref["eleven_checks"])==11 and all(ref["eleven_checks"].values())
 expected=load(ref["observations"]);plan=load(Q["plan"])
 assert len(plan["cases"])==len(expected)==3043 and [c["id"]for c in plan["cases"]]==[x["case_id"]for x in expected]==list(range(3043))
 assert {k:ref["observations"][k]for k in("bytes","sha256")}==CONFIG["original_reference_observations"]
 OR=module("complete_followup_actual_operator",CONFIG["operator_verifier"])
 operators={}
 for job in CONFIG["jobs"]:
  role=job["kind"]+"-"+job["client_kind"];base=P(job["output"])
  archive=load(job["operator_index"])
  for e in archive["files"].values():read(e)
  load(job["operator_handoff"])
  re=job["receipt"];rc=load(re);rq=load(rc["request"])
  ex={k:rq[k]for k in("command","cwd","timeout_seconds","memory_max_bytes","env","unit","controller","execution_mode","interpreter","original_launch")}
  ex.update(task_kind=job["operator_task_kind"],stdin=rc["stdin"],exit_code=job["expected_exit_code"])
  assert rq["original_launch"]=={k:job["launch"][k]for k in("path","bytes","sha256")}and rq["controller"]==job["controller"]
  assert read(rc["stdin"])==read(job["request"])
  operators[role]=OR.verify(read,{"receipt":re,"observer":CONFIG["native_observer"]},ex)
  runtime=CONFIG["current_runtime"];assert rq["interpreter"]==runtime["python"]and rq["command"][0]==runtime["invocation_path"]and rq["cwd"]==runtime["cwd"]and rq["env"]==runtime["env"]
  summary=json.loads(read(rc["stdout"]).splitlines()[-1])
  assert set(summary)=={"status","report","counts","failure"}and summary["failure"]is None
  assert summary["report"]==job["actual"]["report"]and summary["status"]==reports[role]["status"]==job["actual"]["status"]and summary["counts"]==reports[role]["counts"]==job["actual"]["counts"]
  assert "failure"not in reports[role]or reports[role]["failure"]is summary["failure"]
 re=CONFIG["cold_layout"]["receipt"];rc=load(re);rq=load(rc["request"])
 ex={k:rq[k]for k in("command","cwd","timeout_seconds","memory_max_bytes","env","unit","controller","execution_mode","interpreter","original_launch")}
 ex.update(task_kind="cold",stdin=rc["stdin"],exit_code=0)
 assert rq["original_launch"]==CONFIG["cold_layout"]["launch"]and rq["controller"]==CONFIG["cold_layout"]["controller"]
 read(CONFIG["cold_layout"]["launch"]);read(CONFIG["cold_layout"]["controller"])
 operators["cold"]=OR.verify(read,{"receipt":re,"observer":CONFIG["cold_observer"]},ex)
 REPORT["actual_operator_checks"]=operators
 cold=load(CONFIG["cold_report"])
 build=load(cold["original65"]);products=load(cold["product_readback"]);I=load(cold["source_index"]);B=P(CONFIG["cold_layout"]["build_directory"])
 assert P(cold["original65"]["path"])==B/"build.json"and P(cold["native"]["path"])==B/"heptatorch"
 assert cold["status"]=="PASS_CUMULATIVE_SOURCE_ORIGINAL64_COLD_BUILD_ONLY"and build["status"]=="PASS_NATIVE_BUILD_ONLY"
 assert len(build["processes"])==len(build["units"])+1==len(cold["children"])==65 and build["units_planned"]==64
 assert build["processes"]==products["all65_original_records"]and cold["children"]==products["children"]and build["link_exit"]==0 and build["all_inputs_unchanged"]and build["objects_reused"]is False
 objects=[]
 for row,proc,pd in zip(build["units"],build["processes"][:64],products["units"]):
  name=row["name"];assert name==proc["name"]==pd["name"]
  src=read(I["source82"]["tools/current_runtime/source/units/"+name+".hepta"])
  assert read({"path":str(B/(name+".hepta")),**pd["source"]})==src
  ob=read({"path":str(B/(name+".o")),**pd["object"]});err=read({"path":str(B/(name+".stderr")),**pd["stderr"]})
  assert ob[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",ob,16)[0]==1 and struct.unpack_from("<H",ob,18)[0]==62 and not err
  assert pin(src)=={"bytes":proc["input_bytes"],"sha256":proc["input_sha256"]}and pin(ob)=={"bytes":proc["stdout_bytes"],"sha256":proc["stdout_sha256"]}=={"bytes":row["object_bytes"],"sha256":row["object_sha256"]}
  objects.append(ob)
 for p in build["processes"]:assert p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 and not p.get("timed_out",False)
 link=read({"path":str(B/"link.request.bin"),**products["link_payload"]});assert link==b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(x))+x for x in objects)
 native=read(cold["native"]);assert pin(native)=={k:CONFIG["native"][k]for k in("bytes","sha256")}and len(native)<=build["limits"]["image_bytes"]
 assert read(entry(B/"link.stderr"))==b""
 for path,e in build["inputs"].items():read({"path":path,**e})
 for e in cold["watched_inputs"].values():read(e)
 REPORT["original65"]={"processes":65,"units":64,"all_exit_zero":True,"build":cold["original65"],"native":cold["native"],"product_readback":cold["product_readback"],"watched_inputs":len(cold["watched_inputs"]),"link_payload":pin(link),"image_limit":build["limits"]["image_bytes"]}
 allobs={};alldiff={};OBS_BY_JOB={};DIFF_BY_JOB={}
 for job in CONFIG["jobs"]:
  role=job["kind"]+"-"+job["client_kind"];r=reports[role];execution=load(job["request"]);Q=load(execution["original_request"]);O=P(job["native_output"])
  assert execution["schema"]=="r47.real344-complex-original344-native-request.v1"and execution["client_kind"]==job["client_kind"]
  population344=load(execution["original344_selection"])
  fixed344=load(population344["original_population"])
  census344=load(population344["original_failure_census"])["exact_cluster"]
  reference344=load(population344["complete_reference_projection"])
  assert fixed344["schema"]=="r47.real344.original-population.v1"and fixed344["population_unchanged"]is True
  assert fixed344["plan"]==population344["parent_plan"]==Q["plan"]
  assert population344["parent_reference_report"]==Q["reference"]and population344["reference_observations"]==ref["observations"]
  assert population344["selected_count"]==344 and population344["parent_count"]==3043 and population344["reference_rerun"]is False
  selected_ids=fixed344["original_case_ids"]
  assert len(selected_ids)==len(set(selected_ids))==344 and selected_ids==sorted(selected_ids)==census344["case_ids"]==population344["original_case_ids"]
  assert census344["count"]==344 and census344["name"]=="float32_64_to_status7"
  selected_cases=[plan["cases"][i]for i in selected_ids]
  assert selected_cases==fixed344["cases"]and [c["id"]for c in selected_cases]==selected_ids
  assert all(c["source"]in("float32","float64")and c["requires_grad"]is True and 1<=len(c["base_shape"])<=6 for c in selected_cases)
  low_ids=[c["id"]for c in selected_cases if len(c["base_shape"])<=4]
  high_ids=[c["id"]for c in selected_cases if len(c["base_shape"])in(5,6)]
  assert len(low_ids)==224 and len(high_ids)==120
  assert low_ids==fixed344["low224_ids"]==population344["low224_ids"]and high_ids==fixed344["high120_ids"]==population344["high120_ids"]
  selected_expected=[expected[i]for i in selected_ids]
  assert [r["case_id"]for r in selected_expected]==selected_ids
  assert pin(enc(selected_cases))==population344["selected_cases_identity"]and pin(enc(selected_expected))==population344["selected_reference_identity"]
  assert all(r["kind"]=="value"for r in selected_expected)
  assert len(reference344["rows"])==344 and [r["case"]["id"]for r in reference344["rows"]]==selected_ids
  for c,w,row in zip(selected_cases,selected_expected,reference344["rows"]):
   assert row["case"]==c and row["expected"]==w
   assert pin(enc(w))==census344["observation_identities"][str(c["id"])]["expected"]
  ids=selected_ids;cases=selected_cases;wants=selected_expected
  assert ids==CONFIG["original344_ids"]
  assert Q["reference"]==CONFIG["reference_report"]and Q["plan"]==CONFIG["original_plan"]
  assert r["status"]==job["actual"]["status"]and r.get("failure")is None
  cu=load(r["artifacts"]["ORIGINAL_FUNCTION_CUSTODY.json"])
  assert cu==custody and cu["numeric_fallback"]is False and cu["numeric_or_diagnostic_normalization"]is False
  assert read(Q["common"]).decode()==cu["whole_common"]
  def fnbody(text,name):
   nodes=[n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name==name];assert len(nodes)==1
   n=nodes[0];return "".join(text.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
  reference_code=read(cu["fixed_reference_controller"]).decode()
  for name,body in cu["functions"].items():assert fnbody(reference_code,name)==body
  oldworker=read(cu["original_native_worker"]).decode();worker=read(job["controller"]).decode()
  for name,body in cu["unchanged_owner_functions"].items():assert fnbody(oldworker,name)==fnbody(worker,name)==body
  assert fnbody(read(Q["strict_comparer"]).decode(),"diff")==cu["whole_original_diff"]==diffbody
  endpoint=load(execution["endpoint"])
  assert execution["endpoint"]==CONFIG["complete_source_client_binding"]["endpoint"]and execution["current_binding"]==CONFIG["complete_source_client_binding"]["binding"]
  binding_module=module("complete_getw32_current_source_cold_clients",execution["current_binding"])
  current_index,current_fact=binding_module.verify(read,endpoint)
  assert endpoint["cold_source_index"]==endpoint["source_index"]==cold["source_index"]and current_index==I
  assert r["source_index"]==endpoint["source_index"]==CONFIG["complete_source_client_binding"]["source_index"]and r["native"]==cold["native"]and r["cold_report"]==CONFIG["cold_report"]
  recorded_binding=load(r["artifacts"]["CURRENT_SOURCE_COLD_CLIENT_BINDING.json"])
  assert recorded_binding["endpoint"]==execution["endpoint"]and recorded_binding["binding"]==execution["current_binding"]
  assert recorded_binding["fact"]==current_fact
  assert execution["current_runtime"]==recorded_binding["current_runtime"]==CONFIG["current_runtime"]
  assert execution["owner_dependencies"]==recorded_binding["current_owner_dependencies"]==CONFIG["current_owner_dependencies"]
  for name,e in execution["owner_dependencies"].items():
   assert {k:e[k]for k in("bytes","sha256")}=={k:Q["owner_dependencies"][name][k]for k in("bytes","sha256")}
   assert read(e)==read(Q["owner_dependencies"][name])
  assert current_fact["status"]=="PASS_GETW32_COMPLETE_SOURCE_COLD_CLIENT_BINDING_ONLY"and current_fact["complete_current_clients"]["separate_post_cold_overlay"]is False
  assert current_fact["source82_and_both14_full_read"]and current_fact["all65_record_bytes_checked"]and current_fact["all_stack_paths_recomputed"]
  REPORT["complete_current_source_client_binding"]=current_fact["complete_current_clients"]
  sessions=(len(ids)+127)//128
  assert r["batch_size"]==128 and r["expected_native_sessions"]==sessions and len(r["batches"])==sessions and len(r["actual_children"])==2*sessions
  for child in r["actual_children"]:assert child=={"executable":cold["native"]["path"],"argv":[cold["native"]["path"]],"cwd":None,"env":{"PATH":""}}
  physical_files={str(p.relative_to(O))for p in O.rglob("*")if p.is_file()and p.name!="REPORT.json"}
  assert physical_files==set(r["artifacts"]),("artifact closure",role)
  for rel,e in r["artifacts"].items():
   assert e["path"]==str(O/rel)
   read(e)
  for e in r["watched_inputs"].values():read(e)
  obsraw=read(r["observations"]);difraw=read(r["differences"]);obs=json.loads(obsraw);ds=json.loads(difraw)
  assert [x["case_id"]for x in obs]==ids
  computed=[]
  for case,want,got in zip(cases,wants,obs):
   fields=diff(want,got)
   if fields:computed.append({"case":case,"fields":fields,"expected":want,"actual":got})
  assert enc(computed)==difraw
  counts={"cases":len(ids),"observed":len(obs),"matched":len(ids)-len(ds),"mismatched":len(ds),"fields":sum(len(x["fields"])for x in ds),"values":sum(x["kind"]=="value"for x in obs),"errors":sum(x["kind"]=="error"for x in obs)}
  assert counts==r["counts"]==job["actual"]["counts"]
  assert counts["cases"]==counts["observed"]==len(ids)
  ds=computed;del difraw
  evidence=load(r["evidence"]);checkpoints=load(r["autograd_owner_checkpoints"]);assert len(evidence)==len(ids)
  assert all(point["case_id"]in ids for point in checkpoints)
  assert [x["case_id"]for x in evidence]==ids and all(x["matched"]==(x["case_id"]not in{d["case"]["id"]for d in ds})for x in evidence)
  batchfacts=[];ownerrecords=[]
  for batch in r["batches"]:
   root=P(batch["root"]);assert root==O/"batches"/("%04d"%batch["index"])and batch["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"and batch["audit_after_release"]is True
   sr=root/"native";rp=root/"replay"
   tn=load(r["artifacts"][str((sr/"transport.json").relative_to(O))]);tr=load(r["artifacts"][str((rp/"transport.json").relative_to(O))])
   assert tn==batch["native_terminal"]and tr==batch["replay"]["terminal"]
   for terminal in (tn,tr):
    assert terminal["exit_code"]==0 and terminal["clean_eof"]and terminal["process_stopped"]and terminal["error"]is None and terminal["cleanup_errors"]==[]
    assert terminal["stderr"]["bytes"]==terminal["stdout_after_responses"]["bytes"]==0 and terminal["attempted_frames"]==terminal["completed_frames"]
    assert terminal["binary_before"]==terminal["binary_after"]==pin(native)
   rawbins={}
   for name in ("requests.frames.bin","responses.frames.bin","frames.jsonl"):
    a=read(r["artifacts"][str((sr/name).relative_to(O))]);b=read(r["artifacts"][str((rp/name).relative_to(O))]);assert a==b
    assert pin(a)==tn[name]==tr[name];rawbins[name]=a
   req=rawbins["requests.frames.bin"];res=rawbins["responses.frames.bin"];ai=bi=n=0
   for line in rawbins["frames.jsonl"].splitlines():
    row=json.loads(line);n+=1;assert row["frame"]==n
    ar,an=struct.unpack_from("<8sQ",req,ai);br,bn=struct.unpack_from("<8sQ",res,bi)
    assert ar==b"HTOWNR01"and br==b"HTOWNS01"and ai+16+an<=len(req)and bi+16+bn<=len(res)
    assert pin(req[ai:ai+16+an])==row["request"]and pin(res[bi:bi+16+bn])==row["response"]
    ai+=16+an;bi+=16+bn
   assert ai==len(req)and bi==len(res)and n==tn["completed_frames"]==batch["replay"]["frames"]
   index=load(r["artifacts"][str((sr/"owners/index.json").relative_to(O))]);summary=load(r["artifacts"][str((sr/"owners/SUMMARY.json").relative_to(O))])
   replay=load(r["artifacts"][str((rp/"full-owner-replay.json").relative_to(O))])
   assert summary==batch["owner_summary"]and replay==batch["replay"]["owner"]and summary["all_eight_tables_checked"]and summary["only_descriptor_pages_remain"]
   assert len(index)==summary["full_owner_reads"]==replay["reads"]==replay["expected_reads"]==batch["replay"]["owner_reads"]and replay["status"]=="PASS"
   firstmem=None;lastmem=None
   for row,replayed in zip(index,replay["records"]):
    e=r["artifacts"][str((sr/"owners"/row["raw"]).relative_to(O))];packed=read(e)
    dec=lzma.LZMADecompressor();raw=dec.decompress(packed);assert dec.eof and not dec.unused_data and len(raw)==row["length"]and hashlib.sha256(raw).hexdigest()==row["sha256"]
    DECODED[row["sha256"]]={"bytes":len(raw),"sha256":row["sha256"]}
    m=owner.Memory(raw);tables={str(kind):{str(token):list(v)for token,v in owner.live_rows(m,kind).items()}for kind in range(1,9)};nodes={}
    for ix in range(1,m.q(8)):
     nd=owner.indexed_node(m,ix);assert nd[38]in(0,1)
     if nd[38]:nodes[str(ix)]=list(nd)
    for tok,trow in tables["1"].items():
     nd=owner.indexed_node(m,trow[6]);assert nd[24]==int(tok)and nd[38]==nd[30]==1 and list(trow[2:5])==list(nd[27:30]);m.row(2,nd[27]);m.row(3,nd[28])
    census={"frame":row["frame"],"label":row["label"],"slots":m.slots,"next_node":m.q(8),"live_counts":m.live_counts(),"all_eight_live_tables":tables,"all_live_descriptors84":nodes}
    ce={"path":str(sr/"owners"/row["census"]["path"]),"bytes":row["census"]["bytes"],"sha256":row["census"]["sha256"]};assert enc(census)==read(ce)
    assert replayed=={"frame":row["frame"],"sha256":row["sha256"],"bytes":row["length"],"equal":True}
    if firstmem is None:firstmem=m
    lastmem=m;ownerrecords.append(row)
   roots=owner.live_rows(firstmem,1);assert len(roots)==1;root_handle,root_row=next(iter(roots.items()));root_node=owner.indexed_node(firstmem,root_row[6])
   assert index[-1]["label"]=="all-public-handles-released"and owner.descriptor_only_contract(lastmem.raw,root_row[6],root_node[27],root_node[28])
   batchfacts.append({"index":batch["index"],"frames":n,"owner_reads":len(index),"native_pid":tn["pid"],"replay_pid":tr["pid"],"all_raw_wire_equal":True,"all_owner_tables_and_descriptors_recomputed":True})
  for point in checkpoints:assert point["owner"]in ownerrecords and point["frame"]==point["owner"]["frame"]
  for e in evidence:
   for k in ("owner_before","owner_after","owner_released"):assert e[k]in ownerrecords
  REPORT["roles"][role]={"counts":counts,"original_status":r["status"],"report":entry(O/"REPORT.json"),"observations":r["observations"],"differences":r["differences"],"artifact_count":len(r["artifacts"]),"artifact_bytes":sum(v["bytes"]for v in r["artifacts"].values()),"watched_inputs":len(r["watched_inputs"]),"checkpoints":len(checkpoints),"owner_reads":len(ownerrecords),"frames":sum(b["frames"]for b in batchfacts),"batches":batchfacts,"full_original_strict_comparer_recomputed":True}
  allobs[role]=obsraw;alldiff[role]=enc(ds);OBS_BY_JOB[role]=obs;DIFF_BY_JOB[role]=ds
 if len(CONFIG["jobs"])==2:
  assert allobs["original344-canonical"]==allobs["original344-matching"]and alldiff["original344-canonical"]==alldiff["original344-matching"]
  REPORT["both344_observations_and_differences_byte_equal"]=True
 else:assert len(CONFIG["jobs"])==1
 for path,e in list(INDEX.items()):assert READS[path]==physical(P(path).stat()),("input changed after complete verification",path)
 REPORT["status"]="PASS_COMPLETE_ORIGINAL_RECORDS_VERIFIED";REPORT["behavioral_status"]={j["kind"]+"-"+j["client_kind"]:j["actual"]["status"]for j in CONFIG["jobs"]};REPORT["all_selected_original344_records_checked"]=True
except BaseException as e:REPORT.update(status="FAIL_COMPLETE_ORIGINAL_RECORDS_VERIFICATION",error={"type":type(e).__name__,"text":str(e)},traceback=traceback.format_exc())
REPORT["elapsed_seconds"]=time.monotonic()-START
REPORT["physical_file_index"]=put("COMPLETE_ACTUAL_READ_INDEX.json",{"files":INDEX,"physical":READS,"files_count":len(INDEX),"total_bytes":sum(e["bytes"]for e in INDEX.values())})
REPORT["decoded_owner_index"]=put("COMPLETE_DECODED_OWNER_INDEX.json",{"unique_owners":DECODED,"count":len(DECODED),"bytes":sum(e["bytes"]for e in DECODED.values())})
rp=put("REPORT.json",REPORT);hp=put("HANDOFF.json",{"status":REPORT["status"],"behavioral_status":REPORT.get("behavioral_status"),"report":rp,"roles":REPORT["roles"],"original65":REPORT.get("original65"),"actual_operator_checks":REPORT.get("actual_operator_checks"),"physical_file_index":REPORT["physical_file_index"],"decoded_owner_index":REPORT["decoded_owner_index"],"native_executed":False,"new_qualification":False})
print(json.dumps({"status":REPORT["status"],"report":rp,"handoff":hp,"error":REPORT.get("error")},sort_keys=True),flush=True)
raise SystemExit(0 if REPORT["status"]=="PASS_COMPLETE_ORIGINAL_RECORDS_VERIFIED"else 1)
