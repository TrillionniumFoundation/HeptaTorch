import ast,hashlib,json,os,resource,signal,sys,time,types
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def unique(items):
 d={}
 for k,v in items:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def whole(r):
 b=r["whole_utf8"].encode();need(pin(b)==ident(r),"whole inverse side");return b
def inverse(x,expected):
 a,b=whole(x["before"]),whole(x["after"]);need(b==expected,"exact candidate")
 v=a;positions=[]
 for e in x["edits"]:
  f,t=e["before"].encode(),e["after"].encode()
  need(v.count(f)==1 and pin(v)==e["whole_before"],"unique whole forward")
  at=v.index(f);need(at==e["offset"],"exact offset");positions.append(at)
  v=v[:at]+t+v[at+len(f):];need(pin(v)==e["whole_after"],"whole forward output")
 need(v==b,"whole forward")
 for e,at in reversed(list(zip(x["edits"],positions))):
  f,t=e["before"].encode(),e["after"].encode();need(v[at:at+len(t)]==t,"reverse span")
  v=v[:at]+f+v[at+len(t):];need(pin(v)==e["whole_before"],"whole reverse")
 need(v==a,"entire inverse")
 return dict(before=pin(a),after=pin(b),edits=len(positions))
def metadata(x,expected,key):
 a,b=whole(x["before"]),whole(x["after"]);need(b==expected,"whole metadata after")
 before,restored=parse(a),parse(b)
 for field in x[key]:
  parts=field.split("/");old,current=before,restored
  for k in parts[:-1]:old,current=old[k],current[k]
  if parts[-1]in old:current[parts[-1]]=old[parts[-1]]
  else:current.pop(parts[-1])
 need(enc(restored)==enc(before),"only declared complete metadata fields")
 return dict(before=pin(a),after=pin(b),fields=x[key])
def put(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole new file readback");return dict(path=str(p),**pin(b))
def module(name,b):
 ast.parse(b);m=types.ModuleType(name);m.__file__=name;exec(compile(b,name,"exec"),m.__dict__);return m

import base64,copy,re,stat,traceback,zlib
ROOT=Path("/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1")
DRIVER_PATH=ROOT/"SOURCE_V5_GENUINE_COLLECTOR_DRIVER.v3.py"
OUTPUT=ROOT/"source-v5-genuine-collector-actual-v3"
COLLECTOR=dict(path=str(ROOT/"COLLECT_ACTUAL_SOURCE_BINDING.ai-v5-legacy-reference-v2.py"),bytes=13152,sha256="bd0419c7b269e74f67c0ca71a07aba285fc6669ccc90b533269f1d25995b20ad")
ORIGINAL_CALLER=dict(bytes=9642,sha256="f49875a90a7b1a46ed34be134ad4c0ae13542d54962f6cde77ebd5ba85c77f55")
ORIGINAL_EXECUTOR=dict(bytes=31382,sha256="2b99d41c03feafd0585cc2bccdefce2c895d3ae31ca575d495b5c2d7d20f10b1")
ORIGINAL_COLLECTOR=dict(bytes=13152,sha256="ca73055befebc5fd744dda92751cadab838c543acb6b50bc4b973f24807603d0")
CLASSIFICATION_CONTROLS=dict(bytes=12966,sha256="f1b232995ba4b1db480f333020ca7af667f754d3f43a29acabb78010a4f56097")
CLASSIFICATION_REPORT={"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/original32-legacy-reference-controls-actual-v3/REPORT.json","bytes":5664,"sha256":"2a4c94aa47e23b06e36ce37a34c6355bd471b11f156e580f8aaad69b2bca8edc"}
ORIGINAL_ARCHIVE_RESULT=dict(bytes=86548,sha256="c100015b431bb31df0d7a7c8e49a1ef8ca830685f582a46f8fd2db731ea11f60")
GUARD_IDENTITY=dict(bytes=2346,sha256="54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9")
BUDGET=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=536870912)
EXPECTED_SOURCE_STATUS="PASS_ACTUAL_CURRENT47_PAGE_CURSOR_COMPLETE_SOURCE_AND_ORIGINAL_POPULATIONS"
READS={}
READ_CALLS=0
ORDERED_READS=[]
COLLECT_CALLS=0
FORBIDDEN_CALLS=[]
def validate_request(q):
 need(type(q)is dict and set(q)=={"schema","ready","driver","collection_request","helper_custody","whole_inverse","guard","classification_report","output","resource"},"closed genuine collector caller request")
 need(q["schema"]=="r47.source-v5.genuine-collector-caller.v3"and q["ready"]is True,"actual successful SOURCE input binding required before any read")
 need(q["resource"]==BUDGET,"fixed finite read-only collection budget")
 for name in("driver","collection_request","helper_custody","whole_inverse","guard","classification_report"):
  r=q[name];need(type(r)is dict and set(r)=={"path","bytes","sha256"}and type(r["path"])is str and type(r["bytes"])is int and r["bytes"]>=0 and type(r["sha256"])is str and re.fullmatch("[0-9a-f]{64}",r["sha256"])is not None,"whole collector caller input row")
 need(q["driver"]["path"]==str(DRIVER_PATH),"exact installed collector caller")
 need(q["output"]==str(OUTPUT),"one isolated fresh actual collection output")
 need(q["classification_report"]==CLASSIFICATION_REPORT,"one actual original method-control report")
 return OUTPUT

