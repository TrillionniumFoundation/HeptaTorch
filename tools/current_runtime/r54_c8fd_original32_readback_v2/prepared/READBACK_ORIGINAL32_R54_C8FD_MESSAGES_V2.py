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

import re,stat,traceback,zlib,base64
ROOT=Path("/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1")
READS={}
READ_CALLS=0
BUDGET=dict(cpu_seconds=60,alarm_seconds=90,timeout_seconds=95,memory_max_bytes=1073741824)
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
def archive(out,inputs):
 data=b"";members=[]
 for name,raw in inputs:
  members.append(dict(name=name,offset=len(data),**pin(raw)));data+=raw
 packed=zlib.compress(data,9);d=zlib.decompressobj();restored=d.decompress(packed,len(data)+1)
 need(restored==data and d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b"","complete original-byte archive inverse")
 compressed=put(out/"ORIGINAL32_ALL32.exact.bin.zlib",packed);pages=[]
 for i,at in enumerate(range(0,len(packed),48000)):
  part=packed[at:at+48000];text=base64.b64encode(part)
  need(base64.b64decode(text,validate=True)==part,"complete archive page inverse")
  pages.append(dict(ordinal=i,offset=at,source_slice=pin(part),file=put(out/("part-%04d.base64.txt"%i),text)))
 idx=dict(schema="r47.original32.complete-all32-actual-exact-archive.v1",decoded=pin(data),compressed=compressed,members=members,parts=pages,original_raw_integer_lexemes_preserved=True,whole_original_bytes_recovered=True,full_SOURCE_admission=None)
 return put(out/"ARCHIVE_INDEX.json",enc(idx))
def decode_exact(packed,expected):
 need(pin(packed)==ident(expected["compressed"]),"whole compressed actual identity")
 d=zlib.decompressobj();raw=d.decompress(packed,expected["decoded"]["bytes"]+1)
 need(pin(raw)==expected["decoded"]and d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b"","whole decoded actual identity")
 return raw
def alarm_handler(_signum,_frame):raise TimeoutError("original32 artifact readback finite wall budget")
TOKEN=re.compile(rb'["{}\[\]]')
DELIMITERS=re.compile(rb'[,}\]]')
WS=b" \t\r\n"
def skip_ws(b,p,end):
 while p<end and b[p]in WS:p+=1
 return p
def string_end(b,p,end):
 need(p<end and b[p]==34,"JSON string starts with quote")
 p+=1
 while True:
  j=b.find(b'"',p,end);need(j>=0,"complete JSON string")
  k=j-1
  while k>=p and b[k]==92:k-=1
  if (j-1-k)%2==0:return j+1
  p=j+1
def value_end(b,p,end):
 need(p<end,"complete JSON value")
 c=b[p]
 if c==34:return string_end(b,p,end)
 if c in(123,91):
  stack=[125 if c==123 else 93];i=p+1
  while stack:
   m=TOKEN.search(b,i,end);need(m is not None,"complete JSON containers")
   i=m.start();c=b[i]
   if c==34:i=string_end(b,i,end);continue
   if c in(123,91):stack.append(125 if c==123 else 93)
   else:need(c==stack.pop(),"matching complete JSON delimiters")
   i+=1
  return i
 m=DELIMITERS.search(b,p,end);return end if m is None else m.start()
def object_spans(b):
 end=len(b);p=skip_ws(b,0,end);need(p<end and b[p]==123,"complete top-level JSON object");p=skip_ws(b,p+1,end);seen=set()
 if p<end and b[p]==125:need(skip_ws(b,p+1,end)==end,"object EOF");return
 while True:
  k=string_end(b,p,end);name=parse(b[p:k]);need(type(name)is str and name not in seen,"unique top-level JSON key");seen.add(name)
  p=skip_ws(b,k,end);need(p<end and b[p]==58,"JSON member colon");p=skip_ws(b,p+1,end)
  stop=value_end(b,p,end);yield name,p,stop
  p=skip_ws(b,stop,end);need(p<end,"JSON member terminator")
  if b[p]==125:need(skip_ws(b,p+1,end)==end,"whole top-level JSON EOF");return
  need(b[p]==44,"JSON member comma");p=skip_ws(b,p+1,end)
