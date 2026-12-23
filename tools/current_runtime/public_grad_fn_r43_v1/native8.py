#!/usr/bin/env python3
"""Exercise actual native Node identity, borrowed references and released handles."""
import argparse,gc,hashlib,importlib,json,os,stat,struct,sys,traceback,types,weakref
from pathlib import Path
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(x,message):
 if not x:raise AssertionError(message)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,indent=2,sort_keys=True)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete output readback")
def error(e):return {"type":type(e).__name__,"message":str(e),"native_status":getattr(e,"status",None),"traceback":traceback.format_exc()}
def read(p,watched):
 a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular input")
 b=p.read_bytes();z=p.lstat();physical={k:str(getattr(z,k))for k in FIELDS}
 need(physical=={k:str(getattr(a,k))for k in FIELDS},"stable input")
 row={**pin(b),"physical":physical};need(str(p)not in watched or watched[str(p)]==row,"complete byte and nine-field identity");watched[str(p)]=row;return b
def refuses(kind,action,label):
 try:action()
 except kind as e:return {"type":type(e).__name__,"message":str(e)}
 raise AssertionError(label)
def stale(api,session,handle):
 try:session.native.command(96,handle,5)
 except api.NativeError as e:
  need(e.status==1,"released query5 handle returns status1");return {"status":e.status,"message":str(e)}
 raise AssertionError("released query5 handle survived")
def observe(api,session,case,helper):
 dtype=getattr(api,case["dtype"]);values=[1.,-2.,.5,4.,2.,-1.]
 payload=struct.pack("<6"+("f"if case["dtype"]=="float32"else"d"),*values)
 leaf=session.from_bytes(payload,(2,3),dtype=dtype,requires_grad=True)
 need(leaf.grad_fn is None,"tracked leaf has no grad_fn")
 def make(parent):
  if case["operation"]=="as_strided":return parent.as_strided((2,3),(3,1),0)
  if case["operation"]=="transpose":return parent.transpose(0,1)
  if case["operation"]=="permute":return parent.permute(1,0)
  return parent.clone()
 value=make(leaf);before=helper.snapshot(value);node=value.grad_fn
 need(node is not None and node.name()==case["name"] and type(node).__name__==case["name"],"exact native ABI Node name")
 identity=node._identity;description=node._description
 for unused in range(32):need(value.grad_fn is node,"held Node returns same object on every query")
 need(helper.snapshot(value)==before and session.audit(),"Node inspection preserves Tensor bytes and native ownership")
 forbidden=[refuses(AttributeError,lambda:setattr(node,"_identity",(0,0,0)),"Node fields writable"),
            refuses(AttributeError,lambda:delattr(node,"_description"),"Node fields deletable"),
            refuses(TypeError,lambda:type(node)((1,1,1),(1,1,1)),"direct public Node construction accepted")]
 leaf_handle=leaf._handle;leaf.release();parent_refusal=stale(api,session,leaf_handle)
 need(value.grad_fn is node and helper.snapshot(value)==before,"Node query and Tensor survive public parent release")
 value_handle=value._handle;value.release();value_refusal=stale(api,session,value_handle)
 released_getter=refuses(RuntimeError,lambda:value.grad_fn,"released Tensor getter accepted")
 need(node.name()==case["name"] and node._identity==identity and node._description==description,"held immutable Node survives public Tensor release")
 other_leaf=session.from_bytes(payload,(2,3),dtype=dtype,requires_grad=True);other=make(other_leaf);other_node=other.grad_fn
 need(other_node is not node and other_node._identity!=identity,"new native generation cannot reuse a held Node identity")
 need(other.grad_fn is other_node,"new held Node uses weak cache identity")
 old_ref,new_ref=weakref.ref(node),weakref.ref(other_node);del node;del other_node;gc.collect()
 need(old_ref()is None and new_ref()is None,"session cache does not own Node wrappers")
 renewed=other.grad_fn;need(renewed.name()==case["name"],"Node can be queried after weak wrapper collection")
 need(session.audit(),"complete native ownership audit after repeated query and collection")
 return {"name":case["name"],"before":before,"repeat_queries":32,"native_node_identity":list(identity),"native_description":list(description),
 "held_node_read_only":forbidden,"parent_release_refusal":parent_refusal,"value_release_refusal":value_refusal,
 "released_getter":released_getter,"weak_cache_collected_both_wrappers":True,"new_generation_distinct":True,
 "query_does_not_publish_tensor_owner":True}

