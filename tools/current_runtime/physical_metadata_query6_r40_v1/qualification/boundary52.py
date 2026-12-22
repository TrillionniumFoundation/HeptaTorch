import os,sys,json,hashlib,stat,pathlib,struct,traceback,re
if not __debug__:raise RuntimeError("optimized execution rejected")
os.umask(0o077);sys.dont_write_bytecode=True
cfg=json.load(sys.stdin);R=pathlib.Path(cfg["output"]);R.mkdir(exist_ok=False)
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("ascii")
P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def state(s):return{k:str(getattr(s,k))for k in P}
def read(p):
 p=pathlib.Path(p);need(not any(q.is_symlink()for q in(p,*p.parents)),"nonlinked path")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"ordinary single-link file");parts=[]
  while True:
   b=os.read(fd,1048576)
   if not b:break
   parts.append(b)
  raw=b"".join(parts);z=os.fstat(fd);need(state(a)==state(z)and len(raw)==z.st_size,"stable full read")
  return raw,{"path":str(p),"bytes":len(raw),"sha256":sha(raw),"physical":state(z)}
 finally:os.close(fd)
def write(p,b):
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"full write");f.flush();os.fsync(f.fileno())
 p.chmod(0o600);raw,pin=read(p);need(raw==b,"full writeback");return pin
watched={}
def checked(p,pin):
 b,q=read(p);need(len(b)==pin["bytes"]and sha(b)==pin["sha256"],"fixed input "+str(p));watched[str(p)]=(b,q);return b
write(R/"source.py",cfg["driver_source"].encode("ascii"));write(R/"request-input.json",js(cfg));write(R/"plan.json",js(cfg["plan"]))
index=checked(cfg["client_index"]["path"],cfg["client_index"]);need(json.loads(index)==cfg["modules"],"13-module index")
for name,pin in cfg["modules"].items():write(R/"client/heptatorch"/name,checked(pathlib.Path(cfg["client"])/name,pin))
for name,pin in cfg["products"].items():checked(pin["path"],pin)
runtime=watched[cfg["products"]["runtime"]["path"]][0].decode("ascii");extracted={};missing=[]
for name in cfg["functions"]:
 match=re.search(r"(?m)^fn "+re.escape(name)+r"\(",runtime)
 if match is None:missing.append(name);continue
 end=runtime.find("\nend\n",match.start());need(end>=0,"complete native function")
 extracted[name]=write(R/"source"/(name+".hepta"),runtime[match.start():end+5].encode("ascii"))
write(R/"source-extract.json",js({"functions":extracted,"missing":missing,"runtime":cfg["products"]["runtime"]}))
sys.path.insert(0,str(R/"client"));import heptatorch as H
from heptatorch._native import NativeSession,NativeError,ProtocolError,encode_packet
def err(e):return{"type":type(e).__name__,"message":str(e),"status":getattr(e,"status",None)}
def rawrow(r):return{"opcode":r.opcode,"value":r.value,"payload_hex":r.payload.hex()}
def query6(native,handle):
 row=native.command(96,handle,6);need(len(row.payload)==40,"query6 exact40B")
 words=struct.unpack("<5Q",row.payload);need(row.value==words[0]and words[2]>0 and words[3]in(0,1,2)and words[4]in(0,1),"query6 strict metadata values")
 return row,words
def packet(words,magic=b"HTINSP01",count=1,size=None,version=1,tail=b""):
 body=struct.pack("<8Q",*words)+tail
 return magic+struct.pack("<3Q",count,32+len(body)if size is None else size,version)+body