def array_spans(b,start,end):
 p=skip_ws(b,start,end);need(p<end and b[p]==91,"complete JSON array");p=skip_ws(b,p+1,end)
 if p<end and b[p]==93:need(skip_ws(b,p+1,end)==end,"array EOF");return
 while True:
  stop=value_end(b,p,end);yield p,stop
  p=skip_ws(b,stop,end);need(p<end,"array element terminator")
  if b[p]==93:need(skip_ws(b,p+1,end)==end,"complete array EOF");return
  need(b[p]==44,"JSON array comma");p=skip_ws(b,p+1,end);need(p<end and b[p]!=93,"no trailing array comma")
def parser_controls():
 positives=[b'{}',b'{"a":0}',b'{"a":[1,{"x":"quote\\" and \\\\ slash"}],"b":null}',b'{"x":true,"v":-1.25e3,"w":false}',enc({"unicode":"\u03bb\u6d4b\u8bd5","nested":[{},[],[1,2]]}),b'{"empty":[],"s":"brackets [{}] and quote\\\""}']
 for raw in positives:
  spans=list(object_spans(raw));got={k:parse(raw[a:z])for k,a,z in spans};need(got==parse(raw),"complete member parser equals strict JSON")
  for k,a,z in spans:
   if raw[a]==91:need([parse(raw[i:j])for i,j in array_spans(raw,a,z)]==got[k],"complete array partition equals strict JSON")
 negatives=[b'{"a":1,"a":2}',b'{"a":1,}',b'{"a":[1,]}',b'{"a":"unterminated}',b'{"a":[1,2}',b'{"a" 1}',b'{"a":1}trailing',b'{"a":01}',b'{"a":nul}',b'{"a":[,1]}']
 for raw in negatives:
  try:
   for k,a,z in object_spans(raw):
    if raw[a]==91:
     for i,j in array_spans(raw,a,z):parse(raw[i:j])
    else:parse(raw[a:z])
  except (ValueError,AssertionError,IndexError):pass
  else:raise AssertionError("malformed JSON member parser accepted "+repr(raw))
 return dict(positive=len(positives),negative=len(negatives),strict_unique_JSON_parser_preserved=True)

def verify_mutation(entry,control):
 need(set(entry)=={"id","proof"}and entry["id"]==control["original_control"]["id"],"whole ordered mutation identity")
 p=entry["proof"];need(set(p)=={"compressed","decoded","encoding","data_base64"}and p["encoding"]=="base64+zlib","whole exact mutation envelope")
 need(type(p["decoded"]["bytes"])is int and 0<=p["decoded"]["bytes"]<=134217728,"bounded complete individual mutation")
 packed=base64.b64decode(p["data_base64"],validate=True);raw=decode_exact(packed,p)
 doc=parse(raw);need(set(doc)=={"schema","whole_file_changes","byte_fault","only_injected_bytes_changed","physical_files_modified"}and doc["schema"]=="r47.original32.complete-mutation-inverse.v1"and doc["only_injected_bytes_changed"]is True and doc["physical_files_modified"]is False,"whole original mutation custody")
 need(len(doc["whole_file_changes"])==control["whole_changed_files"],"complete changed-file population")
 changes=[];seen=set()
 for row in doc["whole_file_changes"]:
  need(set(row)=={"before","after","before_base64","after_base64"},"whole exact mutation file")
  before=base64.b64decode(row["before_base64"],validate=True);after=base64.b64decode(row["after_base64"],validate=True)
  need(pin(before)==ident(row["before"])and pin(after)==ident(row["after"]),"complete mutation before and after bytes")
  need(row["before"]["path"]not in seen and(before!=after or row["before"]["path"]!=row["after"]["path"]),"unique actual changed original file")
  seen.add(row["before"]["path"]);changes.append(dict(before=row["before"],after=row["after"],all_complete_bytes_checked=True))
  del before,after
 fault=doc["byte_fault"];fault_record=None
 if fault is not None:
  need(set(fault)=={"actual_input","before_base64","after_base64","after","phase","events","fixed_authority_not_rewritten"}and fault["fixed_authority_not_rewritten"]is True,"whole original byte-fault custody")
  before=base64.b64decode(fault["before_base64"],validate=True);need(pin(before)==ident(fault["actual_input"]),"whole byte-fault original")
  if fault["after"]is None:need(fault["after_base64"]is None,"exact missing-file fault")
  else:
   after=base64.b64decode(fault["after_base64"],validate=True);need(pin(after)==ident(fault["after"]),"whole injected byte-fault bytes");del after
  need(fault["events"]==control["controlled_byte_fault_events"]and fault["events"],"complete actual byte-fault events")
  if entry["id"]in(25,31):need(all(e["prior_reads"]>0 for e in fault["events"]),"late fault follows actual earlier whole read")
  if entry["id"]==30:need(all(e["all64_machine_recomputed"]is True for e in fault["events"]),"all64 actual machine recomputation before stack fault")
  fault_record={k:v for k,v in fault.items()if k not in("before_base64","after_base64")};del before
 else:need(not control["controlled_byte_fault_events"],"no undeclared byte-fault events")
 summary=dict(id=entry["id"],compressed=pin(packed),decoded=pin(raw),complete_decoded_JSON=True,whole_file_changes=changes,byte_fault=fault_record)
 need(control["complete_mutation_proof"]=={k:p[k]for k in("compressed","decoded","encoding")},"actual control and complete proof identity")
 return summary
