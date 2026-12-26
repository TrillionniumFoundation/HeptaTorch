import argparse,hashlib,json,math,os,pathlib,struct,sys,threading,traceback,weakref
def pin(p):
 p=pathlib.Path(p);b=p.read_bytes();return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(e):
 p=pathlib.Path(e["path"]);b=p.read_bytes();assert {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}=={k:e[k] for k in ("bytes","sha256")},str(p);return b
def save(p,v):
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(v if isinstance(v,bytes) else (json.dumps(v,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode());return {"path":p.relative_to(out).as_posix(),**pin(p)}
def atom(x):
 if x is None:return {"type":"NoneType","value":None,"repr":"None"}
 if type(x) is bool:return {"type":"bool","value":x,"repr":repr(x)}
 if type(x) is int:return {"type":"int","decimal":str(x),"repr":repr(x)}
 if type(x) is float:return {"type":"float","hex":x.hex(),"repr":repr(x)}
 if type(x) is str:return {"type":"str","value":x,"repr":repr(x)}
 if type(x) in (tuple,list):return {"type":type(x).__name__,"items":[atom(z) for z in x],"repr":repr(x)}
 return {"type":type(x).__module__+"."+type(x).__qualname__,"repr":repr(x)}
def unatom(x):
 t=x["type"]
 if t=="NoneType":return None
 if t=="int":return int(x["decimal"])
 if t in ("bool","str"):return x["value"]
 if t in ("tuple","list"):
  a=[unatom(z) for z in x["items"]];return tuple(a) if t=="tuple" else a
 raise AssertionError(t)
ap=argparse.ArgumentParser(description="Fixed 44 observed Mean overload client boundary cases; mock transport only.")
ap.add_argument("--client-root",required=True,help="Directory containing the 14 heptatorch client files")
ap.add_argument("--candidate",required=True,help="Candidate complete _tensor.py")
ap.add_argument("--observations",required=True,help="Pinned 44-call Torch observation JSON")
ap.add_argument("--output",required=True,help="New output directory")
args=ap.parse_args()
out=pathlib.Path(args.output);out.mkdir(parents=True,exist_ok=False)
q={"mock_transport":True,"original_source_target_git":"31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457","wire_low_bits":{"matrix/omitted":"0x8000000000000063","matrix/omitted_keep_false":"0x8000000000000063","matrix/omitted_keep_true":"0x8000000000000063","matrix/none/keep_false":"0x8000000000000053","matrix/none/keep_true":"0x8000000000000053","matrix/empty_tuple/keep_false":"0x8000000000000003","matrix/empty_tuple/keep_true":"0x8000000000000003","matrix/empty_list/keep_false":"0x8000000000000003","matrix/empty_list/keep_true":"0x8000000000000003","matrix/tuple1/keep_false":"0x8000000000000112","matrix/tuple1/keep_true":"0x8000000000000112","matrix/tuple_negative1/keep_false":"0x800000000000ff12","matrix/tuple_negative1/keep_true":"0x800000000000ff12","matrix/int1/keep_false":"0x8000000000000112","matrix/int1/keep_true":"0x8000000000000112","matrix/int_negative1/keep_false":"0x800000000000ff12","matrix/int_negative1/keep_true":"0x800000000000ff12","scalar/omitted":"0x8000000000000060","scalar/int0/keep_false":"0x8000000000000010","scalar/int0/keep_true":"0x8000000000000010","scalar/int-1/keep_false":"0x800000000000ff10","scalar/int-1/keep_true":"0x800000000000ff10"}}
env={"torch_version":"2.15.0+cpu","torch_git":"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"}
inputs={};checks=[];differences=[];rows=[];frames=[]
def check(label,ok,detail=None):
 checks.append({"label":label,"pass":bool(ok),"detail":detail})
 if not ok:differences.append({"kind":"required_boundary_check","label":label,"detail":detail})
def audit(event,args):
 if event=="subprocess.Popen" or event=="os.system" or event.startswith("os.exec") or event in ("socket.connect","socket.connect_ex"):
  raise RuntimeError("Client unit boundary prohibits process or network execution: "+event)
sys.addaudithook(audit)
try:
 root=pathlib.Path(args.client_root)
 raw_obs=pathlib.Path(args.observations).read_bytes()
 assert hashlib.sha256(raw_obs).hexdigest() in (
  "769b7cd88f25e007005d944724e9c2c62a943d1b1f812504f8ba9de8def09a40",
  "90eeff4d6391eb3b6a5f51983757a6d3f13ec585ce7bc7561e65ac4f7cd3ebc8")
 obs=json.loads(raw_obs);assert obs["qualification"] is False and len(obs["observations"])==44
 assert sum(x["status"]=="OBSERVED_RESULT" for x in obs["observations"])==40
 assert sum(x["status"]=="OBSERVED_API_EXCEPTION" for x in obs["observations"])==4
 assert obs["environment"]["bytes"]==5753 and obs["environment"]["sha256"]=="31f7b7648ac292a1b056360169d7f479dbf0fc1e6ad35e517c337023efb9cef8"
 repo=out/"client14"
 names=("__init__.py","_functional.py","_functional_binary.py","_functional_complex.py","_functional_ops.py","_functional_partition.py","_functional_selection.py","_grad_mode.py","_hooks.py","_native.py","_rankn.py","_tensor.py","nn.py","optim.py")
 for name in names:
  p=root/"heptatorch"/name;b=p.read_bytes();inputs["client14/heptatorch/"+name]=pin(p)
  if name=="_tensor.py":b=pathlib.Path(args.candidate).read_bytes()
  save(repo/"heptatorch"/name,b)
 inputs["candidate"]=pin(args.candidate);inputs["observations"]=pin(args.observations)
 manifest={p.relative_to(repo).as_posix():pin(p) for p in sorted(repo.rglob("*.py"))}
 assert len(manifest)==14;save(out/"EXACT_CLIENT14.json",manifest)
 save(out/"INPUT_IDENTITIES.json",inputs)
 contract={"function":"sd_pack_metadata","whole_owner_sha256":"583e5833d59766a0a43f0c5a32cecd92cec88efdd86ebedb0ea563537f788550","scope":"Protocol fixture layout only; original HIA implementation is not executed by this unit test."}
 assert "torch" not in sys.modules and "heptatorch" not in sys.modules
 sys.path.insert(0,str(repo))
 import heptatorch as ht
 from heptatorch import _tensor as T
 from heptatorch import _native as N
 assert "torch" not in sys.modules
 Base=T._OwnedGraphNativeSession
 class MockNative(Base):
  def __init__(self,owner,binary,*,mock_fixture,**options):
   assert binary=="MOCK_TRANSPORT_NO_NATIVE_PROCESS" and not options
   self._graph_owner=weakref.ref(owner);self._lock=threading.RLock();self._timeout=1.0;self._closed=False
   self._attempted=self._completed=0;self._trace_files={};self._stderr=bytearray();self.cleanup_errors=[]
   self.fixture=mock_fixture;self.frame_log=[];self.events=[];self.pending=bytearray();self.forward_seen=0;self.created=False
  def _event(self,event):self.events.append(event)
  def _record(self,name,raw):pass
  def _read(self,n,deadline):
   assert len(self.pending)>=n,("mock response extent",n,len(self.pending));v=bytes(self.pending[:n]);del self.pending[:n];return v
  def _write(self,packet,deadline):
   assert not self.pending
   magic,size=struct.unpack_from("<8sQ",packet);body=packet[16:]
   assert magic==b"HTOWNR01" and size==len(body)
   app,n,end,version=struct.unpack_from("<8s3Q",body)
   assert app in (b"HTORCH03",b"HTINSP01") and end==len(body) and n==1
   words=struct.unpack_from("<8Q",body,32);op=words[0]
   if op==96:assert app==b"HTINSP01" and version==1
   else:assert app==b"HTORCH03" and version==0
   value,payload=self.answer(words,body)
   response=b"HTORSP03"+struct.pack("<3Q",3,1,0)+struct.pack("<4Q",op,0,value,len(payload))+payload
   envelope=b"HTOWNS01"+struct.pack("<Q",len(response))+response
   self.pending.extend(envelope)
   self.frame_log.append({"request_hex":packet.hex(),"response_hex":envelope.hex(),"request_words":[str(w) for w in words],"opcode":op})
  def answer(self,w,body):
   f=self.fixture;X,Y,ML,AL=f["handles"];op=w[0]
   if op==60082:
    assert w[1:3]==(0,1);return 2,b""
   if op==97:
    assert not self.created and w[1]==0
    cfg=struct.unpack_from("<8Q",body,w[2]);rank,requires=cfg[:2]
    assert rank==len(f["input_shape"]) and requires==1 and list(cfg[2:2+rank])==f["input_shape"]
    assert body[cfg[6]:cfg[6]+cfg[7]]==f["literal"]
    self.created=True;return X,b""
   if op==13:
    assert w[1] in (X,Y);shape=f["input_shape"] if w[1]==X else f["output_shape"]
    strides=[];a=1
    for size in reversed(shape):strides.insert(0,a);a*=size
    vals=[len(shape),math.prod(shape),1,*shape,*([0]*(4-len(shape))),*strides,*([0]*(4-len(strides))),100,200,0,0,4*math.prod(shape)]
    assert len(vals)==16;return w[1],struct.pack("<16Q",*vals)
   if op==96 and w[2]==6:
    assert w[1] in (X,Y);return 0,struct.pack("<5Q",0,4,1,int(w[1]==X),0)
   if op==20:
    expected=(20,1296384334,X,int(f["expected_packed_hex"],16),f["keepdim"],0,0,0)
    assert w==expected,("mean wire differs",list(map(str,w)),list(map(str,expected)))
    self.forward_seen+=1;return Y,b""
   if op==96 and w[2]==7:
    action=w[3]
    if action==3:
     assert w[1] in (X,Y,ML,AL);return 1,b""
    if action==2:
     assert w[1] in (ML,AL);return 0,b""
    if action==0:
     assert w[1]==Y
     return f["class_id"],struct.pack("<10Q",2,ML,10,1,1001,63324,1,1,f["saved_low"],f["saved_high"])
    if action==1:
     assert w[1]==ML and w[4]==0
     return 49,struct.pack("<10Q",2,AL,11,1,2002,0,1,0,0,0)
   if op==117:
    assert w[1]==AL and w[2]==0;return X,b""
   if op==41:
    assert w[1] in (X,Y,ML,AL);return 1,b""
   raise AssertionError(("unplanned mock command",w))
  def _abort(self):
   self._closed=True
   owner=self._graph_owner()
   if owner is not None:owner._clear_native_graph_owners()
  def close(self):self._abort()
 T._OwnedGraphNativeSession=MockNative
 for item in obs["observations"]:
  case=item["case"];cid=item["id"];shape=item["input_shape"];expected=item.get("saved_attributes",{})
  hbase=(1<<32)|(1<<24);handles=[hbase+i for i in (1,2,3,4)]
  fixture={"handles":handles,"input_shape":shape,"output_shape":item.get("output_shape",[])}
  flat=case["input"] if not isinstance(case["input"],list) else [v for r in case["input"] for v in r]
  vals=[flat] if not isinstance(flat,list) else flat
  fixture["literal"]=struct.pack("<"+"f"*len(vals),*vals)
  fixture["expected_packed_hex"]=q["wire_low_bits"][case["id"]]
  fixture["keepdim"]=int(case.get("keepdim",False))
  if item["status"]=="OBSERVED_RESULT":
   sizes=tuple(shape)+(0,)*(4-len(shape));rank=len(shape);omitted=item["grad_fn_name"]=="MeanBackward0"
   dim=None if omitted else unatom(expected["_saved_dim"]["value"])
   mask=int(fixture["expected_packed_hex"],16)&15
   low=sizes[0]|(sizes[1]<<19)|(sizes[2]<<38)|(rank<<57)|(mask<<60)
   high=sizes[3]|(fixture["keepdim"]<<19)|((dim is None)<<20)|((5 if dim is None else len(dim))<<21)
   if dim is not None:
    for i,n in enumerate(dim):high|=(n&255)<<(24+8*i)
   if omitted:high|=1<<56
   fixture.update(class_id=47 if omitted else 48,saved_low=low,saved_high=high)
  session=ht.TensorSession("MOCK_TRANSPORT_NO_NATIVE_PROCESS",mock_fixture=fixture)
  x=session.from_bytes(fixture["literal"],shape,dtype=ht.float32,requires_grad=True)
  before_frames=len(session.native.frame_log)
  kwargs={}
  if "dim" in case:
   d=case["dim"];kwargs["dim"]=None if d["kind"]=="none" else tuple(d["items"]) if d["kind"]=="tuple" else list(d["items"]) if d["kind"]=="list" else d["value"]
  if "keepdim" in case:kwargs["keepdim"]=case["keepdim"]
  row={"id":cid,"mock_transport":True,"native_executed":False,"expected_from_observation":item["status"],"checks":[]}
  try:
   y=x.mean(**kwargs) if item["api"]=="Tensor.mean" else ht.mean(x,**kwargs)
  except Exception as exc:
   row["exception"]={"type":type(exc).__module__+"."+type(exc).__qualname__,"text":str(exc)}
   check(cid+"/exception-kind",item["status"]=="OBSERVED_API_EXCEPTION" and row["exception"]["type"]==item["exception"]["type"],row["exception"])
   check(cid+"/no-wire-after-invalid-overload",len(session.native.frame_log)==before_frames)
   check(cid+"/exception-complete-text",item["status"]=="OBSERVED_API_EXCEPTION" and str(exc)==item["exception"]["text"],row["exception"])
   if item["status"]=="OBSERVED_API_EXCEPTION" and str(exc)!=item["exception"]["text"]:
    differences.append({"kind":"exception_message_text","case":cid,"expected":item["exception"]["text"],"actual":str(exc)})
  else:
   check(cid+"/return",item["status"]=="OBSERVED_RESULT")
   check(cid+"/one-forward-wire",session.native.forward_seen==1)
   actual_shape=list(y.shape);check(cid+"/output-shape-decode",actual_shape==item["output_shape"],actual_shape)
   fn=y.grad_fn;row["grad_fn_name"]=fn.name();row["grad_fn_type"]=type(fn).__name__
   check(cid+"/mean-node-name",fn.name()==item["grad_fn_name"],fn.name())
   row["saved_names"]=sorted(n for n in dir(fn) if n.startswith("_saved_"))
   check(cid+"/dir-saved-names",row["saved_names"]==item["saved_names"],{"actual":row["saved_names"],"expected":item["saved_names"]})
   actual_attrs={}
   for attr,e in expected.items():
    try:v=getattr(fn,attr)
    except AttributeError:actual_attrs[attr]={"present":False};check(cid+"/"+attr,not e["present"])
    except Exception as exc:
     actual_attrs[attr]={"getter_exception":type(exc).__name__,"text":str(exc)};check(cid+"/"+attr,False,actual_attrs[attr])
    else:
     actual_attrs[attr]={"present":True,"value":atom(v)}
     check(cid+"/"+attr,e["present"] and atom(v)==e["value"],actual_attrs[attr])
   row["saved_attributes"]=actual_attrs
   edges=fn.next_functions;check(cid+"/one-parent",len(edges)==len(item["next_functions"])==1)
   parent,index=edges[0];ref=item["next_functions"][0]
   check(cid+"/parent-slot",index==int(ref["input_nr"]["decimal"])==0)
   check(cid+"/accumulator-class",type(parent).__name__=="AccumulateGrad",type(parent).__name__)
   check(cid+"/leaf-variable-identity",parent.variable is x)
   row["parent"]={"class":type(parent).__name__,"name":parent.name(),"input_nr":str(index),"variable_is_input":parent.variable is x}
   check(cid+"/accumulator-complete-name",parent.name()==ref["parent_name"],parent.name())
   if parent.name()!=ref["parent_name"]:differences.append({"kind":"parent_name_text","case":cid,"expected":ref["parent_name"],"actual":parent.name()})
   row["metadata_fixture"]={"low_decimal":str(fixture["saved_low"]),"high_decimal":str(fixture["saved_high"]),"origin":"Encoded protocol fixture derived from actual Torch metadata and original HIA sd_pack_metadata layout; not a native response."}
  row["frame_count"]=len(session.native.frame_log);row["expected_packed_hex"]=fixture["expected_packed_hex"]
  frames.append({"id":cid,"mock_response_fixture":True,"frames":session.native.frame_log,"events":session.native.events})
  session.native.close();rows.append(row)
 assert "torch" not in sys.modules
 required=[r for r in checks if not r["pass"]]
 check_file=save(out/"ALL_CLIENT_CHECKS.json",checks)
 row_file=save(out/"CLIENT_OBSERVATIONS.json",rows)
 diff_file=save(out/"EXPLICIT_INTERFACE_DIFFERENCES.json",differences)
 frame_file=save(out/"ALL_MOCK_OWNER_FRAMES.json",frames)
 report={"schema":"mean-overload-client-unit-boundary-v1","status":"FAIL_CLIENT_BOUNDARY_REQUIRED_CHECKS" if required else "CLIENT_BOUNDARY_COMPLETE_WITH_INTERFACE_TEXT_DIFFERENCES" if differences else "PASS_CLIENT_BOUNDARY_ONLY",
  "mock_transport":True,"native_executed":False,"torch_executed":False,"source_cold_compiler_executed":False,"qualification":False,"reference_ready":False,
  "observed_torch_version":env["torch_version"],"observed_torch_git":env["torch_git"],"original_source_target_git":q["original_source_target_git"],
  "same_version_string_does_not_establish_same_source_commit":True,"calls":len(rows),"required_checks":len(checks),"required_failures":len(required),
  "interface_text_differences":len(differences),"checks":check_file,"rows":row_file,"differences":diff_file,"frames":frame_file,
  "client14":pin(out/"EXACT_CLIENT14.json"),"metadata_layout_contract":contract,"input_identities":inputs,"protocol_fixture":q,"program":pin(__file__),
  "limitations":["Canned input/output descriptors and graph payloads exercise original client encoders/decoders only.","No HIA execution, native numerical result, lifecycle, parent-edge generation, reference or upstream qualification."]}
 rp=save(out/"REPORT.json",report)
 print(json.dumps({"report":rp,"calls":len(rows),"required_checks":len(checks),"required_failures":len(required),"text_differences":len(differences),"native_executed":False}),flush=True)
 assert not required,required
except BaseException as exc:
 save(out/"FAILURE.json",{"error_type":type(exc).__name__,"error":str(exc),"traceback":traceback.format_exc(),"checks_so_far":checks,"rows_so_far":rows,"native_executed":False})
 raise
