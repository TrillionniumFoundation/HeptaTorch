#!/usr/bin/env python3
"""Execute declared literal-input public queries with actual Torch or actual native."""
import argparse,gc,hashlib,importlib,json,math,struct,sys,traceback,weakref
from pathlib import Path

def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def put(p,v):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);b=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with p.open("xb")as f:need(f.write(b)==len(b),"complete write")
 need(p.read_bytes()==b,"complete readback")
def snapshot(t,backend):
 if backend=="torch":
  logical=bytes(t.detach().reshape(-1).view(T.uint8).tolist())
  return dict(dtype=str(t.dtype).split(".")[-1],shape=list(t.shape),strides=list(t.stride()),numel=t.numel(),element_size=t.element_size(),storage_bytes=t.untyped_storage().nbytes(),storage_offset=t.storage_offset(),requires_grad=t.requires_grad,is_leaf=t.is_leaf,is_view=t._base is not None,retains_grad=t.retains_grad,grad_fn_present=t.grad_fn is not None,version=t._version,logical_hex=logical.hex(),storage_hex=bytes(t.untyped_storage()).hex())
 m=t.metadata();logical=t.to_bytes()
 state=t._session._owner_collector.capture("snapshot-full-storage");memory=state["memory"];node=O.indexed_node(memory,memory.row(1,t._handle)[6]);storage=memory.row(2,node[27]);raw=state["raw"][memory.start+storage[2]:memory.start+storage[2]+storage[3]]
 need(len(raw)==storage[3]==m.storage_bytes,"whole original actual Storage payload")
 physical=t._session.native.command(96,t._handle,6);need(len(physical.payload)==40,"full physical metadata")
 view_flag=struct.unpack_from("<Q",physical.payload,32)[0];need(view_flag in(0,1),"physical view flag")
 return dict(dtype=m.dtype.name,shape=list(m.shape),strides=list(m.strides),numel=m.numel,element_size=m.dtype.itemsize,storage_bytes=m.storage_bytes,storage_offset=m.storage_offset_bytes//m.dtype.itemsize,requires_grad=m.requires_grad,is_leaf=m.is_leaf,is_view=bool(view_flag),retains_grad=t.retains_grad,grad_fn_present=t.grad_fn is not None,version=m.version,logical_hex=logical.hex(),storage_hex=raw.hex())
def raw_case(case):
 if "raw_hex"in case:return bytes.fromhex(case["raw_hex"])
 count=math.prod(case["shape"]);values=([1.5,-2.0]*((count+1)//2))[:count]
 if case["dtype"].startswith("complex"):
  pairs=([(1.5,-2.0),(-0.0,0.25)]*((count+1)//2))[:count];values=[v for pair in pairs for v in pair]
 code="f"if case["dtype"]in("float32","complex64")else"d"
 return struct.pack("<"+str(len(values))+code,*values)
def make(case,backend,session,owned):
 raw=raw_case(case);dtype=getattr(T if backend=="torch"else A,case["dtype"])
 if backend=="torch":
  root=T.frombuffer(bytearray(raw),dtype=dtype).clone().reshape(case["shape"]).clone()
  root.requires_grad_(case["requires_grad"])
  owned.append(root);return root
 if case.get("force_native_packet"):
  code=7 if case["dtype"]=="complex64"else 8
  body=b"HTORCH03"+struct.pack("<3Q",1,160+len(raw),0)+struct.pack("<8Q",97,code,96,0,0,0,0,0)+struct.pack("<8Q",1,1,2,0,0,0,160,len(raw))+raw
  return session._wrap(session.native.exchange(body,expected_opcodes=(97,))[0])
 if case.get("exact_original_packet"):
  need(case["shape"]==[2]and case["dtype"]=="complex64"and not case["requires_grad"]and len(raw)==16,"fixed original entire packet domain")
  body=b"HTORCH03"+struct.pack("<3Q",1,176,0)+struct.pack("<8Q",97,7,96,0,0,0,0,0)+struct.pack("<8Q",1,0,2,0,0,0,160,16)+raw
  need(len(body)==176 and body.hex()==case["packet_hex"],"exact original body all176 bytes")
  return session._wrap(session.native.exchange(body,expected_opcodes=(97,))[0])
 return session.from_bytes(raw,case["shape"],dtype=dtype,requires_grad=case["requires_grad"])
def replay(binary,image,directory,original,api,observer):
 request=(original/"requests.frames.bin").read_bytes();response=(original/"responses.frames.bin").read_bytes()
 Replay=observer.replay_type(api.NativeSession);n=Replay(binary,expected_sha256=image,trace_directory=directory,timeout=30)
 at=frames=0
 try:
  while at<len(request):
   need(request[at:at+8]==b"HTOWNR01","complete original framing")
   size=struct.unpack_from("<Q",request,at+8)[0];body=request[at+16:at+16+size];need(len(body)==size,"whole original request")
   try:n.exchange(body)
   except api.NativeError:pass
   at+=16+size;frames+=1
 finally:n.close()
 need((directory/"requests.frames.bin").read_bytes()==request and(directory/"responses.frames.bin").read_bytes()==response,"every original wire byte matches fresh replay")
 result=json.loads((directory/"full-owner-replay.json").read_bytes());need(result["status"]=="PASS","every complete original owner matches fresh replay")
 return dict(frames=frames,whole_wire_equal=True,all_owner_raw_equal=True,owner_reads=result["reads"])
def one(case,args):
 backend=args.backend;directory=args.output/"cases"/case["id"];directory.mkdir(parents=True)
 row=dict(id=case["id"],case=case,status="FAIL",observations={},lifetime=dict(status="FAIL"));owned=[];session=None;collector=None;refs=[];original_exchange=None;last_states={}
 def observe(label,t):
  row["observations"][label]=snapshot(t,backend)
  return row["observations"][label]
 try:
  if backend=="native":
   session=A.TensorSession(args.binary,expected_sha256=args.image,trace_directory=directory/"native",timeout=30)
   collector=O.Collector(session.native,directory/"native/owners");session._owner_collector=collector;collector.capture("initialized-client-owner")
   oldwrap=session._wrap
   def wrap(response,*,rankn=False):
    prior=session._tensors.get(response.value);t=oldwrap(response,rankn=rankn)
    if prior is None:owned.append(t)
    return t
   session._wrap=wrap
   original_exchange=session.native.exchange
   def exchange(body,**kwargs):
    before=collector.capture("before-frame-"+str(session.native._completed+1))
    try:return original_exchange(body,**kwargs)
    finally:
     after=collector.capture("after-frame-"+str(session.native._completed));last_states.update(before=before,after=after)
   session.native.exchange=exchange
  context=T.no_grad()if backend=="torch"else A.no_grad()
  if case["mode"]=="factory_no_grad":
   with context:root=make(case,backend,session,owned)
  else:root=make(case,backend,session,owned)
  if backend=="native":collector.bind_root(root._handle)
  observe("root",root)
  if backend=="native":before=collector.capture("before-public-gradient-absence")
  g=root.grad
  row["observations"]["initial_gradient_is_none"]=g is None
  if backend=="native":
   after=collector.capture("after-public-gradient-absence");need(before["raw"]==after["raw"],"absent-gradient entire owner unchanged")
   row["grad_query_readonly"]=True
  row["observations"]["initial_retains_grad"]=root.retains_grad
  if case["mode"]=="view":
   shape=tuple(case["shape"]);step=[];stride=1
   for n in reversed(shape):step.append(stride);stride*=max(n,1)
   step=tuple(reversed(step));view=root.as_strided(shape,step,0)
   if backend=="torch":owned.append(view)
   observe("view",view);row["observations"]["view_gradient_is_none"]=view.grad is None
   row["observations"]["view_retains_grad"]=view.retains_grad
   if backend=="torch":same=root.untyped_storage().data_ptr()==view.untyped_storage().data_ptr()
   else:same=root.metadata().storage_id==view.metadata().storage_id
   row["observations"]["view_shares_storage"]=same
  elif case["mode"]in("ad","view_ad"):
   y=root.as_strided(tuple(case["shape"]),(1,),0)if case["mode"]=="view_ad"else root*2.0
   if backend=="torch":owned.append(y)
   y.retain_grad();observe("retained_nonleaf",y)
   row["observations"]["nonleaf_before_grad_is_none"]=y.grad is None
   loss=y if case["mode"]=="view_ad"else y.sum()
   if backend=="torch"and loss is not y:owned.append(loss)
   observe("loss",loss)
   seed_spec=case.get("backward_seed")
   if seed_spec is None:loss.backward()
   else:
    dtype=getattr(T if backend=="torch"else A,seed_spec["dtype"]);raw=bytes.fromhex(seed_spec["raw_hex"])
    if backend=="torch":
     seed=T.frombuffer(bytearray(raw),dtype=dtype).clone().reshape(seed_spec["shape"]).clone();owned.append(seed)
    else:seed=session.from_bytes(raw,seed_spec["shape"],dtype=dtype,requires_grad=False)
    observe("backward_seed",seed);loss.backward(seed)
   gx,gy=root.grad,y.grad
   need(gx is not None and gy is not None,"actual leaf and retained nonleaf gradients exist")
   if backend=="torch":owned.extend((gx,gy))
   observe("leaf_gradient",gx);observe("nonleaf_gradient",gy)
   row["observations"]["leaf_grad_getter_identity"]=root.grad is gx
   row["observations"]["nonleaf_grad_getter_identity"]=y.grad is gy
   observe("root_after_backward",root);observe("output_after_backward",y)
  elif case["mode"]=="no_grad_output":
   with context:y=root*2.0
   if backend=="torch":owned.append(y)
   observe("no_grad_output",y);row["observations"]["no_grad_output_grad_is_none"]=y.grad is None
  if backend=="native":
   errors=[]
   for opcode in(91,94):
    before=collector.capture("before-malformed-"+str(opcode))
    try:session.native.command(opcode,root._handle,1)
    except A.NativeError as e:status=e.status;need(status!=0,"malformed command refused")
    else:raise AssertionError("malformed public query accepted")
    after=collector.capture("after-malformed-"+str(opcode));need(before["raw"]==after["raw"]and before["record"]["pointer"]==after["record"]["pointer"],"whole owner rollback for malformed query")
    errors.append(dict(opcode=opcode,status=status,all_owner_bytes_rollback=True,pointer_rollback=True))
   row["malformed_refusals"]=errors
  row["status"]="PASS"
 except BaseException as e:row.update(error=dict(type=type(e).__name__,message=str(e),status=getattr(e,"status",None),traceback=traceback.format_exc()))
 finally:
  if backend=="torch":
   refs=[weakref.ref(t)for t in owned];owned.clear()
  elif session is not None:
   try:
    need(session.audit(),"actual full native audit before cleanup")
    handles=sorted(set(t._handle for t in owned))
    for t in reversed(owned):
     if not t._released:t.release()
    need(session.audit(),"actual native audit after all owned releases")
    for handle in handles:
     before=collector.capture("before-revoked-query")
     try:session.native.command(91,handle)
     except A.NativeError as e:need(e.status==1,"released public capability is revoked")
     else:raise AssertionError("released handle accepted")
     after=collector.capture("after-revoked-query");need(before["raw"]==after["raw"],"stale query entire owner rollback")
    if collector.root is None:
     final=collector.capture("factory-failed-final-owner")
     need(final["memory"].live_counts()==[0]*8,"failed literal factory owns no live object")
     collector.index_pin=O.put_json(collector.directory/"index.json",collector.records)
     row["lifetime"]=dict(status="PASS",all_public_handles_revoked=True,owned_wrappers=len(owned),failed_factory_empty_owner=True)
    else:
     total=collector.finish_after_release()
     row["lifetime"]=dict(status="PASS",all_public_handles_revoked=True,owned_wrappers=len(owned),complete_owner=total)
   except BaseException as e:row["lifetime"]=dict(status="FAIL",error=repr(e),traceback=traceback.format_exc());row["status"]="FAIL"
   finally:
    if original_exchange is not None:session.native.exchange=original_exchange
    try:session.close()
    except BaseException as e:row["status"]="FAIL";row["close_error"]=repr(e)
   row["transport"]=json.loads((directory/"native/transport.json").read_bytes())
   if not row["transport"].get("clean_eof")or row["transport"].get("exit_code")!=0:row["status"]="FAIL"
   if(collector.directory/"index.json").exists():
    try:row["replay"]=replay(args.binary,args.image,directory/"replay",directory/"native",A,O)
    except BaseException as e:row.update(status="FAIL",replay_error=repr(e),replay_traceback=traceback.format_exc())
  if backend=="native":put(directory/"RESULT.json",row)
 return row,refs
def main():
 parser=argparse.ArgumentParser();parser.add_argument("--backend",choices=("torch","native"),required=True);parser.add_argument("--cases",type=Path,required=True);parser.add_argument("--output",type=Path,required=True);parser.add_argument("--client",type=Path);parser.add_argument("--binary",type=Path);parser.add_argument("--image");args=parser.parse_args()
 args.output.mkdir(parents=True,exist_ok=False);cases=json.loads(args.cases.read_bytes());global T,A,O
 if args.backend=="torch":
  import torch as T
  info=dict(torch_version=T.__version__,torch_file=T.__file__,torch_init_sha256=sha(Path(T.__file__).read_bytes()),python=sys.executable,actual_proc_exe_sha256=sha(Path("/proc/self/exe").read_bytes()),pid=__import__("os").getpid(),argv=sys.argv)
 else:
  sys.path.insert(0,str(args.client));import heptatorch as A
  sys.path.insert(0,str(Path(__file__).resolve().parent));import owner_observer as O
  need(sha(args.binary.read_bytes())==args.image,"exact new native image");info=dict(native_image_sha256=args.image,python=sys.executable)
 results=[]
 for case in cases:
  row,refs=one(case,args)
  if args.backend=="torch":
   gc.collect();row["lifetime"]=dict(status="PASS"if all(r()is None for r in refs)else"FAIL",actual_weak_refs_dead=all(r()is None for r in refs),objects=len(refs))
   if row["lifetime"]["status"]!="PASS":row["status"]="FAIL"
   put(args.output/"cases"/case["id"]/"RESULT.json",row)
  results.append(row);print(json.dumps(dict(case=case["id"],status=row["status"],error=row.get("error"),lifetime=row["lifetime"]["status"])),flush=True)
 report=dict(schema="heptatorch.public-gradient-query.literal-controls.r44.v1",status="PASS"if all(r["status"]=="PASS"for r in results)else"FAILURES_PRESERVED",backend=args.backend,cases=len(cases),passed=sum(r["status"]=="PASS"for r in results),failed=sum(r["status"]!="PASS"for r in results),info=info,results=results)
 put(args.output/"REPORT.json",report);print(json.dumps({k:report[k]for k in("status","backend","cases","passed","failed")}),flush=True)
 raise SystemExit(0 if report["status"]=="PASS"else 1)
if __name__=="__main__":main()
