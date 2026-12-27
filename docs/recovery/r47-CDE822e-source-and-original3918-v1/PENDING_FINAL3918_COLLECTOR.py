import ast,copy,hashlib,json,lzma,math,os,stat,struct,sys,types,traceback
from pathlib import Path
rawq=sys.stdin.buffer.read();q=json.loads(rawq);out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False);inputs={};watch={};published={}
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ph(s):return{k:str(getattr(s,k))for k in F}
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  b=f.read();assert ph(a)==ph(os.fstat(f.fileno()))==ph(p.lstat())
 assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph(a));assert str(p)not in watch or watch[str(p)]==v
 watch[str(p)]=v;inputs[str(p)]=pin(b);return b
def raw(p):
 p=Path(p);b=p.read_bytes();e=dict(path=str(p),**pin(b));assert read(e)==b;return b,e
def put(n,x):
 b=x if isinstance(x,bytes)else enc(x);p=out/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;e=dict(path=str(p),**pin(b));published[n]=e;return e
def whole(before,after):
 i=0
 while i<min(len(before),len(after))and before[i]==after[i]:i+=1
 j=0
 while j<min(len(before),len(after))-i and before[-1-j]==after[-1-j]:j+=1
 old=before[i:len(before)-j];new=after[i:len(after)-j]
 assert before[:i]+new+before[len(before)-j:]==after and after[:i]+old+after[len(after)-j:]==before
 return dict(before=pin(before),after=pin(after),whole_before=before.decode(),whole_after=after.decode(),exact_edits=[]if before==after else[dict(before_offset=i,after_offset=i,before=old.decode(),after=new.decode())])
def inverse(x):
 if "whole_before"in x:
  a=x["whole_before"].encode();b=x["whole_after"].encode()
  edits=x["exact_edits"]
 else:
  a=x["whole_before_utf8"].encode();b=x["whole_after_utf8"].encode()
  edits=[dict(before_offset=x["before_offset"],after_offset=x["after_offset"],before=x.get("removed_utf8",x.get("before_utf8")),after=x.get("inserted_utf8",x.get("after_utf8")))]if"before_offset"in x else[]
 assert pin(a)==x["before"]and pin(b)==x["after"]
 if edits:
  for reverse in(False,True):
   work=b if reverse else a
   for e in sorted(edits,key=lambda e:e["after_offset"]if reverse else e["before_offset"],reverse=True):
    i=e["after_offset"]if reverse else e["before_offset"];old=e["after"if reverse else"before"].encode();new=e["before"if reverse else"after"].encode()
    assert work[i:i+len(old)]==old;work=work[:i]+new+work[i+len(old):]
   assert work==(a if reverse else b)
 return a,b
def original_functions(raw,names,environment):
 s=raw.decode();tree=ast.parse(s);lines=s.splitlines(keepends=True);bodies=[]
 for n in tree.body:
  if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names:bodies.append("".join(lines[n.lineno-1:n.end_lineno]))
 assert len(bodies)==len(names)
 code="".join(bodies);exec(compile(code,"<byte-identical-original-functions>","exec"),environment)
 return code
def original_rows(raw,environment):
 s=raw.decode();nodes=ast.parse(s).body;lines=s.splitlines(keepends=True)
 starts=[n for n in nodes if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="rows"for t in n.targets)]
 assert len(starts)==1;start=starts[0];pos=nodes.index(start);loop=nodes[pos+1];assert isinstance(loop,ast.For)
 code="".join(lines[start.lineno-1:loop.end_lineno]);exec(compile(code,"<byte-identical-original-case-loop>","exec"),environment)
 return environment["rows"],pin(code.encode())
def moved(e,oldroot,newroot):
 r=Path(e["path"]).relative_to(oldroot);assert".."not in r.parts;return raw(Path(newroot)/r)
def ids(c):
 if isinstance(c.get("rows"),list):return[r["id"]for r in c["rows"]]
 if isinstance(c.get("cases"),list):return[r["id"]for r in c["cases"]]
 if isinstance(c.get("compared"),list):return c["compared"]
 raise AssertionError("unknown original population")