def stable_read(r):
 global READ_CALLS
 need(type(r)is dict and all(k in r for k in("path","bytes","sha256")),"full source input")
 p=Path(r["path"]);need(p.is_absolute()and str(p)==r["path"]and ".."not in p.parts and type(r["bytes"])is int and r["bytes"]>=0,"absolute regular input")
 parent=os.open("/",os.O_RDONLY|os.O_DIRECTORY)
 try:
  for part in p.parts[1:-1]:
   child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=parent);os.close(parent);parent=child
  fd=os.open(p.name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=parent)
  try:
   before=os.fstat(fd);need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and before.st_size==r["bytes"],"whole ordinary pinned input")
   with os.fdopen(fd,"rb",closefd=False)as f:b=f.read(r["bytes"]+1)
   after=os.fstat(fd);named=os.stat(p.name,dir_fd=parent,follow_symlinks=False)
   stamp=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink,s.st_mode,s.st_uid,s.st_gid)
   need(stamp(before)==stamp(after)==stamp(named)and pin(b)==ident(r),"whole stable input bytes and directory entry")
  finally:os.close(fd)
 finally:os.close(parent)
 prior=READS.get(r["path"]);rr=dict(path=r["path"],**pin(b))
 need(prior is None or prior["row"]==rr,"one immutable identity per physical input")
 READS[r["path"]]=dict(row=rr,calls=1 if prior is None else prior["calls"]+1);READ_CALLS+=1
 return b
def tracked_read(r):
 b=stable_read(r)
 ORDERED_READS.append(dict(ordinal=len(ORDERED_READS)+1,requested=parse(enc(r)),complete_result=pin(b)))
 return b
def alarm_handler(_signum,_frame):raise TimeoutError("genuine collector finite caller wall budget")
def load_collector(raw):
 ast.parse(raw);m=types.ModuleType("_r47_source_v5_fixed_collector");m.__file__=COLLECTOR["path"]
 sys.modules[m.__name__]=m;exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
