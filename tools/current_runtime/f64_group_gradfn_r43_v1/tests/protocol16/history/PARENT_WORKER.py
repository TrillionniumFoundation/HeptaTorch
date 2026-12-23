import sys,json,pathlib,hashlib,types,traceback
q=json.load(sys.stdin);O=pathlib.Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def put(p,v):
 b=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2)+"\n").encode();p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b;return{"path":str(p),**pin(b)}
def module(row,name):
 p=pathlib.Path(row["path"]);b=p.read_bytes();assert pin(b)=={k:row[k]for k in("bytes","sha256")};m=types.ModuleType(name);m.__file__=str(p);exec(compile(b,str(p),"exec"),m.__dict__);return m
sys.path.insert(0,q["client"]);import heptatorch as h
OWNER=module(q["owner"],"selection_protocol_owner");REPLAY=module(q["replay"],"selection_protocol_replay");put(O/"REQUEST.json",q);results=[]
for case in q["cases"]:
 d=O/case["id"];d.mkdir();r={"id":case["id"],"status":"FAIL"};s=None;c=None;x=None
 try:
  s=h.TensorSession(q["image"]["path"],expected_sha256=q["image"]["sha256"],trace_directory=d/"native");c=OWNER.Collector(s.native,d/"native/owners");x=s.tensor([1.,2.,3.,4.,5.,6.],dtype=h.float64,requires_grad=True);c.bind_root(x._handle)
  cap=s.native.command(61000,1,0,0,0,0,0,0);assert cap.value==5211864546506971123 and cap.payload==b""
  words=[x._handle if z=="ROOT"else z for z in case["words"]];assert len(words)==8
  before=c.capture("before-malformed-command")
  try:s.native.command(*words)
  except h.NativeError as e:r["native_error"]={"type":type(e).__name__,"message":str(e),"status":e.status};assert e.status==case["status"]
  else:raise AssertionError("malformed command unexpectedly accepted")
  after=c.capture("after-malformed-command");assert before["raw"]==after["raw"]and before["record"]["pointer"]==after["record"]["pointer"],"full native owner rollback"
  for kind in range(1,9):assert OWNER.live_rows(before["memory"],kind)==OWNER.live_rows(after["memory"],kind)
  assert before["memory"].node(x._handle)==after["memory"].node(x._handle)
  r.update(status="PASS",words=words,complete_raw_rollback=True,all8_tables_and84_words_unchanged=True,pointer_unchanged=True,discovery_feature_word=cap.value,audit_before_release=s.audit())
 except BaseException as e:r["error"]={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()}
 finally:
  cleanup=[]
  if s:
   if x is not None:
    try:
     if not x._released:x.release()
    except BaseException as e:cleanup.append({"release":str(e)})
   try:
    r["audit_after_release"]=s.audit()
    if x is not None:
     try:s.native.command(96,x._handle,4)
     except h.NativeError as e:assert e.status==1
     else:raise AssertionError("released root handle still usable")
   except BaseException as e:cleanup.append({"audit_or_revocation":str(e)})
   if c:
    try:r["ownership"]=c.finish_after_release()
    except BaseException as e:cleanup.append({"complete_owner":str(e)})
   try:s.close()
   except BaseException as e:cleanup.append({"close":str(e)})
  r["cleanup_errors"]=cleanup
  if cleanup:r["status"]="FAIL"
 if(d/"native/transport.json").is_file():
  try:
   transport=json.loads((d/"native/transport.json").read_bytes());assert transport["clean_eof"]and transport["exit_code"]==0
   frames=REPLAY.replay(pathlib.Path(q["image"]["path"]),q["image"]["sha256"],d/"replay",d/"native",OWNER.replay_type(h.NativeSession),h.NativeError);r["replay"]={"equal":True,"frames":frames}
  except BaseException as e:r["status"]="FAIL";r["replay"]={"equal":False,"error":str(e),"traceback":traceback.format_exc()}
 else:r["status"]="FAIL"
 put(d/"REPORT.json",r);results.append(r);print(json.dumps({"id":case["id"],"status":r["status"],"rollback":r.get("complete_raw_rollback"),"owner":r.get("ownership",{}).get("only_descriptor_pages_remain"),"replay":r.get("replay",{}).get("equal")}),flush=True)
passed=sum(r["status"]=="PASS"for r in results);report={"schema":"heptatorch.f64-selection.actual-protocol-owner.r43.v1","status":"PASS_PROTOCOL16_FULL_OWNER_AND_REPLAY"if passed==len(q["cases"])==16 else"FAILURES_PRESERVED","image":q["image"],"cases":len(results),"passed":passed,"failed":len(results)-passed,"life":sum(r.get("ownership",{}).get("only_descriptor_pages_remain")is True and r["cleanup_errors"]==[]for r in results),"replay":sum(r.get("replay",{}).get("equal")is True for r in results),"complete_owner_rollback":sum(r.get("complete_raw_rollback")is True for r in results),"native_executed":True,"synthetic_memory":False,"results":results};rp=put(O/"REPORT.json",report);print(json.dumps({"report":rp,"status":report["status"],"passed":passed}),flush=True);sys.exit(passed!=len(q["cases"]))