cp=put("COLLECTOR.py",sys.orig_argv[-1].encode());qp=put("REQUEST.raw.json",rawq)
try:
 rec=q["preserved_collector_v1"];assert rec["status"]["exit_code"]==1
 old_six={n:raw(Path(rec["job_dir"])/n)[0]for n in("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json")}
 assert json.loads(old_six["exit.json"])["launch_nonce"]==rec["status"]["launch_nonce"]and b"AssertionError"in old_six["stderr.log"]
 repair=put("PRESERVED_COLLECTOR_V1_AND_EXPLICIT_GROUP_KEY_REPAIR.json",dict(prior=rec,whole_six_utf8={n:b.decode()for n,b in old_six.items()},failure_utf8=raw(rec["failure_path"])[0].decode(),controller=whole(read(rec["controller"]),sys.orig_argv[-1].encode()),request=whole(read(rec["request"]),rawq),native_tests_reexecuted=False,reason="historical capture-messages42-v3 key mapped explicitly to same restored current capture bytes"))
 EH=json.loads(read(q["capture_entry"]));CH=json.loads(read(q["comparison_entry"]));RH=json.loads(read(q["current210_handoff"]));OH=json.loads(read(q["historical3918_handoff"]))
 OX=json.loads(read(OH["complete31_control_inverses"]));OG=json.loads(read(OH["full19_comparisons"]));OA=json.loads(read(OH["actual_authority"]))
 P=json.loads(read(EH["capture18"]));CMP=json.loads(read(CH["comparison12"]))
 P["capture-frac168-v2"]=RH["control_records"]["capture-frac168"];P["capture-messages42-v3"]=RH["control_records"]["capture-messages42"]
 rc=RH["comparison_preparation"];rq=json.loads(read(rc["request"]));rl=json.loads(read(rc["launch"]))
 CMP["compare-frac168-v2"]=dict(rc,controller=dict(path=str(Path(rc["request"]["path"]).parent/"CONTROLLER.py"),**pin(rq["program"].encode())),original_resources=OA["compare-frac168-v2"]["original_resources"])
 ALL=dict(P);ALL.update(CMP);assert len(P)==19 and len(CMP)==12 and set(ALL)==set(q["actual_statuses"])==set(OX)and len(ALL)==31
 I=json.loads(read(q["source_index"]));assert EH["native"]==RH["native"]==q["native"];read(q["native"])
 for kind,n in(("source82",82),("client14",14),("canonical_client14",14)):
  assert len(I[kind])==n
  for e in I[kind].values():read(e)
 read(EH["cold_authority"]);read(EH["combined_module"]);read(EH["combined_request"]);read(EH["endpoint_handoff"])
 current_api=json.loads(read(q["actual_api_records"]))
 assert set(current_api)==set(ALL)
 authority={};inverses={};rollforward={};requests={};reports={};roots={}
 for name,rec in ALL.items():
  status=q["actual_statuses"][name];assert status["output_complete"]and status["output_durable"]and status["terminal_publication_confirmed"]and not status["timed_out"]and not status["cancelled"]
  job=Path("/home/qq/.local/state/hepta-runtime-mac-worker/jobs")/status["job_id"]
  six={n:raw(job/n)[0]for n in("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json")}
  run=json.loads(six["request.json"]);ex=json.loads(six["exit.json"]);wi=json.loads(six["exit.witness.json"])
  for x in(run,ex,wi):assert x["job_id"]==status["job_id"]and x["launch_nonce"]==status["launch_nonce"]
  assert wi["exit_sha256"]==pin(six["exit.json"])["sha256"]and all(status[k]==v for k,v in ex.items())
  assert status["exit_code"]==0
  for stream in("stdout","stderr"):assert status["log_bytes"][stream]==dict(seen=len(six[stream+".log"]),stored=len(six[stream+".log"]))
  assert not six["stderr.log"]
  ar=current_api[name];assert json.loads(ar["status_json_utf8"])==status
  stdout_bytes=b"";stderr_bytes=b"";last=None
  for raw_page in ar["read_json_utf8"]:
   page=json.loads(raw_page);assert page["job_id"]==status["job_id"]
   for key,prior in(("stdout",stdout_bytes),("stderr",stderr_bytes)):
    stream=page[key];part=bytes.fromhex(stream["bytes_hex"])
    assert stream["offset"]==len(prior)and stream["text"].encode()==part and stream["next_offset"]==len(prior)+len(part)
   stdout_bytes+=bytes.fromhex(page["stdout"]["bytes_hex"]);stderr_bytes+=bytes.fromhex(page["stderr"]["bytes_hex"]);last=page
  assert last is not None and last["stdout"]["eof"]and last["stderr"]["eof"]
  assert stdout_bytes==six["stdout.log"]and stderr_bytes==six["stderr.log"]
  C=read(rec["controller"]);Q=read(rec["request"]);Lraw=read(rec["launch"]);L=json.loads(Lraw)
  assert run["args"]==L["args"]and run["args"][-1].encode()==C and six["stdin.bin"]==Q==L["stdin"].encode()
  resources=rec.get("original_resources",OA[name]["original_resources"]);assert resources==OA[name]["resources"]==OA[name]["original_resources"]
  assert all(run[k]==L.get(k)==v for k,v in resources.items())
  assert C==OX[name]["controller"]["whole_after"].encode()
  for kind in("controller","request","runtime_request"):inverse(OX[name][kind])
  inverses[name]={kind:whole(OX[name][kind]["whole_before"].encode(),new)for kind,new in(("controller",C),("request",Q),("runtime_request",six["request.json"]))}
  rollforward[name]={kind:whole(OX[name][kind]["whole_after"].encode(),new)for kind,new in(("controller",C),("request",Q),("runtime_request",six["request.json"]))}
  for e in inverses[name].values():inverse(e)
  for e in rollforward[name].values():inverse(e)
  deriv=json.loads(read(rec["inverse"]))
  for e in deriv.values():
   if isinstance(e,dict)and("whole_before"in e or"whole_before_utf8"in e):inverse(e)
  assert inverse(deriv["controller"])[1]==C and inverse(deriv["request"])[1]==Q
  lk="runtime_request_to_launch"if"runtime_request_to_launch"in deriv else"launch";assert inverse(deriv[lk])[1]==Lraw
  terminal=json.loads(six["stdout.log"].splitlines()[-1]);Rraw=read(terminal["report"]);R=json.loads(Rraw)
  requests[name]=json.loads(Q);reports[name]=R;roots[name]=Path(requests[name]["output"])
  authority[name]=dict(job_id=status["job_id"],launch_nonce=status["launch_nonce"],exit_code=status["exit_code"],original_resources=resources,actual_resources={k:run[k]for k in resources},resources_unchanged=True,actual_api_status=status,actual_api_read_json_utf8=ar["read_json_utf8"],raw_six={n:dict(path=str(job/n),**pin(b))for n,b in six.items()},whole_six_utf8={n:b.decode()for n,b in six.items()},report=terminal["report"],whole_report_utf8=Rraw.decode(),terminal=terminal,controller=rec["controller"],request=rec["request"],launch=rec["launch"],prepared_inverse=rec["inverse"])
 ap=put("ACTUAL31_RAW_SIX_AND_FULL_REPORTS.json",authority);xp=put("ORIGINAL31_TO_SAME822E_COMPLETE_CQL_INVERSES.json",inverses);rp=put("AF97_TO_SAME822E_COMPLETE_CQL_INVERSES.json",rollforward)
 print(json.dumps(dict(stage="31_actual_authorities_and_93_full_inverses",authority=ap,original_inverses=xp)),flush=True)

 groups=[];failed_cases=[];comparison_checks=[];all_current_outputs=[];whole_compare_functions={}
 for old in OG:
  group=old["group"];cap=old["capture_job"];comp=old["comparison_job"]or cap;oldCap=json.loads(OX[cap]["request"]["whole_after"]);oldCmp=json.loads(OX[comp]["request"]["whole_after"])
  Ab,Ap=moved(old["actual_report"],oldCap["output"],requests[cap]["output"]);Cb,Cp=moved(old["comparison"],oldCmp["output"],requests[comp]["output"]);A=json.loads(Ab);C=json.loads(Cb)
  oldC=json.loads(read(old["comparison"]));assert ids(C)==ids(oldC)and len(ids(C))==old["cases"]
  planraw=read(old["original_plan"]);plan=json.loads(planraw);reference_raw=read(old["reference"]);reference=json.loads(reference_raw);comparer=read(old["original_comparator"])
  for k in("original_worker","actual_worker"):read(old[k])
  if old["worker_exact_adapter_inverse"]is not None:read(old["worker_exact_adapter_inverse"])
  environment=dict(math=math,struct=struct,hashlib=hashlib,P=plan,R=reference,A=A,N=A)
  if group=="messages42":
   assert C["cases"]==C["passed"]==C["fresh_native_wire_replays"]==42 and C["owner_audits"]==168 and C["errors"]==[]
   current_native=json.loads(read(C["reports"]["native"]));current_reference=json.loads(read(C["reports"]["torch"]))
   environment.update(checks=0,max_abs=0.0)
   code=original_functions(comparer,{"need","compare"},environment)
   assert [x["id"]for x in current_native["cases"]]==[x["id"]for x in current_reference["cases"]]==C["compared"]
   for n,r in zip(current_native["cases"],current_reference["cases"]):
    environment["compare"](n["semantic"],r["semantic"],n["id"])
    assert n["cleanup_audit"]and n["lifetime"]["all_handles_revoked"]and n["transport"]["exit_code"]==0 and n["transport"]["clean_eof"]
   assert environment["checks"]==C["numerical_fields"]==5460 and environment["max_abs"]==C["maximum_absolute_difference"]==0
   check=dict(group=group,original_comparator=old["original_comparator"],whole_original_functions=pin(code.encode()),numeric_fields=5460,matched=42)
   owner=dict(owner_audits=168,fresh_native_wire_replays=42)
  elif group.startswith("hardsigmoid")or group.startswith("hardswish"):
   code=original_functions(comparer,{"compare"},environment);cm=types.SimpleNamespace(compare=environment["compare"])
   source=read(P[cap]["controller"]).decode();lines=source.splitlines(keepends=True)
   loops=[n for n in ast.walk(ast.parse(source))if isinstance(n,ast.For)and isinstance(n.target,ast.Tuple)and [getattr(e,"id",None)for e in n.target.elts]==["expected","actual"]]
   assert len(loops)==1;n=loops[0];loop="".join(lines[n.lineno-1:n.end_lineno]);loop="\n".join(line[1:]if line.startswith(" ")else line for line in loop.split("\n"))
   env=dict(cmp=cm,reference=reference,A=A,rows=[]);exec(compile(loop,"<original-hard-complete-owner-and-comparison-loop>","exec"),env)
   rows=env["rows"];assert rows==C["rows"]
   assert C["passed"]==sum(x["passed"]for x in rows)and C["owner_and_fresh_replay"]==sum(x["owner_and_fresh_replay"]for x in rows)
   assert C["numerical_fields"]==sum(x["numerical_fields"]for x in rows)and C["maximum_absolute_difference"]==max(x["maximum_absolute_difference"]for x in rows)
   bad=[(n,r,x)for n,r,x in zip(A["cases"],reference["cases"],rows)if not x["passed"]]
   assert len(bad)==q["expected_failure_groups"][group]
   for n,r,x in bad:
    assert n["status"]=="FAIL_OBSERVATION"and n["cleanup_error"]==dict(type="NativeError",message="HIA request rejected with status 9: native object obligation inconsistency")
    assert not n.get("owner")and not n.get("replay")and not n.get("audit")
    missing=roots[cap]/"actual"/n["id"]/"native/owners/index.json";assert not missing.exists()
    failed_cases.append(dict(group=group,id=n["id"],comparison=x,whole_native_observation=n,whole_reference_observation=r,missing_owner_index=str(missing),missing_owner_not_qualified=True))
   owner=dict(owner_and_fresh_replay=C["owner_and_fresh_replay"],incomplete=len(bad),missing_owner_indexes=len(bad))
   check=dict(group=group,original_comparator=old["original_comparator"],whole_original_functions=pin(code.encode()),whole_original_case_loop=pin(loop.encode()),all_rows_exact=True)
  else:
   fns={"isnan","compare"}if group=="normalization494"else{"differences"}
   code=original_functions(comparer,fns,environment);rows,loop_pin=original_rows(comparer,environment)
   expected=C["cases"]if group=="mish152"else C["rows"]
   assert rows==expected and sum(bool(r.get("passed",r.get("pass")))for r in rows)==C["passed"]
   if group=="normalization494":
    assert reports[cap]["config_cases"]==28 and reports[cap]["owner_sessions"]==reports[cap]["fresh_wire_replays"]==466
    owner={k:reports[cap][k]for k in("config_cases","owner_sessions","fresh_wire_replays","wire_frames")}
   elif group=="mish152":owner=dict(owner=reports[cap]["owner"],replay=reports[cap]["replay"]);assert owner==dict(owner=152,replay=152)
   else:owner=dict(owner=C["owner"],replay=C["replay"]);assert owner==dict(owner=old["cases"],replay=old["cases"])
   check=dict(group=group,original_comparator=old["original_comparator"],whole_original_functions=pin(code.encode()),whole_original_case_loop=loop_pin,all_rows_exact=True)
  passed=C["passed"];assert 0<=passed<=old["cases"]
  assert old["cases"]-passed==q["expected_failure_groups"].get(group,0)
  whole_compare_functions[group]=dict(comparer=old["original_comparator"],whole_original_functions_utf8=code)
  comparison_checks.append(check)
  g=copy.deepcopy(old);g.update(actual_report=Ap,comparison=Cp,whole_comparison_utf8=Cb.decode(),passed=passed,failed=old["cases"]-passed,owner_replay_summary=owner,capture_report=authority[cap]["report"],capture_authority=authority[cap]["actual_api_status"],comparison_authority=authority[comp]["actual_api_status"],source_native=q["native"],source_index=q["source_index"],actual_SOURCE=None)
  groups.append(g)
 assert len(groups)==19 and sum(g["cases"]for g in groups)==3918 and sum(g["passed"]for g in groups)==3918 and len(failed_cases)==0
 gp=put("ALL19_COMPLETE_COMPARISONS_AND_BOUNDARIES.json",groups);fp=put("CURRENT_FAILED_CASES.json",failed_cases);vc=put("ORIGINAL19_COMPARISON_RECOMPUTATION.json",dict(checks=comparison_checks,functions=whole_compare_functions,groups=19,cases=3918,matched=3918,failed=0))
 print(json.dumps(dict(stage="all_original_3918_rows_recomputed",matched=3918,failed=0,comparisons=gp,failures=fp)),flush=True)

 # Read the complete existing artifacts, including partial failed captures.
 inventory=[];seen_paths=set();root_manifest={}
 for name,root in roots.items():
  names=[]
  for p in sorted(root.rglob("*")):
   assert not p.is_symlink(),str(p)
   if p.is_file():
    b,e=raw(p);names.append(p.relative_to(root).as_posix())
    if str(p)not in seen_paths:seen_paths.add(str(p));inventory.append(dict(job=name,relative=p.relative_to(root).as_posix(),**e))
  root_manifest[name]=dict(root=str(root),members=names)
 assert all(root_manifest[n]["members"]for n in roots)
 owner_source=read(q["owner_decoder"]);D=dict(struct=struct,BASE=139264,MASK=(1<<64)-1)
 decoder_code=original_functions(owner_source,{"require","Memory","indexed_node","live_rows"},D)
 owner_indexes=[e for e in inventory if e["path"].endswith("/owners/index.json")]
 owner_records=[];owner_unique={};census_count=0;owner_bytes=0
 for e in owner_indexes:
  od=Path(e["path"]).parent;rows=json.loads(read(e));assert isinstance(rows,list)and rows
  for row in rows:
   packed,pp=raw(od/row["raw"]);ld=lzma.LZMADecompressor();b=ld.decompress(packed);assert ld.eof and not ld.unused_data
   assert len(b)==row["length"]and hashlib.sha256(b).hexdigest()==row["sha256"]
   M=D["Memory"](b);tables={str(kind):{str(token):list(v)for token,v in D["live_rows"](M,kind).items()}for kind in range(1,9)};nodes={}
   for i in range(1,M.q(8)):
    node=D["indexed_node"](M,i);assert node[38]in(0,1)
    if node[38]:nodes[str(i)]=list(node)
   for token,tr in tables["1"].items():
    node=D["indexed_node"](M,tr[6]);assert node[24]==int(token)and node[38]==node[30]==1 and tr[2:5]==list(node[27:30]);M.row(2,node[27]);M.row(3,node[28])
   cb=read(dict(path=str(od/row["census"]["path"]),bytes=row["census"]["bytes"],sha256=row["census"]["sha256"]));c=json.loads(cb)
   assert c==dict(frame=row["frame"],label=row["label"],slots=M.slots,next_node=M.q(8),live_counts=M.live_counts(),all_eight_live_tables=tables,all_live_descriptors84=nodes)
   census_count+=1;owner_bytes+=len(b);owner_unique[row["sha256"]]=len(b)
  replay=od.parent.parent/"replay/full-owner-replay.json"
  if replay.exists():
   rb,rpp=raw(replay);r=json.loads(rb)
   assert r["status"]=="PASS"and r["reads"]==r["expected_reads"]==len(rows)
   assert r["records"]==[dict(bytes=x["length"],equal=True,frame=x["frame"],sha256=x["sha256"])for x in rows]
  owner_records.append(dict(index=e,reads=len(rows),full_byte_raw_and_all_eight_tables=True,replay=raw(replay)[1]if replay.exists()else None))
 transport_records=[];wire_pairs=[];wire_frames=0
 for e in inventory:
  if not e["path"].endswith("/transport.json"):continue
  t=json.loads(read(e));td=Path(e["path"]).parent
  if "binary_before"not in t:continue
  assert t["binary_before"]==t["binary_after"]=={k:q["native"][k]for k in("bytes","sha256")}
  for n in("requests.frames.bin","responses.frames.bin","frames.jsonl"):
   assert pin(raw(td/n)[0])==t[n]
  wire_frames+=t["completed_frames"]
  if td.name=="native"and(td.parent/"replay/requests.frames.bin").exists():
   req=raw(td/"requests.frames.bin")[0];resp=raw(td/"responses.frames.bin")[0]
   other=td.parent/"replay";assert req==raw(other/"requests.frames.bin")[0]and resp==raw(other/"responses.frames.bin")[0]
   wire_pairs.append(dict(native=e,replay_directory=str(other),request=pin(req),response=pin(resp),frames=t["completed_frames"]))
  transport_records.append(dict(report=e,exit_code=t["exit_code"],attempted_frames=t["attempted_frames"],completed_frames=t["completed_frames"],clean_eof=t["clean_eof"],cleanup_errors=t.get("cleanup_errors"),error=t.get("error"),role=td.name))
 for x in failed_cases:
  assert not Path(x["missing_owner_index"]).exists()
 owners=put("COMPLETE_OWNER_AND_WIRE_READBACK.json",dict(owner_decoder=q["owner_decoder"],whole_original_decoder_functions=pin(decoder_code.encode()),complete_indexes=len(owner_indexes),complete_owner_reads=census_count,owner_bytes_all_observations=owner_bytes,unique_owner_raw_sha256=owner_unique,owner_index_records=owner_records,transport_records=transport_records,exact_native_replay_wire_pairs=wire_pairs,transport_completed_frame_sum=wire_frames,current_failed_missing_owner_indexes=len(failed_cases),historical_feeb112_preserved=True))
 invp=put("COMPLETE_CURRENT_ARTIFACT_INDEX.json",dict(files=inventory,roots=root_manifest,files_count=len(inventory),total_bytes=sum(e["bytes"]for e in inventory)))
 # Preserve complete original failed jobs and explicit physical restoration records.
 current210_authority=read(RH["actual_eight_authorities"]);restoration=read(RH["restoration_handoff"])
 history=put("PRESERVED_FAILURE_AND_RESTORATION_RECORDS.json",dict(current210= q["current210_handoff"],original_restoration210_authorities=RH["actual_eight_authorities"],whole_original_restoration210_authorities_utf8=current210_authority.decode(),restoration_handoff=RH["restoration_handoff"],whole_restoration_handoff_utf8=restoration.decode(),historical_af97_handoff=q["historical3918_handoff"],historical_failures=OH["original_failures"],whole_historical_failures_utf8=read(OH["original_failures"]).decode(),no_historical_physical_identity_rewritten=True))
 late=read(q["preserved_current_and_feeb_failures"])
 late_history=put("PRESERVED_FEEB_AND_SAME822E_PREPARATION_FAILURES.json",late)
 whole_parent=read(q["feeb_handoff"]);parent=json.loads(whole_parent)
 assert parent["native"]!=q["native"]and parent["matched"]==3806 and parent["failed"]==112
 parent_report=read(parent["report"]);parent_failures=read(parent["failed112"])
 put("PRESERVED_FEEB_3806_AND_112_BOUNDARY.json",dict(handoff=q["feeb_handoff"],whole_handoff_utf8=whole_parent.decode(),report=parent["report"],whole_report_utf8=parent_report.decode(),failures=parent["failed112"],whole_failures_utf8=parent_failures.decode(),no_cross_image_qualification=True))
 for name,rec in ALL.items():
  for key in("controller","request","launch","inverse"):read(rec[key])
 for p,v in watch.items():assert ph(Path(p).lstat())==v["physical"]
 ci=put("COMPLETE_COLLECTOR_FORWARD_INVERSE.json",whole(read(q["previous_collector"]),sys.orig_argv[-1].encode()))
 inp=put("ALL_READ_INPUTS.json",watch)
 result=put("REPORT.json",dict(status="PASS_RECORDS_ORIGINAL3918_SAME822E_COMPLETE",cases=3918,matched=3918,failed=0,groups=19,actual_jobs=31,native=q["native"],source_index=q["source_index"],counts={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")},all14limits=I["limits"],full_SOURCE=None,full3918_pass=True,no_cross_image_result_addition=True,original_resources_preserved=True,all31_original_controller_bodies_byte_equal=True,all93_complete_original_CQL_forward_inverse=True,original19_comparers_and_case_loops_preserved=True,all_actual_artifacts_read=len(inventory),all_actual_artifact_bytes=sum(x["bytes"]for x in inventory),complete_owner_reads=census_count,groups_summary=[{k:g[k]for k in("group","cases","passed","failed","owner_replay_summary","capture_job","comparison_job")}for g in groups],failed_missing_owner_count=0,all_failed_cases=fp,collector_executes_no_native_torch_compiler_or_admission=True))
 hh=put("HANDOFF.json",dict(schema="heptatorch.original3918.same822e.complete-records.v1",report=result,cases=3918,matched=3918,failed=0,groups=19,actual_jobs=31,native=q["native"],source_index=q["source_index"],full_SOURCE=None,full3918_pass=True,actual_authority=ap,complete31_control_inverses=xp,parent_af97_rollforward=rp,full19_comparisons=gp,original_comparison_recomputation=vc,current_failed_cases=fp,owner_and_wire_readback=owners,complete_current_artifacts=invp,preserved_failures_and_restoration=history,all_read_inputs=inp,controller=cp,request=qp,collector_full_inverse=ci,capture_entry=q["capture_entry"],comparison_entry=q["comparison_entry"],restored210_entry=q["current210_handoff"],parent_af97_entry=q["historical3918_handoff"],all_publication_records_lossless_required=True,collector_v1_failure_and_repair=repair,preserved_current_and_feeb_failures=late_history,parent_feeb_entry=q["feeb_handoff"],actual_api_records=q["actual_api_records"]))
 print(json.dumps(dict(handoff=hh,report=result,authority=ap,full_comparisons=gp,failed=0,matched=3918,cases=3918,artifact_files=len(inventory),artifact_bytes=sum(e["bytes"]for e in inventory)),sort_keys=True),flush=True)
except BaseException:
 put("FAILURE.json",dict(traceback=traceback.format_exc(),all_inputs=inputs));raise