def verify_helper_custody(custody,driver_raw,collector_raw,guard_raw,inverse_raw):
 need(custody["schema"]=="r47.source-v5.genuine-collector-original-helper-custody.v3","whole helper custody schema")
 caller=whole(custody["original_caller"]);executor=whole(custody["original_executor"])
 need(pin(caller)==ORIGINAL_CALLER and pin(executor)==ORIGINAL_EXECUTOR,"complete fixed original caller and executor bytes")
 original_collector=whole(custody["original_collector"])
 need(pin(original_collector)==ORIGINAL_COLLECTOR and whole(custody["fixed_collector"])==collector_raw
      and pin(collector_raw)==ident(COLLECTOR),"complete original and fixed collector files")
 collector_inverse=inverse(custody["collector_binding_inverse"],collector_raw)
 need(collector_inverse["before"]==ORIGINAL_COLLECTOR and collector_inverse["edits"]==1,
      "one complete fixed binder identity change")
 marker=b"def collect(read,q):"
 need(original_collector.count(marker)==collector_raw.count(marker)==1
      and original_collector[original_collector.index(marker):]==collector_raw[collector_raw.index(marker):],
      "entire original collect function bytes unchanged")
 for item in custody["complete_helper_spans"]:
  origin=caller if item["origin"]=="caller"else executor
  text=item["whole_utf8"].encode()
  need(origin.count(text)==1 and pin(text)==ident(item)and origin.index(text)==item["offset"],"exact original complete helper span")
  if item["destination"]=="driver":need(driver_raw.count(text)==1,"complete caller helper unchanged")
  else:need(item["destination"]=="guard"and guard_raw.count(text)==1,"complete original guard helper unchanged")
 need(len(custody["complete_helper_spans"])==4 and pin(guard_raw)==GUARD_IDENTITY,"all four whole helper spans and exact standalone guard")
 result=inverse(parse(inverse_raw),driver_raw)
 need(result["before"]==ORIGINAL_CALLER,"entire driver inverse returns actual nine-field original caller")
 return result
def monitor(frame,event,arg):
 global COLLECT_CALLS
 if event!="call":return
 name=frame.f_code.co_name;owner=frame.f_globals.get("__name__")
 if owner=="_r47_source_v5_fixed_collector"and name=="collect":COLLECT_CALLS+=1
 if owner=="_complete_source_binding_row_collection"and name in("verify","source","machine"):
  FORBIDDEN_CALLS.append(dict(module=owner,function=name));raise RuntimeError("collector must not execute complete binding")
def request_transition(before,contract):
 need(before==dict(schema="r47.page-cursor.complete-source-original65-binding.v1",ready=False,source_contract=None),"complete original unbound request")
 after=copy.deepcopy(before);after["ready"]=True;after["source_contract"]=contract
 restored=copy.deepcopy(after);restored["ready"]=before["ready"];restored["source_contract"]=before["source_contract"]
 need(enc(restored)==enc(before),"complete ready-request inverse has exactly two fields")
 return after,dict(schema="r47.source-v5.genuine-collector-request-complete-inverse.v1",before=dict(**pin(enc(before)),whole_utf8=enc(before).decode()),after=dict(**pin(enc(after)),whole_utf8=enc(after).decode()),fields=["ready","source_contract"],whole_forward_equal=True,whole_reverse_equal=True)

def complete_zlib(raw):
 packed=zlib.compress(raw,1);d=zlib.decompressobj();restored=d.decompress(packed,len(raw)+1)
 need(restored==raw and d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b"","complete result compression inverse")
 return packed