def main():
 parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 for k in("repository","client","binary","output"):parser.add_argument("--"+k,type=Path,required=True)
 parser.add_argument("--expected-image-sha256",required=True);args=parser.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"unoptimized isolated python -I -S -B")
 need(all(getattr(args,k).is_absolute()for k in("repository","client","binary","output")),"all paths absolute")
 R,C,B,O=args.repository.resolve(strict=True),args.client.resolve(strict=True),args.binary.resolve(strict=True),args.output.absolute()
 O.mkdir(parents=True,exist_ok=False);watched={}
 read(Path(__file__).resolve(),watched);image=pin(read(B,watched));need(image["sha256"]==args.expected_image_sha256,"explicit actual native image")
 I=R/"tools/current_runtime/public_grad_fn_r43_v1/after-index.json";index_raw=read(I,watched)
 need(pin(index_raw)=={"bytes":1786,"sha256":"848b7ee4cdad34f02f4f79bcfbcf9b7a98290bb1ceed5574d8472c4239032196"},"fixed complete candidate index")
 client=json.loads(index_raw);need(len(client)==14 and set(p.name for p in(C/"heptatorch").iterdir())==set(client),"exact 14 modules")
 for name,expected in client.items():need(pin(read(C/"heptatorch"/name,watched))==expected,"complete candidate module bytes")
 helper_path=R/"tools/current_runtime/rankn_f64_regression_r41_v1/run.py";raw=read(helper_path,watched)
 need(pin(raw)=={"bytes":19219,"sha256":"acd6f6503d21d0a7022eb996cc4498fa51096211455e12fb29560cb1a39af80b"},"fixed original replay helper")
 helper=types.ModuleType("gradfn_original_lifetime_replay");helper.__file__=str(helper_path);exec(compile(raw,str(helper_path),"exec"),helper.__dict__)
 sys.path.insert(0,str(C));api=importlib.import_module("heptatorch")
 names={"as_strided":"AsStridedBackward0","transpose":"TransposeBackward0","permute":"PermuteBackward0","clone":"CloneBackward0"}
 cases=[{"id":dtype+"-"+operation,"dtype":dtype,"operation":operation,"name":name}for dtype in("float32","float64")for operation,name in names.items()]
 put(O/"plan.json",enc(cases));put(O/"inputs-before.json",enc(watched));put(O/"request.json",enc({"argv":sys.argv,"image":image,"client":client}))
 rows=[]
 for case in cases:
  D=O/"cases"/case["id"];row={"case":case,"status":"FAIL"};session=None;owned=[];original=None;errors=[];revoked=set()
  try:
   session=api.TensorSession(B,expected_sha256=args.expected_image_sha256,trace_directory=D/"native",timeout=15);original=session._wrap
   def wrap(response,*,rankn=False):
    previous=session._tensors.get(response.value);value=original(response,rankn=rankn)
    if previous is None:owned.append(value)
    return value
   session._wrap=wrap;row["observation"]=observe(api,session,case,helper);row["status"]="PASS"
  except BaseException as e:row["error"]=error(e)
  finally:
   def cleanup(label,fn):
    try:fn()
    except BaseException as e:errors.append({"step":label,**error(e)})
   if session is not None:
    cleanup("audit_before",lambda:need(session.audit(),"audit before release"))
    for tensor in reversed(owned):
     if not tensor._released:cleanup("release_"+str(tensor._handle),tensor.release)
    cleanup("audit_after",lambda:need(session.audit(),"audit after release"))
    for handle in sorted({t._handle for t in owned}):
     def revoke(handle=handle):stale(api,session,handle);revoked.add(handle)
     cleanup("revoke_"+str(handle),revoke)
    session._wrap=original;cleanup("close",session.close)
   else:errors.append({"step":"creation","message":"no usable native session"})
   row["lifetime"]={"status":"PASS"if not errors else"FAIL","owned_wrappers":len(owned),"all_public_handles_revoked":revoked=={t._handle for t in owned},"errors":errors}
   if errors:row["status"]="FAIL"
  try:
   transport=json.loads((D/"native/transport.json").read_bytes());need(transport["clean_eof"]and transport["exit_code"]==0,"native EOF and exit");row["transport"]=transport
  except BaseException as e:row["transport_error"]=error(e);row["status"]="FAIL"
  try:
   row["replayed_frames"]=helper.replay(B,args.expected_image_sha256,D/"replay",D/"native",api.NativeSession,api.NativeError)
   transport=json.loads((D/"replay/transport.json").read_bytes());need(transport["clean_eof"]and transport["exit_code"]==0,"replay EOF and exit");row["wire_replay"]=True;row["replay_transport"]=transport
  except BaseException as e:row["wire_replay"]=False;row["replay_error"]=error(e);row["status"]="FAIL"
  put(D/"result.json",enc(row));rows.append(row);print(json.dumps({"id":case["id"],"status":row["status"],"life":row["lifetime"]["status"],"wire":row["wire_replay"]}),flush=True)
 for p in list(watched):read(Path(p),watched)
 put(O/"inputs-after.json",enc(watched));passed=sum(r["status"]=="PASS"for r in rows)
 report={"schema":"heptatorch.public-grad-fn-native-lifetime8.r43.v1","status":"PASS"if passed==8 else"FAILURES_PRESERVED","cases":8,"passed":passed,"failed":8-passed,"image":image,"client":client,"runner":pin(Path(__file__).read_bytes()),"all_inputs_unchanged":True,"inputs":pin((O/"inputs-after.json").read_bytes()),
 "lifetime_passed":sum(r["lifetime"]["status"]=="PASS"for r in rows),"wire_replay_passed":sum(r["wire_replay"]for r in rows),
 "rank_scope":"rank2; native grad_fn rankN and Mul support explicitly remain separate blockers","original_numerical_populations_rewritten":False,
 "results":[{"id":r["case"]["id"],"status":r["status"],"error":r.get("error")}for r in rows]}
 put(O/"report.json",enc(report));print(json.dumps({k:report[k]for k in("status","cases","passed","failed","lifetime_passed","wire_replay_passed")}),flush=True)
 return 0 if passed==8 else 2
if __name__=="__main__":raise SystemExit(main())
