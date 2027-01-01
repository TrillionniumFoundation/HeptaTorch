#!/usr/bin/env python3
"""Original HIA VM only: exact held-view counters and captured public Adam second step."""
import copy,gzip,hashlib,importlib.util,json,os,re,resource,signal,struct,sys,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE=Path("/workspace/library-files/heptatorch-execution-cp175")
PINS={
"VM":(BASE/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py",7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
"old":(BASE/"owner/adam-rankn-state-v2/source-v2/package/source82/tools/current_runtime/source/runtime.hepta",15866145,"82680f16700731ccdfaebd9afce0e22f7c8a23275be26f7e25e0158864c62ec9"),
"new":(ROOT/"source-v1/package/source82/tools/current_runtime/source/runtime.hepta",15866473,"1a6deacae0e4afced837b2d96103f342c76c7d407fa5114b2f9ea5bd03ed08ad"),
"profile":(ROOT/"source-v1/package/PROFILE.json",117916,"24c83e28bfa78c678497aa6a199e3e54317bc6c7e15c5d76be35f56ecbcb8740"),
"source_report":(ROOT/"source-v1/REPORT.json",169167,"f22b02b56f1ad4fe31f0f3784894875531cf95b2e5db5051b1da59cfff333eaf"),
"lifecycle":(ROOT/"diagnostic-v2/REPORT.json",239137,"07c2ddc84fc6c84f73cfd43dbc47238e44cf1c53b4db00cf0c4aa65aa95faf21"),
"pre":(ROOT/"diagnostic-v1/native-before-failed-bind.owner.gz",3158,"3e369aa972b4122c516876ca8708a51b64f1ea9b287565ba16179dd8f602456d"),
"request":(ROOT/"diagnostic-v1/failed-bind.request.body",128,"97bd0745d23bbd7f765b72ec11797fa42297671c445b0069645a074a52fe6ec8"),
"reference":(BASE/"precision/adam-rankn-client-v1/actual-reference28-v1/result/REPORT.json",2613812,"95882f070b24b3b6cd5631157ab184b22b4c6d8a752101b8f9bad93d7334fb5e"),
"memory":(BASE/"owner/native-sgd28-49ca-local-v1/frozen/observer-basis/original/memory.py",1031,"b667dcc5b3537372621acc4b88ccc3f4c61c0bf8b8fe8f489c3bcce754b6f9c3")}
BASIS_SHA="9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f"
LIMITS=dict(CPU_seconds=90,wall_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,VM_steps_per_observation=20000000)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def nine(p):
 s=p.lstat();return {k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def module(p,name):
 sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def main():
 out=ROOT/"model-v1";out.mkdir(exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)))
 def expire(*unused):raise TimeoutError("original120 whole-model wall bound")
 signal.signal(signal.SIGALRM,expire);signal.alarm(120);started,cpu=time.monotonic(),time.process_time()
 r=dict(schema="heptatorch.adam-held-view.original-VM-v1",status="FAIL",limits=LIMITS,source_VM_executed=True,native_executed=False,Torch_executed=False,original_VM_unchanged=True,host_callee_cuts=False,aggregate_cgroup_qualification=False,full_SOURCE_admission=False,arbitrary_Owner_qualification=False,files=[],observations=[],count_timeline=[],mutations=[],public_sequence=[])
 watched={};loaded={};cache={"old":{},"new":{}};proof=[]
 def bound():
  need(time.monotonic()-started<120 and time.process_time()-cpu<=90,"original whole cohort CPU/wall bounds")
 def read(p,w=None):
  p=Path(p);n=nine(p);b=p.read_bytes();need(not p.is_symlink()and nine(p)==n and n["st_size"]==len(b),"whole stable input entity")
  q=pin(b)
  if w is not None:need((q["bytes"],q["sha256"])==tuple(w),"fixed whole input "+str(p))
  row=dict(path=str(p),physical=n,content=q)
  if str(p)in watched:need(row==watched[str(p)],"unchanged repeated input")
  else:watched[str(p)]=row
  return b
 def emit(name,b,compressed=False):
  original=b
  if compressed:b=gzip.compress(b,compresslevel=1,mtime=0);need(gzip.decompress(b)==original,"complete inverse gzip")
  p=out/name;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only evidence");f.flush()
  need(p.read_bytes()==b,"whole output reread")
  q=dict(path=name,content=pin(b))
  if compressed:q["decoded"]=pin(original)
  r["files"].append(q);return q
 try:
  for k,(p,n,h)in PINS.items():loaded[k]=read(p,(n,h))
  basis=PINS["memory"][0].with_name("basis-half-native.py");bb=read(basis);need(pin(bb)["sha256"]==BASIS_SHA,"original physical reader complete basis")
  V=module(PINS["VM"][0],"whole_original_VM");M=module(PINS["memory"][0],"original_memory")
  parse=lambda b:{m[1].decode():m[0].decode()for m in re.finditer(rb"^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n",b,re.M)}
  texts={k:parse(loaded[k])for k in("old","new")}
  changed={n for n in texts["old"]if texts["old"][n]!=texts["new"].get(n)}
  need(set(texts["old"])==set(texts["new"])and len(texts["new"])==4540 and changed=={"owned_rankn_adam_counts","owned_rankn_adam_basic"},"exact4540 and only two bodies")
  r["changed_functions"]=sorted(changed)
  def descriptor(b,node):
   m=M.Memory(bytes(b));q=m.q(4096+(node>>8)*8);need(q>>63==1,"tagged original descriptor page")
   at=m.start+(q&((1<<63)-1))+(node&255)*672;need(0<node<m.q(8)and at<=len(b)-672,"whole original descriptor bounds")
   return at,struct.unpack_from("<84Q",b,at),m
  def run(flavor,name,owner,values,label,entry=False):
   bound();owner=bytearray(owner);m=V.VM(texts[flavor],maximum_steps=20000000);m.parsed=cache[flavor]
   response=bytearray(256);scratch=bytearray(5056);original=bytes(owner);result=None;error=None
   try:
    if entry:result=m.run("entry",[bytes(values),response,owner,scratch])
    elif name=="owned_rankn_adam_counts":
     address=m.run("dptr",[owner,values[0]]);result=m.run(name,[owner,address])
    else:result=m.run(name,[owner,*values])
   except Exception as e:error=dict(type=type(e).__name__,message=str(e),hia_stack=getattr(e,"hia_stack",None))
   row=dict(label=label,flavor=flavor,function=name,result=result,error=error,steps=m.steps,before=pin(original),after=pin(bytes(owner)),state_status=struct.unpack_from("<Q",owner)[0]if len(owner)>=8 else None,complete_trace=dict(calls=dict(m.calls),blocks=[[f,l,c]for(f,l),c in sorted(m.blocks.items())],returns=m.returns,stores=m.stores))
   if entry:
    row["request"]=pin(bytes(values));row["response"]=pin(bytes(response));row["scratch"]=pin(bytes(scratch));row["reply_status"]=struct.unpack_from("<Q",response,24)[0]
   proof.append(row)
   return row,owner,response,scratch
  def observation(flavor,name,owner,values,label,expected,unchanged=True):
   row,after,reply,scratch=run(flavor,name,owner,values,label)
   need(row["error"]is None and (row["result"]==expected if type(expected)is int else bool(row["result"])==expected),"actual originalVM predicate "+label)
   if unchanged:need(after==owner and not row["complete_trace"]["stores"],"read-only whole predicate "+label)
   r["observations"].append({k:v for k,v in row.items()if k!="complete_trace"});return row
  L=json.loads(loaded["lifecycle"]);need(L["status"]=="PASS_CAPTURED_EXISTING_STEP2_LIFECYCLE_PREFIX"and len(L["per_frame_owners"])==125,"actual full125 native source observations")
  snapshots={}
  for item in L["per_frame_owners"]:
   f=item["file"];p=ROOT/"diagnostic-v2"/f["path"];b=read(p,(f["content"]["bytes"],f["content"]["sha256"]));raw=gzip.decompress(b);need(pin(raw)==f["decoded"],"complete actual Owner gzip CRC/EOF/pin")
   frame=item["frame"];snapshots[frame]=raw;record=dict(frame=frame,opcode=item["opcode"],Owner=pin(raw),nodes=[])
   for node in(8,9):
    at,w,mm=descriptor(raw,node)
    vals={str(o):w[o//8]for o in(0,32,40,88,208,312,320,336,400,576,600,640,648,656,664)}
    legacy=int(w[208//8]==w[88//8]+w[312//8]+w[400//8])
    for flavor,expect in(("old",legacy),("new",1)):observation(flavor,"owned_rankn_adam_counts",raw,[node],"%s-count-%d-node%d"%(flavor,frame,node),expect)
    record["nodes"].append(dict(node=node,fields=vals,old_exact=bool(legacy),new_exact=True))
   r["count_timeline"].append(record)
  need(sorted(snapshots)==list(range(95,220)),"complete ordered125 frames")
  for frame in(95,119,125,131,167,181,198,218):
   raw=snapshots[frame]
   for node in(8,9):
    _,w,_=descriptor(raw,node);held=w[600//8]
    for flavor in("old","new"):observation(flavor,"private_tensor",raw,[node,w[320//8]],"%s-private-%d-node%d"%(flavor,frame,node),flavor=="new"or held==0)
  pre=gzip.decompress(loaded["pre"]);need(pre==snapshots[218],"captured native pre-state equals whole frame218 Owner")
  at,w,mm=descriptor(pre,8)
  changes=[("total-too-small",208,0),("total-too-large",208,2),("held-missing",600,0),("held-excess",600,2),("held-over-u32",600,4294967296),("private-unmatched",312,1),("audit-without-private",336,1),("graph-unmatched",88,1),("gradient-unmatched",400,1),("dead",304,0),("incarnation-zero",320,0),("dtype-F64",576,4),("rank65",0,65),("wrong-self",64,9),("wrong-data",16,w[2]+4),("wrong-storage",216,descriptor(pre,9)[1][216//8]),("wrong-version",224,descriptor(pre,9)[1][224//8]),("bad-highrank-magic",96,0),("root-is-view",640,9),("view-flag",408,1),("kind-clone",40,17),("requires-leaf-with-held",32,1)]
  for label,offset,value in changes:
   bad=bytearray(pre);struct.pack_into("<Q",bad,at+offset,value)
   for flavor in("old","new"):
    rr=observation(flavor,"private_tensor",bad,[8,w[320//8]],flavor+"-mutation-"+label,False,False)
    need(rr["error"]is None,"structured rejection, no hidden model escape")
   r["mutations"].append(dict(label=label,node=8,offset=offset,value=value,whole_before=pin(bytes(bad)),old_reject=True,new_reject=True))
  # The actual complete entry, with all original HIA callees and unmodified four-buffer protocol.
  reference=json.loads(loaded["reference"]);case=reference["cases"][2];need(case["case"]==2 and case["label"]=="Adam-ordinary-rank5","fixed case2 numeric oracle")
  def state(b,node):
   at,w,memory=descriptor(b,node);storage=memory.row(2,w[216//8]);version=memory.row(3,w[224//8])
   start=memory.start+storage[2];data=bytes(b[start:start+storage[3]]);need(len(data)==storage[3]and len(data)%4==0,"whole F32 storage bytes")
   v=V.VM(texts["new"],maximum_steps=20000000);v.parsed=cache["new"];sb=v.run("rankn_shape_base",[b,node]);st=v.run("rankn_stride_base",[b,node])
   shape=[v.run("getw",[b,sb+8*i])for i in range(w[0])];strides=[v.run("getw",[b,st+8*i])for i in range(w[0])]
   words=list(struct.unpack("<"+"I"*(len(data)//4),data));count=w[1];logical=[]
   for k in range(count):
    off=w[232//8]//4;q=k
    for size,stride in reversed(list(zip(shape,strides))):off+=(q%size)*stride;q//=size
    logical.append(words[off])
   return dict(dtype=w[576//8],rank=w[0],shape=shape,strides=strides,storage_offset=w[232//8]//4,count=count,storage_nbytes=len(data),storage_words=words,logical_bits=logical,version=version[2],requires_grad=bool(w[32//8]),is_leaf=w[40//8]==0)
  def compare_states(b,stage):
   expected=next(x for x in case["stages"]if x["label"]==stage)
   checks=[]
   for role,node in(("parameter",3),("step",7),("exp_avg",8),("exp_avg_sq",9)):
    observed=state(b,node);want=expected[role]if role=="parameter"else expected["state"][role]
    need(observed==want,"fixed Torch entire "+stage+"/"+role)
    checks.append(dict(role=role,node=node,observed=observed,reference=want,equal=True))
   return checks
  r["initial_actual_state_comparison"]=compare_states(bytearray(pre),"step1")
  current=bytearray(pre);request=loaded["request"];handle=struct.unpack_from("<Q",request,40)[0]
  def public(label,body,expected=0):
   nonlocal current
   emit(label+".before.owner.gz",bytes(current),True);row,after,response,scratch=run("new","entry",current,body,label,True)
   emit(label+".request.bin",bytes(body));emit(label+".after.owner.gz",bytes(after),True);emit(label+".response.bin",bytes(response));emit(label+".scratch.gz",bytes(scratch),True)
   r["public_sequence"].append({k:v for k,v in row.items()if k!="complete_trace"})
   need(row["error"]is None and row["reply_status"]==expected and row["state_status"]==expected,"actual public originalVM "+label)
   current=after;return row
  public("new-bind-existing-views",request)
  for node in(8,9):
   _,nw,_=descriptor(current,node);need(nw[208//8]==2 and nw[312//8]==1 and nw[600//8]==1,"bind preserves exact view/private holds")
  # Make subsequent original HTOPT067 records from the captured record, changing only documented opcode and clearing mode payload.
  def opt(op):
   body=bytearray(request[:96]);struct.pack_into("<Q",body,16,96);struct.pack_into("<8Q",body,32,op,handle,0,0,0,0,0,0);return bytes(body)
  public("new-second-numeric-step",opt(72))
  r["second_numeric_state_comparison"]=compare_states(current,"step2")
  public("new-drop-after-second-step",opt(78))
  for node in(8,9):
   _,nw,_=descriptor(current,node);need(nw[208//8]==1 and nw[312//8]==0 and nw[600//8]==1,"drop releases only private while view holds stay live")
  # Original public53 wire from the fully captured successful native frame198.
  old_requests=PINS["lifecycle"][0].parent/"native-transport/requests.frames.bin";stream=read(old_requests);at_stream=0;frames=[]
  while at_stream<len(stream):
   need(stream[at_stream:at_stream+8]==b"HTOWNR01","whole prefix wire magic");n=struct.unpack_from("<Q",stream,at_stream+8)[0];wire=stream[at_stream:at_stream+16+n];need(pin(wire)==L["frames"][len(frames)]["request"],"every entire original frame bound");frames.append(wire[16:]);at_stream+=16+n
  need(at_stream==len(stream)and len(frames)==219,"whole captured original219 requests")
  audit=frames[197];need(audit[:8]==b"HTORCH03"and struct.unpack_from("<Q",audit,32)[0]==53,"actual public53 command")
  public("new-public53-after-second-step",audit)
  # Wrong count fields still reject the whole command, preserving complete state/reply/scratch against original source.
  for label,offset,value in changes[:8]:
   bad=bytearray(pre);struct.pack_into("<Q",bad,at+offset,value)
   oldrow,oldo,oldr,olds=run("old","entry",bad,request,"old-public-"+label,True)
   newrow,newo,newr,news=run("new","entry",bad,request,"new-public-"+label,True)
   need(oldrow["error"]==newrow["error"]is None and oldrow["reply_status"]==newrow["reply_status"]==9 and oldo==newo and oldr==newr and olds==news,"complete malformed public buffers equal "+label)
   r["mutations"].append(dict(label="complete-public-"+label,old_reject9=True,new_reject9=True,whole_owner_reply_scratch_equal=True))
  # Complete original cached parser reconstruction; no substituted functions or instructions.
  parsed={}
  for flavor in("old","new"):
   for n,ast in cache[flavor].items():need(ast==V.parse(texts[flavor][n]),"every cached original AST exact")
   parsed[flavor]=sorted(cache[flavor])
  r["original_AST_cache_validated"]=parsed
  emit("COMPLETE_ORIGINAL_VM_TRACES.json.gz",enc(proof),True)
  r["all_inputs_before"]=list(watched.values())
  for p,q in list(watched.items()):read(Path(p),(q["content"]["bytes"],q["content"]["sha256"]))
  r["all_inputs_after_equal"]=True
  bound();r["status"]="PASS_EXACT_VIEW_HOLDS_AND_PUBLIC_SECOND_STEP"
 except BaseException as e:
  r["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
  if proof and not (out/"COMPLETE_ORIGINAL_VM_TRACES.json.gz").exists():emit("COMPLETE_ORIGINAL_VM_TRACES.json.gz",enc(proof),True)
 finally:
  signal.alarm(0);r.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-started,observed_RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)),observed_nice=os.nice(0))
  emit("REPORT.json",enc(r));print(json.dumps({k:r.get(k)for k in("status","CPU_seconds","wall_seconds","failure")}),flush=True)
 return int(r["status"]!="PASS_EXACT_VIEW_HOLDS_AND_PUBLIC_SECOND_STEP")
if __name__=="__main__":raise SystemExit(main())
