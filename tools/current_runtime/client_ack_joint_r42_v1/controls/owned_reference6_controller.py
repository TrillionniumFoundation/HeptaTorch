import hashlib,importlib,json,lzma,os,stat,struct,sys,traceback,types
from pathlib import Path
q=json.load(sys.stdin);F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def bind(p,expected=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(t.is_symlink()for t in(p,*p.parents));b=p.read_bytes();ph={k:str(getattr(s,k))for k in F};assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if expected:assert pin(b)=={k:expected[k]for k in("bytes","sha256")},str(p)
 row={**pin(b),"physical":ph}
 if str(p)in watch:assert watch[str(p)]==row
 watch[str(p)]=row;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return{"path":str(p),**pin(b)}
O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"controller.py",q["controller"].encode());put(O/"request.json",enc(q))
snap=json.loads(bind(q["snapshot"]["path"],q["snapshot"]));C=Path(snap["candidate"])
for name,p in snap["files"].items():bind(C/name,p);assert watch[str(C/name)]==snap["physical"][str(C/name)]
image=q["image"];bind(image["path"],image)
for name,source in q["helpers"].items():put(O/name,source.encode())
helper=bind(q["helper"]["path"],q["helper"]);put(O/"run.py",helper)
BASE=types.ModuleType("client_ack_original_replay");BASE.__file__=str(O/"run.py");sys.modules[BASE.__name__]=BASE;exec(compile(helper,BASE.__file__,"exec"),BASE.__dict__)
OWNER=types.ModuleType("client_ack_original_owner");OWNER.__file__=str(O/"owner_observer.py");sys.modules[OWNER.__name__]=OWNER;exec(compile(q["helpers"]["owner_observer.py"],OWNER.__file__,"exec"),OWNER.__dict__)
runtime=bind(q["runtime"]["path"],q["runtime"]).decode()
for name,record in q["native_functions"].items():
 assert runtime.count(record["source"])==1 and pin(record["source"].encode())=={k:record[k]for k in("bytes","sha256")};put(O/"native-source"/(name+".hepta"),record["source"].encode())