STAGES={
 1:(("source",),("only an actually bound current SOURCE request",)),
 2:(("require_actual_source",),("actual complete current SOURCE contract required",)),
 3:(("verify",),("actual receipt resources",)),
 4:(("require_actual_source",),("complete original SOURCE resource and process contract",)),
 5:(("verify",),("observation binds full request",)),
 6:(("verify",),("complete actual supervisor launch",)),
 7:(("verify",),("exact declared/actual","exact local task kind","exact source script execution","actual receipt resources")),
 8:(("source",),("actual observed SOURCE stdout binds",)),
 9:(("source",),("all actual SOURCE phase records",)),
 10:(("require_actual_source",),("whole original authority and exact current executed scripts",)),
 11:(("closure",),("entire required actually executed control",)),
 12:(("complete",),("entire pinned read",)),
 13:(("source",),("entire current parent report/handoff/local-index chain","whole actual current qualified local index")),
 14:(("source",),("exact current canonical/origin/native domain",)),
 15:(("complete",),("entire pinned read",)),
 16:(("verify_current_construction",),("complete current static counts",)),
 17:(("source",),("every original initial role",)),
 18:(("verify_core_collection",),("every actual current collection call and argument",)),
 19:(("source",),("all original587 complete final roles",)),
 20:(("verify_extra_reads",),("all complete added current inputs",)),
 21:(("verify_core_collection",),("exact original shared SOURCE cgroup",)),
 22:(("verify_query_collection",),("all actual models share one original SOURCE budget",)),
 23:(("_complete_original",),("complete current full-Core predicate all_original_population_results_compared",)),
 24:(("source",),("entire actual outer read/relationship verification",)),
 25:(("readonly_put",),("entire pinned read","entire reconstructed static artifact bytes")),
 26:(("readonly_put",),("one existing declared static artifact; no new write",)),
 27:(("verify_current_construction",),("entire current source-construction domain",)),
 28:(("verify",),("whole fixed original65 machine domain",)),
 29:(("replay_complete_machine",),("controlled absence of actual frozen input",)),
 30:(("verify_machine_only",),("entire pinned read","whole current read")),
 31:(("final",),("entire pinned read",)),
 32:(("source",),("SOURCE-only actual gate",))
}

CURRENT_MESSAGE_SOURCE={"runner":{"bytes":82004,"sha256":"e653ba5e24de565104fa25fb1484915aa4e3ff14796d73ae0b1037b835b2e436"},"exact_messages":{"16":["all complete current static populations"],"27":["complete actual current4470 construction and130plus14 original-baseline relation"]}}
def current_message_matches(control,source):
 need(source==CURRENT_MESSAGE_SOURCE,"exact complete current message source")
 number=control["original_control"]["id"]
 need(type(number)is int and number in STAGES,"only original32 message population")
 need(control["expected_stage"]==list(STAGES[number][0])and control["expected_message_fragments"]==list(STAGES[number][1]),"complete original stage and message fields unchanged")
 message=control["actual_rejection"]["message"]
 need(type(message)is str,"complete actual refusal message")
 if number in(16,27):return message==source["exact_messages"][str(number)][0]
 return any(t in message for t in control["expected_message_fragments"])