formats={"float32":("<f",(1.5,)),"float64":("<d",(1.5,)),"int64":("<q",(7,)),"bool":("<?",(True,)),"complex64":("<2f",(1.5,-2.25)),"complex128":("<2d",(1.5,-2.25))}
results=[]
for case in cfg["plan"]:
 D=R/"cases"/case["id"];row={"id":case["id"],"plan":case,"events":[]};held=[];known={}
 s=H.TensorSession(cfg["products"]["image"]["path"],expected_sha256=cfg["products"]["image"]["sha256"],trace_directory=D/"native",timeout=10)
 def keep(x):
  if isinstance(x,H.Tensor):held.append(x);known[x._handle]=x
  return x
 try:
  if case["kind"]=="geometry":
   dtype=getattr(H,case["dtype"]);shape=(1,)*case["rank"];fmt,values=formats[case["dtype"]];raw=struct.pack(fmt,*values)
   base=keep(s.from_bytes(raw,shape,dtype=dtype,requires_grad=case["requires_grad"]))
   target=keep(base.as_strided(shape,(1,)*case["rank"]))if case["alias"]else base
   handle=target._handle;version_before=target._version;before,words=query6(s.native,handle)
   need(words[0]==dtype.value and words[1]==dtype.itemsize,"dtype and width")
   need(words[4]==int(case["alias"]),"physical alias marker")
   need(words[3]==int(not case["requires_grad"]or not case["alias"]),"physical leaf")
   geometry_rows=[]
   for repeat in range(3):
    if case["rank"]>4:
     rr=s.native.command(147,1,2,handle);need(rr.value==handle and len(rr.payload)==8*(14+2*case["rank"]),"rankN147 exact geometry")
     geometry_rows.append(rawrow(rr))
    meta=target.metadata()
    need(meta.shape==shape and meta.strides==(1,)*case["rank"]and meta.numel==1,"physical shape stride numel")
    need(meta.dtype is dtype and meta.requires_grad==case["requires_grad"],"physical dtype requires")
    need(target.requires_grad==case["requires_grad"]and target.dtype is dtype,"public physical getters")
    again,_=query6(s.native,handle);need(rawrow(again)==rawrow(before),"repeat query6 same identity")
   need(not geometry_rows or all(x==geometry_rows[0]for x in geometry_rows),"repeat rankN147 complete bytes")
   need(target._version==version_before and target.to_bytes()==raw,"metadata preserves data/version")
   if case["alias"]:
    bm=base.metadata();tm=target.metadata()
    need(tm.storage_id==bm.storage_id and tm.version_id==bm.version_id,"alias Storage/VersionCounter")
   row["events"].append({"query6":rawrow(before),"words":list(words),"rankn147":geometry_rows,"version_before":version_before,"version_after":target._version,"raw_bytes":raw.hex(),"rankn_path":target._rankn})
  else:
   target=keep(s.tensor([[1.0,2.0],[3.0,4.0]],dtype=H.float32));stable=keep(s.tensor([5.0],dtype=H.float32))
   handle=target._handle;before,_=query6(s.native,stable._handle);stable_bytes=stable.to_bytes();stable_version=stable._version
   request=encode_packet([(96,handle,6)]);need(request==packet([96,handle,6,0,0,0,0,0]),"exact frontend inspection encoding")
   fault=case["fault"];observed=None
   if fault=="frontend_batch":
    try:encode_packet([(13,handle),(96,handle,6)])
    except ValueError as error:observed={"type":type(error).__name__,"message":str(error)}
    else:raise AssertionError("inspection multi-command encoded")
    need(observed["type"]==case["expected_error"],"encoder batch refusal")
   else:
    words=[96,handle,6,0,0,0,0,0]
    if fault=="reserved":words[case["position"]]=1;request=packet(words)
    elif fault=="unknown_mode":words[2]=int(case["mode"]);request=packet(words)
    elif fault=="wrong_opcode":words[0]=13;request=packet(words)
    elif fault=="ordinary_query6":request=packet(words,magic=b"HTORCH03",version=0)
    elif fault=="zero_handle":words[1]=0;request=packet(words)
    elif fault=="max_handle":words[1]=(1<<64)-1;request=packet(words)
    elif fault=="released_handle":target.release();request=packet(words)
    elif fault=="count_zero":request=packet(words,count=0)
    elif fault=="count_two":request=packet(words,count=2,tail=struct.pack("<8Q",*words))
    elif fault=="size_mismatch":request=packet(words,size=95)
    elif fault=="version_zero":request=packet(words,version=0)
    elif fault=="extra_payload":request=packet(words,tail=b"\0"*8)
    else:raise AssertionError("unplanned fault")
    try:s.native.exchange(request)
    except NativeError as error:observed=err(error)
    else:raise AssertionError("invalid query6 frame accepted")
    need(observed["status"]==case["expected_status"],"exact protocol refusal status")
   after,_=query6(s.native,stable._handle)
   need(rawrow(after)==rawrow(before)and stable.to_bytes()==stable_bytes and stable._version==stable_version,"refusal leaves stable descriptor unchanged")
   row["events"].append({"fault":fault,"observed":observed,"request_hex":request.hex(),"stable_before":rawrow(before),"stable_after":rawrow(after)})
  row["audit_before_release"]=s.audit();need(row["audit_before_release"]is True,"pre-release audit")
  held.extend(list(s._tensors.values()))
  for value in held:known[value._handle]=value
  for handle,value in sorted(known.items(),reverse=True):
   if not value._released:value.release()
  row["audit_after_release"]=s.audit();need(row["audit_after_release"]is True,"post-release audit")
  revoked=[]
  for handle in sorted(known):
   try:s.native.command(96,handle,4)
   except NativeError as error:revoked.append({"handle":handle,"status":error.status});need(error.status==1,"public handle revoked")
   else:raise AssertionError("public handle remained live")
  row["revoked"]=revoked;row["status"]="PASS"
 except BaseException as error:row["status"]="FAIL";row["error"]=err(error);row["traceback"]=traceback.format_exc()
 finally:
  try:s.close();row["session_closed"]=True
  except BaseException as error:row["status"]="FAIL";row["close_error"]=err(error)
 request_bytes,request_pin=read(D/"native/requests.frames.bin");response_bytes,response_pin=read(D/"native/responses.frames.bin")
 tb,tp=read(D/"native/transport.json");transport=json.loads(tb);row["transport"]=transport
 need(transport["process_stopped"]and transport["exit_code"]==0 and transport["clean_eof"]and not transport["cleanup_errors"],"native terminal")
 row["wire_pins"]={"requests":request_pin,"responses":response_pin,"transport":tp}
 replay=NativeSession(cfg["products"]["image"]["path"],expected_sha256=cfg["products"]["image"]["sha256"],trace_directory=D/"replay",timeout=10);cursor=0;frames=0
 try:
  while cursor<len(request_bytes):
   need(request_bytes[cursor:cursor+8]==b"HTOWNR01","saved frame");length=struct.unpack_from("<Q",request_bytes,cursor+8)[0];body=request_bytes[cursor+16:cursor+16+length];need(len(body)==length,"saved body complete")
   try:replay.exchange(body)
   except NativeError:pass
   cursor+=16+length;frames+=1
 finally:replay.close()
 rq,rqp=read(D/"replay/requests.frames.bin");rs,rsp=read(D/"replay/responses.frames.bin");rt,rtp=read(D/"replay/transport.json")
 row["replay"]={"frames":frames,"requests_equal":rq==request_bytes,"responses_equal":rs==response_bytes,"request":rqp,"response":rsp,"transport":json.loads(rt),"transport_pin":rtp}
 need(row["replay"]["transport"]["process_stopped"]and row["replay"]["transport"]["exit_code"]==0 and row["replay"]["transport"]["clean_eof"],"replay terminal")
 if rq!=request_bytes or rs!=response_bytes:row["status"]="REPLAY_DIFFERED"
 write(D/"result.json",js(row));results.append(row)
