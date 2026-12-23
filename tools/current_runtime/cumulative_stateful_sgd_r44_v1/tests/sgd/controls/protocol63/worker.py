import argparse,json,pathlib,struct,sys,traceback,hashlib,types
ap=argparse.ArgumentParser()
for k in("output","image","client","expected"):ap.add_argument("--"+k,required=True)
a=ap.parse_args();O=pathlib.Path(a.output);O.mkdir(parents=True,exist_ok=False);plan=json.load(sys.stdin);sys.path.insert(0,a.client);import heptatorch as h
owner_path=pathlib.Path(plan["owner_path"]);raw=owner_path.read_bytes();assert len(raw)==14175 and hashlib.sha256(raw).hexdigest()=="663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318"
OWNER=types.ModuleType("sgd_protocol_owner");OWNER.__file__=str(owner_path);exec(compile(raw,str(owner_path),"exec"),OWNER.__dict__)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def put(n,v):b=(json.dumps(v,sort_keys=True,indent=2)+"\n").encode();p=O/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);assert p.read_bytes()==b;return pin(b)
case=O/"case";case.mkdir();s=h.TensorSession(a.image,expected_sha256=a.expected,trace_directory=case/"native");collector=OWNER.Collector(s.native,case/"native"/"owners");owned=[];rows=[];errors=[]
def keep(t):owned.append(t);return t
def make(x,dt=h.float32,req=False):return keep(s.tensor(x,dtype=dt,requires_grad=req))
def cfg(lr=.1,m=.9,d=0.,w=0.,n=0,x=0):return h.Payload(struct.pack("<4d2Q",lr,m,d,w,n,x),8)
def cmd(p,b=0,c=None):return(61130,2,p,b,cfg()if c is None else c)
def probe(name,commands,expected,body=None):
 body=h.encode_packet(commands)if body is None else body
 before=collector.capture("before-"+name);out=None;status=0
 try:out=s.native.exchange(body)
 except h.NativeError as e:status=e.status
 after=collector.capture("after-"+name)
 equal=before["raw"]==after["raw"];same=before["record"]["pointer"]==after["record"]["pointer"]
 row={"id":name,"expected":expected,"status":status,"passed":status==expected and equal and same,"whole_bytes_equal":equal,"owner_pointer_equal":same,"before":before["record"],"after":after["record"],"request":pin(body)}
 rows.append(row);return row