def current_message_diagnostic(controls,source):
 need(source==CURRENT_MESSAGE_SOURCE,"exact complete current message source")
 rows=[];old_mismatches=[]
 for control in controls:
  number=control["original_control"]["id"]
  old=any(t in control["actual_rejection"]["message"]for t in control["expected_message_fragments"])
  if not old:old_mismatches.append(number)
  rows.append(dict(id=number,original_expected_stage=control["expected_stage"],original_expected_message_fragments=control["expected_message_fragments"],actual_rejection=control["actual_rejection"],old_archive_message_match=old,current_exact_message=source["exact_messages"].get(str(number))))
 need([x["id"]for x in rows]==list(range(1,33)),"complete actual32 message diagnostic")
 return dict(schema="r54.c8fd.original32.actual-message-source-diagnostic.v1",status="COMPLETE_ACTUAL_MESSAGE_RECORDS_ONLY_FULL_READBACK_PENDING",source=source,actual_count=32,old_message_check_mismatches=old_mismatches,old_first_failure_id=old_mismatches[0]if old_mismatches else None,complete_actual_message_records=rows,actual_records_rewritten=False,models_or_original32_reexecuted=False)

def current_message_regressions(controls,source):
 before=enc(dict(controls=controls,source=source));rows=[]
 for control in controls:need(current_message_matches(control,source),"complete actual current refusal message")
 def reject(control,other_source,label,field,old_value,new_value,expected_guard=None):
  rejected=None
  try:accepted=current_message_matches(control,other_source)
  except ValueError as error:
   need(expected_guard is not None and str(error)==expected_guard,"exact message-control typed guard")
   rejected=dict(type=type(error).__name__,message=str(error))
  else:
   need(expected_guard is None and accepted is False,"message mutation must be rejected by the exact predicate")
   rejected=dict(type="predicate_false",message="exact current or unchanged original message did not match")
  rows.append(dict(id=control["original_control"]["id"],case=label,field=field,before_value=old_value,after_value=new_value,rejection=rejected))
 for control in controls:
  number=control["original_control"]["id"];old=control["actual_rejection"]["message"]
  if number in(16,27):
   exact=source["exact_messages"][str(number)][0];other=source["exact_messages"][str(27 if number==16 else 16)][0]
   changes=[("old_plan_fragment_is_not_current_exact",control["expected_message_fragments"][0]),("other_control_current_message",other),("extra_prefix","prefix "+exact),("extra_suffix",exact+" suffix")]
  else:changes=[("unrelated_message_in_original30","__unrelated_archival_refusal__")]
  for label,new in changes:
   mutant={**control,"actual_rejection":{**control["actual_rejection"],"message":new}}
   reject(mutant,source,label,"actual_rejection/message",old,new)
  if number in(16,27):
   new=[source["exact_messages"][str(number)][0]];mutant={**control,"expected_message_fragments":new}
   reject(mutant,source,"original_stage_message_field_cannot_be_rewritten","expected_message_fragments",control["expected_message_fragments"],new,"complete original stage and message fields unchanged")
 template=controls[15]
 for field,value in(("runner/bytes",82005),("runner/sha256","0"*64),("exact_messages/16",["different-current-message"]),("exact_messages/17",["invented-control"])):
  other=parse(enc(source));parent,key=field.split("/");old=other[parent].get(key);other[parent][key]=value
  reject(template,other,"fixed_source_metadata_mutation",field,old,value,"exact complete current message source")
 need(len(rows)==44 and enc(dict(controls=controls,source=source))==before,"all44 message controls and actual records unchanged")
 return dict(schema="r54.c8fd.original32.actual-message-source-regressions.v1",status="PASS_CURRENT_SOURCE_EXACT16_27_AND_UNCHANGED_OTHER30",actual_records_checked=32,negative_controls=44,all_original_stage_fields_unchanged=True,all_actual_records_unchanged=True,controls=rows)