put(O/"inputs-before.json",enc(watch));sys.path.insert(0,str(C/"client"));api=importlib.import_module("heptatorch");results=[]
def err(e):return{"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()}
for dtype_name in("float32","float64"):
 for rank in(2,5,64):
  name=dtype_name+"-rank"+str(rank);D=O/"cases"/name;row={"id":name,"status":"FAIL"};s=None;target=None;owned=[];collector=None;cleanup=[]
  try:
   dtype=getattr(api,dtype_name);shape=(1,)*(rank-1)+(2,)
   s=api.TensorSession(image["path"],expected_sha256=image["sha256"],trace_directory=D/"native")
   collector=OWNER.Collector(s.native,D/"native/owners")
   target=s.from_bytes(struct.pack("<2"+dtype.format,1,2),shape,dtype=dtype,requires_grad=True);owned.append(target);collector.bind_root(target._handle)
   gradient=s.from_bytes(struct.pack("<2"+dtype.format,3,4),shape,dtype=dtype);owned.append(gradient);target.grad=gradient
   bound=collector.capture("bound-cached-gradient-one-public-reference");gm=bound["memory"];index=gm.row(1,gradient._handle)[6];node=OWNER.indexed_node(gm,index);assert node[25]==1
   acquired=s.native.command(91,target._handle);assert acquired==api.Response(91,gradient._handle,b"")
   extra=collector.capture("raw91-adds-one-owned-public-reference");newnode=OWNER.indexed_node(extra["memory"],index);expected=list(node);expected[25]=(1<<32)|2;assert tuple(expected)==newnode
   page=gm.q(4096+(index>>8)*8);at=gm.start+(page&((1<<63)-1))+(index&255)*672+25*8
   assert extra["raw"]==bound["raw"][:at]+struct.pack("<Q",(1<<32)|2)+bound["raw"][at+8:]
   assert all(OWNER.live_rows(gm,k)==OWNER.live_rows(extra["memory"],k)for k in range(1,9))
   s._release_owned_public_reference(gradient._handle,rankn=gradient._rankn)
   balanced=collector.capture("explicit-release-balances-owned-result");assert balanced["raw"]==bound["raw"]
   original=s.native.command;calls=[]
   def command(opcode,*fields):
    try:
     result=original(opcode,*fields);calls.append({"command":[opcode,*fields],"status":0,"response":{"opcode":result.opcode,"value":result.value,"payload_hex":result.payload.hex()}});return result
    except api.NativeError as error:calls.append({"command":[opcode,*fields],"status":error.status});raise
   s.native.command=command
   try:cached=target.grad
   finally:s.native.command=original
   assert cached is gradient and gradient._rankn==target._rankn
   expected_calls=[[91,target._handle],[147,1,5,gradient._handle]]if gradient._rankn else[[91,target._handle],[41,gradient._handle]]
   fallback=(not gradient._rankn and len(calls)==3)
   if fallback:
    expected_calls.append([147,1,5,gradient._handle]);assert calls[1]["status"]==7
   assert [x["command"]for x in calls]==expected_calls
   assert calls[0]["response"]=={"opcode":91,"value":gradient._handle,"payload_hex":""}
   for record in calls[1:]:
    if record["status"]==0:assert record["response"]=={"opcode":record["command"][0],"value":1,"payload_hex":""}
    else:assert fallback and record is calls[1]
   wrapped=collector.capture("public-cached-getter-completely-balanced");assert wrapped["raw"]==bound["raw"]
   assert gradient.to_bytes()==struct.pack("<2"+dtype.format,3,4);assert s.audit()
   row.update(status="PASS",rank=rank,dtype=dtype_name,shape=list(shape),cached_object_identity=True,rankn_marker=gradient._rankn,public_count_before=1,raw91_public_count=2,only_changed_owner_word=at,all84_except_public_count_unchanged=True,all8_tables_unchanged=True,explicit_release_complete_owner_equal=True,cached_getter_complete_owner_equal=True,actual_getter_calls=calls)
  except BaseException as e:row["error"]=err(e)
  finally:
   if s is not None:
    try:
     if target is not None:target.grad=None
    except BaseException as e:cleanup.append(err(e))
    for tensor in reversed(owned):
     try:
      if not tensor._released:tensor.release()
     except BaseException as e:cleanup.append(err(e))
    try:
     assert s.audit()
     for tensor in owned:
      try:s.native.command(96,tensor._handle,4)
      except api.NativeError as e:assert e.status==1
      else:raise AssertionError("released handle still live")
     row["ownership"]=collector.finish_after_release()
    except BaseException as e:cleanup.append(err(e))
    try:s.close()
    except BaseException as e:cleanup.append(err(e))
   else:cleanup.append({"error":"no native session"})
   row["cleanup_errors"]=cleanup
   if cleanup:row["status"]="FAIL"
  try:
   transport=json.loads((D/"native/transport.json").read_text());assert transport["clean_eof"]and transport["exit_code"]==0 and not transport["cleanup_errors"]
   row["transport"]=transport
   row["replayed_frames"]=BASE.replay(Path(image["path"]),image["sha256"],D/"replay",D/"native",OWNER.replay_type(api.NativeSession),api.NativeError);row["full_owner_wire_replay"]=True
  except BaseException as e:row["replay_error"]=err(e);row["status"]="FAIL"
  put(D/"result.json",enc(row));results.append(row);print(json.dumps({"id":name,"status":row["status"],"error":row.get("error")}),flush=True)
for p in list(watch):bind(p)
put(O/"inputs-after.json",enc(watch));passed=sum(r["status"]=="PASS"for r in results)
report={"schema":"heptatorch.client-ack.owned-reference6.r42.v1","status":"PASS_ACTUAL_OWNED91_AND_BALANCED_CACHED_GETTER"if passed==6 else"FAILURES_PRESERVED","cases":6,"passed":passed,"failed":6-passed,"native_sessions":12,"image":image,"client":snap["client"],"native_source_functions":{k:{f:v[f]for f in("bytes","sha256")}for k,v in q["native_functions"].items()},"all_existing_client_getter_and_helpers_unchanged":True,"complete84_and8_tables_and_owner_bytes_observed":True,"all_inputs_bytes_and_nine_fields_unchanged":True,"results":results}
rp=put(O/"REPORT.json",enc(report));print(json.dumps({"status":report["status"],"report":rp}),flush=True);raise SystemExit(0 if passed==6 else 2)