def main():
 started=time.monotonic();cpu=time.process_time()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated caller flags")
 raw=sys.stdin.buffer.read(65537);need(len(raw)<=65536,"bounded complete caller request")
 q=parse(raw);out=validate_request(q)
 need(Path(__file__)==Path(q["driver"]["path"]),"actual caller path")
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));signal.signal(signal.SIGALRM,alarm_handler);signal.alarm(30)
 need(ROOT.is_dir()and all(not p.is_symlink()for p in(ROOT,*ROOT.parents))and not out.exists(),"ordinary root and fresh result directory")
 driver_raw=tracked_read(q["driver"]);collector_raw=tracked_read(COLLECTOR)
 collection_raw=tracked_read(q["collection_request"]);collection=parse(collection_raw)
 custody_raw=tracked_read(q["helper_custody"]);inverse_raw=tracked_read(q["whole_inverse"]);guard_raw=tracked_read(q["guard"])
 classification_raw=tracked_read(q["classification_report"]);classification=parse(classification_raw)
 classification_packed=tracked_read(classification["proof"]["compressed"])
 d=zlib.decompressobj();classification_proof_raw=d.decompress(classification_packed,classification["proof"]["decoded"]["bytes"]+1)
 need(pin(classification_proof_raw)==classification["proof"]["decoded"]and d.eof
      and not d.unused_data and not d.unconsumed_tail and d.flush()==b"","entire original classification proof zlib inverse")
 classification_proof=parse(classification_proof_raw)
 custody=verify_helper_custody(parse(custody_raw),driver_raw,collector_raw,guard_raw,inverse_raw)
 C=load_collector(collector_raw);G=module("_r47_original_no_effects_guard",guard_raw)
 need(callable(C.collect)and callable(G.NoEffects),"original actual collector and complete guard")
 archive_controls=classification_proof["original_archive_method_controls"]
 legacy_controls=classification_proof["complete_legacy_method_controls"]
 need(classification["status"]=="PASS_COMPLETE_LEGACY_REFERENCE_CONTROLS_ONLY"
      and archive_controls["status"]=="PASS_FIXED_ARCHIVE_REFERENCE_METHOD_CONTROLS_ONLY"
      and classification["original_archive_positive"]==archive_controls["positive_count"]==len(archive_controls["positive"])==5
      and classification["original_archive_negative"]==archive_controls["negative_count"]==len(archive_controls["negative"])==36
      and pin(enc(archive_controls))==ORIGINAL_ARCHIVE_RESULT,
      "complete original five-plus36 method result remains byte-identical")
 need(legacy_controls["status"]=="PASS_COMPLETE_LEGACY_REFERENCE_METHOD_CONTROLS_ONLY"
      and classification["legacy_positive"]==legacy_controls["positive_count"]==len(legacy_controls["positive"])==13
      and classification["legacy_negative"]==legacy_controls["negative_count"]==len(legacy_controls["negative"])==113,
      "all thirteen positive and113 negative current legacy controls")
 need(classification["original_files"]==len(classification_proof["complete_population"])==445
      and classification["original_JSON_documents"]==len(classification_proof["all275_documents"])==275
      and classification["original_relative_row_count"]==len(classification_proof["original_relative_rows"])==371
      and classification["all_original445_final_reads"]is classification_proof["all_original445_final_reads"]is True
      and classification["classification_kinds"]==dict(ordinary_absolute_references=270,
       fixed_legacy_rooted_metadata=4,fixed_archive_rooted_pending_metadata=1),
      "entire actual445/275/371 original document application and final reads")
 need(ident(classification["fixed"]["binder"])==ident(collection["binding"])==C.BINDING
      and ident(classification["fixed"]["controls"])==CLASSIFICATION_CONTROLS
      and classification["resource"]==BUDGET,"same complete corrected binder and original actual control budget")
 for key in("SOURCE_executed","complete_binding_executed","original32_executed","models_executed","compiler_or_native_executed"):
  need(classification[key]is False,"method controls do not replace complete verification")
 for result_part in(archive_controls,legacy_controls):
  need(result_part["collector_executed"]is False and result_part["binder_verify_executed"]is False
       and result_part["full_SOURCE_admission"]is None,"no collector or complete binding qualification from method fixtures")
 out.mkdir(mode=0o700)
 fixed={}
 for name,content in(("DRIVER.py",driver_raw),("COLLECTOR.py",collector_raw),("CALLER_REQUEST.json",raw),("COLLECTION_REQUEST.json",collection_raw),("COMPLETE_HELPER_CUSTODY.json",custody_raw),("DRIVER_WHOLE_INVERSE.json",inverse_raw),("ORIGINAL_NO_EFFECTS.py",guard_raw),("REFERENCE_CONTROLS_REPORT.json",classification_raw),("REFERENCE_CONTROLS_PROOF.json.zlib",classification_packed)):
  fixed[name]=put(out/name,content)
 result=None;guard=G.NoEffects();profile_before=sys.getprofile()
 try:
  with guard:
   sys.setprofile(monitor)
   try:
    result=C.collect(tracked_read,collection)
    need(COLLECT_CALLS==1 and not FORBIDDEN_CALLS,"one original collection invocation and no full binder execution")
    need(type(result)is dict and set(result)=={"source_contract","source_contract_raw","source_contract_identity","request_without_published_contract","fact"},"complete original five-field return")
    need(type(result["source_contract_raw"])is bytes and parse(result["source_contract_raw"])==result["source_contract"]
         and enc(result["source_contract"])==result["source_contract_raw"]
         and pin(result["source_contract_raw"])==result["source_contract_identity"],"entire original source contract raw bytes and object agree")
    fact=result["fact"]
    need(fact["schema"]=="r47.page-cursor.genuine-source-binding-row-collection-fact.v1"
         and fact["status"]=="READY_FOR_FULL_SOURCE_AND_ORIGINAL65_READONLY_VERIFICATION"
         and fact["exact_source_contract_bytes"]==result["source_contract_identity"]
         and fact["source_contract_ready_for_verification"]is True,"whole original collection fact")
    for name in("complete_binding_executed","current_static_reconstruction_executed","machine_reconstruction_executed","complete_AI_readback_recomputed_by_collector","model_entity_relations_recomputed_by_collector","semantic_models_executed","compiler_executed","native_executed","bytes_written","additional_process_started"):
     need(fact[name]is False,"collection retains its read-only scope")
    need(fact["full_SOURCE_admission"]is None and fact["full3043_qualification"]is None,"collection does not promote qualification")
    need(fact["actual_SOURCE_authority"]["original_task_passed"]is True and fact["actual_SOURCE_authority"]["actual_exit_code"]==0
         and fact["complete_read_count"]==len(fact["complete_read_rows"]),"genuine complete authority and read population")
    final_rows=[READS[p]["row"]for p in sorted(READS)]
    for row in final_rows:tracked_read(row)
   finally:sys.setprofile(profile_before)
  need(not guard.events and guard.stdout.getvalue()==guard.stderr.getvalue()=="","no side effects or unbound collector output")
  need(sys.getprofile()is profile_before and not guard.active,"profile and original guard restored")
  for name,function in guard.saved_os.items():need(getattr(os,name)is function,"original OS callable restored")
  complete=dict(schema="r47.source-v5.complete-original-collector-return.v1",original_keys=list(result),original_return=dict(result),bytes_field_encoding={"source_contract_raw":"strict base64 plus full bytes/SHA256"})
  encoded=dict(**pin(result["source_contract_raw"]),data_base64=base64.b64encode(result["source_contract_raw"]).decode())
  need(base64.b64decode(encoded["data_base64"],validate=True)==result["source_contract_raw"],"complete bytes-field representation inverse")
  complete["original_return"]["source_contract_raw"]=encoded
  complete_raw=enc(complete);compressed=complete_zlib(complete_raw)
  artifacts={}
  artifacts["SOURCE_CONTRACT.json"]=put(out/"SOURCE_CONTRACT.json",result["source_contract_raw"])
  artifacts["COLLECTION_FACT.json"]=put(out/"COLLECTION_FACT.json",enc(result["fact"]))
  artifacts["COMPLETE_RESULT.json.zlib"]=dict(compressed=put(out/"COMPLETE_RESULT.json.zlib",compressed),decoded=pin(complete_raw))
  artifacts["COLLECTOR.stdout.log"]=put(out/"COLLECTOR.stdout.log",guard.stdout.getvalue().encode())
  artifacts["COLLECTOR.stderr.log"]=put(out/"COLLECTOR.stderr.log",guard.stderr.getvalue().encode())
  ledger=dict(schema="r47.source-v5.genuine-collector-complete-readback.v1",read_calls=READ_CALLS,rows=[READS[p]for p in sorted(READS)],ordered_calls=ORDERED_READS,final_all_inputs_reread=final_rows,all_inputs_unchanged=True,original_stable_reader_nine_fields_and_directory_entry=True)
  artifacts["COMPLETE_INPUT_READBACK.json"]=put(out/"COMPLETE_INPUT_READBACK.json",enc(ledger))
  bound,transition=request_transition(result["request_without_published_contract"],artifacts["SOURCE_CONTRACT.json"])
  artifacts["BINDING_REQUEST_WHOLE_INVERSE.json"]=put(out/"BINDING_REQUEST_WHOLE_INVERSE.json",enc(transition))
  artifacts["BINDING_REQUEST_READY.json"]=put(out/"BINDING_REQUEST_READY.json",enc(bound))
  report=dict(schema="r47.source-v5.genuine-collector-caller-actual.v3",status="PASS_GENUINE_SOURCE_ROWS_COLLECTED_FOR_FULL_READONLY_BINDING",
   original_collector=ORIGINAL_COLLECTOR,fixed_collector=COLLECTOR,entire_original_collect_function_bytes_unchanged=True,collector_binder_identity_edits=1,original_collect_invocations=COLLECT_CALLS,
   actual_method_controls=dict(report=q["classification_report"],proof=classification["proof"],original_positive_count=5,original_negative_count=36,legacy_positive_count=13,legacy_negative_count=113,original_files=445,original_JSON_documents=275),
   entire_original_return_saved=True,source_contract=artifacts["SOURCE_CONTRACT.json"],binding_request=artifacts["BINDING_REQUEST_READY.json"],
   fixed_artifacts=fixed,artifacts=artifacts,whole_driver_inverse=custody,original_guard_events=guard.events,
   complete_original_fact=result["fact"],complete_read_count=len(READS),read_calls=READ_CALLS,all_inputs_finally_reread=True,
   resource=BUDGET,cpu_limit=list(resource.getrlimit(resource.RLIMIT_CPU)),elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
   actual_SOURCE_qualification_recomputed=False,complete_binding_executed=False,original32_executed=False,
   SOURCE_started=False,original65_started=False,compiler_or_native_started=False,
   full_SOURCE_admission=None,full3043_qualification=None,full_PyTorch_qualification=None)
  rr=put(out/"REPORT.json",enc(report))
  handoff=dict(schema="r47.source-v5.genuine-collector-caller-handoff.v3",status=report["status"],report=rr,source_contract=report["source_contract"],binding_request=report["binding_request"],fact=artifacts["COLLECTION_FACT.json"],full_SOURCE_admission=None,full3043_qualification=None)
  hh=put(out/"HANDOFF.json",enc(handoff));signal.alarm(0)
  print(json.dumps(dict(status=report["status"],report=rr,handoff=hh,source_contract=report["source_contract"],binding_request=report["binding_request"]),sort_keys=True),flush=True)
  return 0
 except BaseException as error:
  signal.alarm(0);sys.setprofile(profile_before)
  failure=dict(schema="r47.source-v5.genuine-collector-caller-failure.v3",status="FAIL_GENUINE_SOURCE_COLLECTION",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exception(type(error),error,error.__traceback__),
   fixed_artifacts=fixed,resource=BUDGET,original_collect_invocations=COLLECT_CALLS,forbidden_calls=FORBIDDEN_CALLS,
   original_guard_events=guard.events,collector_stdout=getattr(guard,"stdout",None).getvalue()if hasattr(guard,"stdout")else None,collector_stderr=getattr(guard,"stderr",None).getvalue()if hasattr(guard,"stderr")else None,
   elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
   read_calls=READ_CALLS,complete_input_rows=[READS[p]for p in sorted(READS)],ordered_read_calls=ORDERED_READS,
   ready_contract_returned=False,complete_binding_executed=False,full_SOURCE_admission=None,full3043_qualification=None)
  rr=put(out/"FAILURE.json",enc(failure));print(json.dumps(dict(status=failure["status"],report=rr),sort_keys=True),flush=True)
  return 2
if __name__=="__main__":raise SystemExit(main())