def main():
 started=time.monotonic();cpu=time.process_time()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated artifact readback")
 request_raw=sys.stdin.buffer.read(65537);need(len(request_raw)<=65536,"bounded entire artifact request")
 q=parse(request_raw);need(set(q)=={"schema","ready","driver","caller","report","complete_result","output","resource"}and q["schema"]=="r54.c8fd.original32-v2-all32-complete-readback.v1"and q["ready"]is True,"closed all32 readback request")
 need(q["resource"]==BUDGET and Path(__file__)==Path(q["driver"]["path"])and q["output"]==str(ROOT/"original32-r54-c8fd-source-v5-all32-readback-v2"),"exact readback controls")
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));signal.signal(signal.SIGALRM,alarm_handler);signal.alarm(90)
 tests=parser_controls()
 fixed={k:stable_read(q[k])for k in("driver","caller","report","complete_result")}
 caller=fixed["caller"];driver=fixed["driver"]
 need(pin(caller)==dict(bytes=9670,sha256="a53b88ec3e599f3b4fcb91b63fa6c596c27c534fa1266eacaf157500e1df8549"),"whole original caller")
 need(caller[:caller.index(b"\nimport re,stat,traceback,zlib")]==driver[:driver.index(b"\nimport re,stat,traceback,zlib")],"whole original helpers")
 need(caller[caller.index(b"def stable_read(r):"):caller.index(b"def alarm_handler")]==driver[driver.index(b"def stable_read(r):"):driver.index(b"def archive")],"whole original nine-field reader")
 report=parse(fixed["report"]);need(report["status"]=="PASS_ALL32_GENUINE_CALLER"and report["controls_executed"]==report["controls_passed"]==32 and report["complete_result"]["compressed"]==q["complete_result"],"complete actually passed original32 report")
 raw=decode_exact(fixed["complete_result"],report["complete_result"])
 spans={k:(a,z)for k,a,z in object_spans(raw)}
 expected={"schema","status","original_plan","original_plan_whole_utf8","original_plan_unchanged","fixed_original_binder","actual_request","genuine_positive","original_stage_predicates_verbatim","current_rejection_message_source","original_control_count","executed_controls","passed_controls","controls","complete_mutation_inverses","positive_complete_input_rows","whole_final_original_inputs_unchanged","all_closed_output_and_stage_directories_unchanged","source_record_resource","verification_budget_owned_by_caller","resource_limits_changed","compiler_or_native_or_semantic_model_started","artifact_writes_performed_by_module","actual_source_records_rewritten","full_SOURCE_admission","numerical_qualification","full3043_qualification","full_PyTorch_qualification"}
 need(set(spans)==expected,"entire closed actual32 result schema")
 metadata={}
 for key,(a,z)in spans.items():
  if key not in("controls","complete_mutation_inverses","genuine_positive","positive_complete_input_rows"):metadata[key]=parse(raw[a:z])
 need(metadata["schema"]=="r47.source-original65.original32-executor-actual.v1"and metadata["status"]=="PASS_ALL32_ORIGINAL_CONTROLS_WITH_GENUINE_COMPLETE_POSITIVE"and metadata["original_control_count"]==metadata["executed_controls"]==metadata["passed_controls"]==32,"complete original32 actual status and population")
 plan_raw=metadata["original_plan_whole_utf8"].encode()
 need(pin(plan_raw)==dict(bytes=9232,sha256="996651898285fd39e67dadff9c217264e8bcc3871ec969c7a5f453b3add9561b"),"whole unchanged original32 plan")
 plan=parse(plan_raw);need([x["id"]for x in plan["controls"]]==list(range(1,33)),"whole original ordered32 plan")
 for key in("original_plan_unchanged","original_stage_predicates_verbatim","whole_final_original_inputs_unchanged","all_closed_output_and_stage_directories_unchanged","verification_budget_owned_by_caller"):need(metadata[key]is True,"complete actual result predicate "+key)
 for key in("resource_limits_changed","compiler_or_native_or_semantic_model_started","artifact_writes_performed_by_module","actual_source_records_rewritten"):need(metadata[key]is False,"complete actual result boundary "+key)
 for key in("full_SOURCE_admission","numerical_qualification","full3043_qualification","full_PyTorch_qualification"):need(metadata[key]is None,"no additional qualification from artifact readback")
 need(metadata["source_record_resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648),"original SOURCE record resource preserved")
 need(metadata["fixed_original_binder"]==report["binding"]and metadata["original_plan"]==report["original_plan"]and metadata["actual_request"]==report["actual_request"],"whole actual caller and executor identities")
 need(metadata["current_rejection_message_source"]==dict(runner=dict(bytes=82004,sha256="e653ba5e24de565104fa25fb1484915aa4e3ff14796d73ae0b1037b835b2e436"),exact_messages={"16":["all complete current static populations"],"27":["complete actual current4470 construction and130plus14 original-baseline relation"]}),"exact current runner rejection-message source")
 a,z=spans["controls"];controls_raw=raw[a:z];controls=[parse(raw[i:j])for i,j in array_spans(raw,a,z)]
 need(len(controls)==32 and [x["original_control"]["id"]for x in controls]==list(range(1,33)),"whole actual ordered32 records")
 out=Path(q["output"]);need(not out.exists()and not out.is_symlink(),"fresh readback output");out.mkdir(mode=0o700)
 message_diagnostic=current_message_diagnostic(controls,metadata["current_rejection_message_source"])
 md_raw=enc(message_diagnostic);md=put(out/"CURRENT_MESSAGE_SOURCE_DIAGNOSTIC.json",md_raw)
 message_controls=current_message_regressions(controls,metadata["current_rejection_message_source"])
 mc_raw=enc(message_controls);mc=put(out/"CURRENT_MESSAGE_SOURCE_CONTROLS.json",mc_raw)
 for control,original in zip(controls,plan["controls"]):
  need(control["original_control"]==original and control["status"]=="PASS_EXPECTED_ORIGINAL_REFUSAL","whole original control and actual expected refusal")
  need(control["all_actual_inputs_unchanged"]is True and control["all_closed_output_and_stage_directories_unchanged"]is True and control["additional_process_started"]is False and control["write_or_process_attempts"]==[],"complete original no-effects control facts")
  need(type(control["actual_rejection"])is dict and control["actual_rejection"]["type"]in("ValueError","AssertionError","FileNotFoundError"),"original actual refusal types")
  need(current_message_matches(control,metadata["current_rejection_message_source"]),"original actual refusal message bound to exact current source")
 a,z=spans["genuine_positive"];positive=parse(raw[a:z]);pos_packed=base64.b64decode(positive["data_base64"],validate=True);pos_raw=decode_exact(pos_packed,positive);pos=parse(pos_raw)
 need(pos["status"]==positive["status"]=="PASS_RECORDED_CUMULATIVE_SOURCE_AND_ACTUAL65_ONLY"and pos["whole_current_SOURCE_and_machine_evidence_bound"]is True and pos["all65_record_bytes_checked"]is True and pos["all_stack_paths_recomputed"]is True and pos["all110_source_and_cold_member_bytes_equal"]is True,"entire genuinely completed positive")
 need(pos["additional_process_started_by_binding"]is False and pos["semantic_models_reexecuted_by_binding"]is False and all(pos[k]is None for k in("numerical_qualification","full3043_qualification","full_PyTorch_qualification")),"whole original positive scope")
 positive_summary=dict(status=pos["status"],compressed=pin(pos_packed),decoded=pin(pos_raw),entire_JSON_parsed=True,all65_record_bytes_checked=True,all_stack_paths_recomputed=True,all110_source_and_cold_member_bytes_equal=True)
 del positive,pos_packed,pos_raw,pos
 a,z=spans["complete_mutation_inverses"];mutation_rows=[]
 for number,(i,j)in enumerate(array_spans(raw,a,z),1):
  entry=parse(raw[i:j]);need(number<=32 and entry["id"]==number,"all complete original mutation identities in order")
  mutation_rows.append(verify_mutation(entry,controls[number-1]));del entry
 need(len(mutation_rows)==32,"all32 complete mutation proofs independently decoded")
 a,z=spans["positive_complete_input_rows"];input_rows=parse(raw[a:z])
 actual_rows={r["row"]["path"]:r["row"]for r in report["complete_input_rows"]}
 need(len(actual_rows)==len(report["complete_input_rows"])and type(input_rows)is dict,"all original complete immutable inputs")
 for path,row in input_rows.items():need(row["path"]==path and actual_rows.get(path)==row,"every original positive whole input agrees with actual caller")
 records=[]
 for name,row in report["fixed_artifacts"].items():records.append((name,stable_read(row)))
 fixed_records=dict(records);caller_request=parse(fixed_records["caller_request"])
 extras=set(actual_rows)-set(input_rows)
 need(extras=={caller_request["driver"]["path"],report["original_executor"]["path"],caller_request["executor_request"]["path"]},"exact original caller-only input rows")
 for key,original in fixed.items():need(stable_read(q[key])==original,"all complete readback inputs finally unchanged")
 for name,original in records:need(stable_read(report["fixed_artifacts"][name])==original,"all complete actual fixed controls finally unchanged")
 cr=put(out/"CONTROL_RECORDS.exact.json",controls_raw)
 top=[dict(name=k,offset=a,bytes=z-a,sha256=hashlib.sha256(raw[a:z]).hexdigest())for k,(a,z)in spans.items()]
 proof=dict(schema="r47.original32.all32-complete-actual-evidence-readback.v1",original_report=q["report"],complete_result=report["complete_result"],original_actual_status=metadata["status"],actual_original_population=32,actual_executed=32,actual_passed=32,original_plan=metadata["original_plan"],all_original_predicates_and_order_preserved=True,whole_control_records=cr,whole_genuine_positive=positive_summary,all32_complete_mutation_inverses=mutation_rows,top_level_value_spans=top,all_top_level_keys_checked=True,all_complete_JSON_members_checked=True,all_original_final_input_bytes_unchanged=True,complete_positive_input_count=len(input_rows),complete_caller_input_count=len(actual_rows),actual_caller_only_inputs=sorted(extras),new_JSON_partition_controls=tests,current_message_diagnostic=md,current_message_regressions=mc,old_message_check_mismatches=message_diagnostic["old_message_check_mismatches"],old_first_failure_id=message_diagnostic["old_first_failure_id"],original_9_field_reader_and_2131_helpers_wholly_preserved=True,SOURCE_or_original32_or_model_or_native_reexecuted=False,full_SOURCE_admission=None)
 proof_raw=enc(proof);pr=put(out/"COMPLETE_READBACK_PROOF.json",proof_raw)
 del raw,input_rows,actual_rows,controls,metadata,spans
 index=archive(out,[("REPORT.json",fixed["report"]),("COMPLETE_RESULT.json.zlib",fixed["complete_result"]),("CONTROL_RECORDS.exact.json",controls_raw),("COMPLETE_READBACK_PROOF.json",proof_raw),("CURRENT_MESSAGE_SOURCE_DIAGNOSTIC.json",md_raw),("CURRENT_MESSAGE_SOURCE_CONTROLS.json",mc_raw),*[(name+".original",v)for name,v in records]])
 report_out=dict(schema="r47.original32.all32-artifact-readback-report.v1",status="PASS_COMPLETE_ALL32_GENUINE_ACTUAL_ARTIFACT_READBACK_ONLY",original_report=q["report"],complete_result=report["complete_result"],control_records=cr,complete_readback_proof=pr,archive_index=index,controls_executed=32,controls_passed=32,complete_positive_input_count=proof["complete_positive_input_count"],complete_caller_input_count=proof["complete_caller_input_count"],whole_genuine_positive=positive_summary,all32_complete_mutation_inverses_checked=True,whole_original_integer_lexemes_preserved=True,outer_JSON_processed_member_by_member=True,new_JSON_partition_controls=tests,current_message_diagnostic=md,current_message_regressions=mc,old_message_check_mismatches=message_diagnostic["old_message_check_mismatches"],old_first_failure_id=message_diagnostic["old_first_failure_id"],all_fixed_readback_inputs_finally_unchanged=True,resource=q["resource"],elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,read_calls=READ_CALLS,SOURCE_or_original32_or_model_or_native_reexecuted=False,full_SOURCE_admission=None)
 rr=put(out/"REPORT.json",enc(report_out));signal.alarm(0)
 print(json.dumps(dict(status=report_out["status"],report=rr,control_records=cr,complete_readback_proof=pr,archive_index=index,controls=32,passed=32),sort_keys=True),flush=True)
if __name__=="__main__":main()