try:
 p=make([1.,2.],req=True);collector.bind_root(p._handle);g=make([.25,-.5]);p.grad=g
 p64=make([1.,2.],h.float64,True);g64=make([.25,-.5],h.float64);p64.grad=g64
 b=keep(s._wrap(s.native.request([cmd(p._handle)])[0]));b64=keep(s._wrap(s.native.request([cmd(p64._handle)])[0]))
 badshape=make([1.]);badtype=make([1,2],h.int64);bad64=make([1.,2.],h.float64);nonleaf=keep(p*p)
 dead=make([1.,2.]);dead_handle=dead._handle;dead.release()
 for ver in(0,3,(1<<64)-1):probe("version-"+str(ver),[(61130,ver,p._handle,b._handle,cfg())],7)
 for index in(5,6,7):
  words=list(cmd(p._handle,b._handle))+[0,0,0];words[index]=1;probe("reserved-"+str(index),[tuple(words)],7)
 for index in range(4):
  for label,value in(("negative",-1.),("infinity",float("inf")),("nan",float("nan"))):
   vals=[.1,.9,0.,0.];vals[index]=value;probe("config-"+str(index)+"-"+label,[cmd(p._handle,b._handle,h.Payload(struct.pack("<4d2Q",*vals,0,0),8))],7)
 for index in(4,5):
  for value in(2,(1<<64)-1):
   flags=[0,0];flags[index-4]=value;probe("flag-"+str(index)+"-"+str(value),[cmd(p._handle,b._handle,h.Payload(struct.pack("<4d2Q",.1,.9,0.,0.,*flags),8))],7)
 probe("nesterov-zero-momentum",[cmd(p._handle,b._handle,cfg(m=0.,n=1))],7)
 probe("nesterov-nonzero-dampening",[cmd(p._handle,b._handle,cfg(d=.1,n=1))],7)
 for name,ph,bh,status in(
  ("zero-parameter",0,b._handle,1),("dead-parameter",dead_handle,b._handle,1),
  ("invalid-parameter",(1<<64)-1,b._handle,1),("dead-buffer",p._handle,dead_handle,1),
  ("invalid-buffer",p._handle,(1<<64)-1,1),("int-parameter",badtype._handle,0,7),
  ("nonleaf-parameter",nonleaf._handle,b._handle,5),("wrong-buffer-dtype",p._handle,bad64._handle,7),
  ("int-buffer",p._handle,badtype._handle,7),("wrong-buffer-shape",p._handle,badshape._handle,2),
  ("f64-wrong-buffer-dtype",p64._handle,b._handle,9)):
  probe(name,[cmd(ph,bh)],status)
 good=h.encode_packet([cmd(p._handle,b._handle)])
 for offset in(0,95,97,144,(1<<64)-1):
  body=bytearray(good);struct.pack_into("<Q",body,64,offset);probe("payload-offset-"+str(offset),[],100,bytes(body))
 probe("payload-truncated",[],100,good[:-1])
 malformed=list(cmd(p64._handle,b64._handle))+[1,0,0]
 probe("atomic-existing-late-reserved",[cmd(p._handle,b._handle),tuple(malformed)],7)
 probe("atomic-new-buffer-late-reserved",[cmd(p._handle),tuple(malformed)],7)
 probe("atomic-f64-first-wrong-buffer",[cmd(p64._handle,b64._handle),cmd(p._handle,bad64._handle)],7)
 probe("atomic-all-groups-late-reserved",[cmd(p._handle,b._handle),cmd(p64._handle,b64._handle),tuple(malformed)],7)
 probe("atomic-scratch-late-config",[cmd(p._handle,b._handle,cfg(w=.1,x=1,n=1)),cmd(p64._handle,b64._handle,cfg(m=-1.))],7)
 probe("atomic-new-nesterov-late-config",[cmd(p._handle,0,cfg(w=.1,n=1)),cmd(p64._handle,b64._handle,cfg(n=2))],7)
 for name,config in(("decay",cfg(w=1e300)),("dampening",cfg(d=1e300)),("nesterov",cfg(m=1e300,n=1)),("lr",cfg(lr=1e300))):
  probe("alpha-overflow-"+name,[cmd(p._handle,b._handle,config)],611303)
  probe("late-alpha-overflow-"+name,[cmd(p64._handle,b64._handle),cmd(p._handle,b._handle,config)],611303)
 for dtype in(h.float32,h.float64):
  for kind in("gradient","parameter"):
   base=make([.25,.5,.75,1.],dtype);left=keep(base.narrow(0,0,2));right=keep(base.narrow(0,1,2))
   if kind=="gradient":parameter=make([2.,3.],dtype,True);gradient=left
   else:parameter=left;gradient=make([.25,-.5],dtype)
   parameter.grad=gradient
   name=str(dtype)+"-partial-buffer-"+kind
   probe(name,[cmd(parameter._handle,right._handle)],611302)
   probe("late-"+name,[cmd(p._handle,b._handle),cmd(parameter._handle,right._handle)],611302)
except Exception as e:errors.append({"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()})
try:
 for p in(p,p64):p.grad=None
 for t in reversed(owned):
  if not t._released:t.release()
 audit=s.audit();ownership=collector.finish_after_release()
except Exception as e:errors.append({"phase":"cleanup","message":str(e),"traceback":traceback.format_exc()});ownership=None;audit=None
finally:s.close()
replay=None
try:
 frames=(case/"native/requests.frames.bin").read_bytes();at=0;count=0
 with OWNER.replay_type(h.NativeSession)(a.image,expected_sha256=a.expected,trace_directory=case/"replay")as r:
  while at<len(frames):
   magic,size=struct.unpack_from("<8sQ",frames,at);assert magic==b"HTOWNR01"and at+16+size<=len(frames);body=frames[at+16:at+16+size];at+=16+size
   try:r.exchange(body)
   except h.NativeError:pass
   count+=1
 assert at==len(frames)
 for name in("requests.frames.bin","responses.frames.bin"):assert(case/"native"/name).read_bytes()==(case/"replay"/name).read_bytes()
 replay={"frames":count,"wire_bytes_equal":True,"owner":json.loads((case/"replay/full-owner-replay.json").read_bytes())}
except Exception as e:errors.append({"phase":"replay","message":str(e),"traceback":traceback.format_exc()})
r={"status":"PASS"if not errors and rows and all(x["passed"]for x in rows)else"FAILURES_PRESERVED","cases":rows,"count":len(rows),"passed":sum(x["passed"]for x in rows),"errors":errors,"ownership":ownership,"audit":audit,"replay":replay}
rp=put("REPORT.json",r);print(json.dumps({"status":r["status"],"passed":r["passed"],"count":len(rows),"failures":[{"id":x["id"],"expected":x["expected"],"status":x["status"],"whole_bytes_equal":x["whole_bytes_equal"],"owner_pointer_equal":x["owner_pointer_equal"]}for x in rows if not x["passed"]],"errors":errors,"report":rp}),flush=True);sys.exit(0 if r["status"]=="PASS"else 1)