for path,(raw,pin)in watched.items():
 b,current=read(path);need(b==raw and current==pin,"inputs unchanged full bytes and nine fields")
summary=[{"id":x["id"],"plan":x["plan"],"status":x["status"],"error":x.get("error"),"events":x["events"],"lifetime":x.get("audit_before_release")is True and x.get("audit_after_release")is True and all(z["status"]==1 for z in x.get("revoked",[])),"wire_replay":x["replay"]["requests_equal"]and x["replay"]["responses_equal"]}for x in results]
outputs={"cases":write(R/"case-results.json",js(results)),"summary":write(R/"summary.json",js(summary))}
states={str(p):read(p)[1]for p in sorted(R.rglob("*"))if p.is_file()}
for path,pin in states.items():need(read(path)[1]==pin,"accepted outputs unchanged bytes and nine fields")
report={"schema":"heptatorch.physical-query6-native-boundaries.r40.v1","status":"PASS"if all(x["status"]=="PASS"for x in results)else"FAIL","cases":len(results),"passed":sum(x["status"]=="PASS"for x in results),"geometry_cases":34,"protocol_cases":18,"all_wire_replay":all(x["wire_replay"]for x in summary),"native_sessions":2*len(results),"torch_runs":0,"production_oracle_qualified":False,"expected_scope":"native query6 ABI/geometry/ownership only; no new numerical or general autograd equivalence claim","products":cfg["products"],"client_modules":cfg["modules"],"source_extract":extracted,"inputs":{p:q for p,(_,q)in watched.items()},"all_input_bytes_and_nine_fields_unchanged":True,"all_output_bytes_and_nine_fields_unchanged":True,"outputs":outputs,"terminal_outputs":states,"full_pytorch_rewrite_complete":False}
pin=write(R/"report.json",js(report));print(json.dumps({"report":pin,"cases":report["cases"],"passed":report["passed"],"all_wire_replay":report["all_wire_replay"]},sort_keys=True))
if report["status"]!="PASS":raise SystemExit(2)
