#!/usr/bin/env python3
"""Unchanged full HIA VM: original/candidate Adam state admission, actual buffers and failures."""
import copy,gc,gzip,hashlib,importlib.util,json,os,re,resource,signal,struct,sys,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE=Path("/workspace/library-files/heptatorch-execution-cp175")
OLD=BASE/"source/materialized-layout-on-control-flow-v1/actual-v1/package/source82/tools/current_runtime/source/runtime.hepta"
PACKAGE=ROOT/"source-v1/package"
VM=BASE/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py"
PINS={OLD:(15863089,"88f4da161e3c179e31072d55d199d7c8fec517155cd20f66a85f43c6b8a0ba81"),PACKAGE/"source82/tools/current_runtime/source/runtime.hepta":(15863856,"76a721789847af543e218545cbe4a002e5c5cef87e158b4045d0641c184fda0f"),PACKAGE/"PROFILE.json":(112504,"8b7b23dc4ee7101dcbd566e1267f2fb6c4ae36acc17b6bf79103ad73d6fb82cf"),VM:(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c")}
STEPS=20_000_000
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.lstat();return{k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def read(p,w=None):
 a=physical(p);b=p.read_bytes();need(not p.is_symlink()and physical(p)==a and len(b)==a["st_size"],"whole physical input")
 if w is not None:need((len(b),pin(b)["sha256"])==tuple(w),"fixed input "+str(p))
 return b,dict(path=str(p),content=pin(b),physical=a)
def bodies(raw):
 ms=list(re.finditer(rb"^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n",raw,re.M));d={m[1].decode():m[0].decode()for m in ms};need(len(ms)==len(d)==4540,"complete actual4540 source bodies");return d
def packet(words,payload=b"",versioned=True):
 need(len(words)==8,"full public command record")
 return (b"HTOPT067"if versioned else b"HTORCH03")+struct.pack("<3Q",1,96+len(payload),int(versioned))+struct.pack("<8Q",*words)+payload
def create_request(handle,ams):
 defaults=struct.pack("<5d3Q",0.001,0.9,0.999,1e-8,0.0,ams,0,0)
 group=struct.pack("<11Q",1,1,0,*([0]*8))+struct.pack("<Q",handle)
 return packet([71,1,96,160,0,0,0,0],defaults+group)
def state_request(handle,mode,slots):
 return packet([77,handle,0,0,mode,96 if mode==5 else 0,0,0],struct.pack("<4Q",*slots)if mode==5 else b"")
def forbid(event,args):
 if event in("subprocess.Popen","os.system","os.exec","os.posix_spawn")or event.startswith("socket."):raise PermissionError("original VM cannot execute native or network")
def main():
 out=ROOT/"model-v1";out.mkdir(exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)))
 def expired(*unused):raise TimeoutError("original120-second complete Adam source VM cohort")
 signal.signal(signal.SIGALRM,expired);signal.alarm(120);start,cpu=time.monotonic(),time.process_time()
 r=dict(status="FAIL",schema="heptatorch.adam-rankn.state.original-VM.v1",native_executed=False,Torch_executed=False,original_VM_unchanged=True,host_callee_cuts=False,Owner_host_transaction_executed=False,full_Owner_qualification=False,aggregate_cgroup_qualification=False,limits=dict(CPU_seconds=90,wall_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,steps_per_VM=STEPS),files=[],observations=[],cases=[])
 bound=[];called=set();active_owner=None;V=None
 def emit(name,b,compressed=False):
  raw=gzip.compress(b,mtime=0)if compressed else b
  if compressed:need(gzip.decompress(raw)==b,"complete gzip inverse")
  p=out/name
  with p.open("xb")as f:need(f.write(raw)==len(raw),"whole original output");f.flush()
  need(p.read_bytes()==raw,"whole output reread")
  row=dict(path=name,content=pin(raw))
  if compressed:row["decoded"]=pin(b)
  r["files"].append(row);return row
 def trace(m,label,value,error):
  called.update(m.calls)
  return dict(label=label,result=value,exception=error,steps=m.steps,calls=dict(m.calls),blocks=[[n,b,k]for(n,b),k in sorted(m.blocks.items())],returns=m.returns,stores=m.stores,store_scope="Unmodified original VM store entries omit buffer identity; each distinct buffer is separately saved in full.")
 def invoke(texts,state,request,label,target=None,extra=None):
  nonlocal active_owner
  active_owner=state;m=V.VM(texts,maximum_steps=STEPS);response=bytearray(256);scratch=bytearray(5056)
  buffers=[request,response,state,scratch];need(len({id(x)for x in buffers})==4,"four disjoint buffers")
  before=[bytes(x)for x in buffers];value=None;error=None
  try:value=m.run(target,[state]+extra)if target else m.run("entry",buffers)
  except Exception as e:error=dict(type=type(e).__name__,message=str(e),hia_stack=getattr(e,"hia_stack",None))
  after=[bytes(x)for x in buffers];detail=trace(m,label,value,error)
  for role,a,b in zip(("request","response","trial-owner","scratch"),before,after):
   emit(label+"."+role+".before.gz",a,True);emit(label+"."+role+".after.gz",b,True)
  row=dict(label=label,target=target or"entry",arguments=extra,result=value,exception=error,state_status=struct.unpack_from("<Q",state)[0]if len(state)>=8 else None,reply_words=list(struct.unpack_from("<10Q",response)),all_before=[pin(x)for x in before],all_after=[pin(x)for x in after],trace=emit(label+".complete-trace.json.gz",enc(detail),True),steps=m.steps)
  r["observations"].append(row);need(before[0]==after[0]and before[3]==after[3],"request/scratch unchanged")
  return row,after,detail
 def public_success(x,opcode):
  row=x[0];w=row["reply_words"]
  need(row["exception"]is None and row["state_status"]==0 and w[3]==w[5]==0 and w[4]==opcode,"complete source public success")
  if opcode==77:need(w[6]==1 and w[7]==0,"native77 success value/payload")
 def equal_observation(a,b):
  for k in("result","exception","state_status","reply_words","all_before","all_after"):need(a[0][k]==b[0][k],"full original/candidate observable "+k)
  for k in("calls","returns","stores"):need(a[2][k]==b[2][k],"original full VM event population/order "+k)
 def scalar(texts,state,fn,args):
  m=V.VM(texts,maximum_steps=STEPS);before=bytes(state);value=m.run(fn,[state]+args);need(bytes(state)==before and not m.stores,"read-only fixture identity helper");called.update(m.calls);return value
 try:
  loaded={}
  for p,w in PINS.items():loaded[p],row=read(p,w);bound.append(row)
  profile=json.loads(loaded[PACKAGE/"PROFILE.json"]);need(profile["source_counts"]==dict(functions=4540,blocks=44498,instructions=210301,units_planned=64),"candidate population")
  roles=dict(profile["files"])
  for key in("builder","stack_inspector"):need(profile[key]["path"]not in roles,"separate tool");roles[profile[key]["path"]]=profile[key]
  need(len(roles)==112 and {str(p.relative_to(PACKAGE))for p in PACKAGE.rglob("*")if p.is_file()}==set(roles)|{"PROFILE.json"},"all113 source roles")
  for name,w in sorted(roles.items()):
   _,row=read(PACKAGE/name,(w["bytes"],w["sha256"]));bound.append(row)
  before=bodies(loaded[OLD]);after=bodies(loaded[PACKAGE/"source82/tools/current_runtime/source/runtime.hepta"])
  need({n for n in before if before[n]!=after[n]}=={"adam_public_state_command_r46_v1","adam_public_state_bind_r46_v1","adam_public_state_tensor_r46_v1"},"only actual three changed bodies")
  s=importlib.util.spec_from_file_location("original_HIA_VM",VM);V=importlib.util.module_from_spec(s);s.loader.exec_module(V);sys.addaudithook(forbid)
  r["input_bindings_before"]=bound;emit("ORIGINAL_SOURCE_VM.py",loaded[VM])
  emit("PREDECLARED_MODEL.json",enc(dict(ranks=[4,5],amsgrad=[0,1],operations=["old-new-initialize","old-new-bind","repeat-candidate-bind","old-new-valid-state-tensor"],high_rank_negatives=["wrong-shape","nonscalar-step","parameter-alias","F64-state","changed-incarnation","rank65","truncated-owner","zero-handle"],limits=r["limits"])))
  for rank in(4,5):
   label="rank%d"%rank;case=dict(rank=rank,status="FAIL",configurations=[]);r["cases"].append(case)
   m=V.VM(before,maximum_steps=STEPS);owner=bytearray(139264+m.run("so_state_size",[64,262144]));initial=bytes(owner);need(m.run("init_state",[owner,64,262144])==1,"original Owner init")
   shape=[1]*(rank-1)+[2];wrong_shape=[1]*(rank-2)+[2,1];handles={};nodes={};descriptors={}
   specs=[("parameter",shape,[1065353216,3221225472],0),("gradient",shape,[1048576000,3196059648],0),("step",[],[0],0),("average",shape,[0,0],0),("square",shape,[0,0],0),("maximum",shape,[0,0],0),("wrong_shape",wrong_shape,[0,0],0),("F64",shape,[0,0],4)]
   for role,sh,bits,dtype in specs:
    strides=[];stride=1
    for size in reversed(sh):strides.insert(0,stride);stride*=size
    geo=struct.pack("<"+"Q"*(4+2*len(sh)),dtype,len(sh),0,len(bits),*sh,*strides);data=struct.pack("<"+("I"if dtype==0 else"Q")*len(bits),*bits);wire=geo+data
    node=m.run("rankn_create_from_wire",[wire,owner,0,len(geo),len(geo),len(data),0]);need(node!=0 and m.run("getw",[owner,0])==0,"whole original constructor "+role)
    handle=m.run("rankn_created_result",[owner,node,node]);need(handle!=0,"public handle")
    if role=="parameter":need(m.run("u1524_rankn_leaf_enable",[owner,handle])==handle,"original F32 leaf")
    nodes[role]=node;handles[role]=handle;descriptors[role]=m.run("dptr",[owner,node]);emit(label+"."+role+".wire.gz",wire,True)
   emit(label+".fixture-initial-owner.gz",initial,True);emit(label+".fixture-complete-owner.gz",bytes(owner),True);emit(label+".fixture-complete-trace.json.gz",enc(trace(m,label+"-fixture",dict(nodes=nodes,handles=handles,descriptors=descriptors),None)),True);del m;gc.collect()
   case["fixture"]=dict(shape=shape,nodes=nodes,handles=handles,descriptors=descriptors,owner=pin(bytes(owner)))
   assignment=invoke(before,owner,packet([92,handles["parameter"],handles["gradient"],0,0,0,0,0],versioned=False),label+"-public92")
   public_success(assignment,92);need(assignment[0]["reply_words"][6]==1,"real public92 gradient assignment");case["gradient_assignment"]=assignment[0]["label"];case["assigned_owner"]=pin(bytes(owner))
   for ams in(0,1):
    tag=label+"-ams%d"%ams;created=bytearray(owner);creation=invoke(before,created,create_request(handles["parameter"],ams),tag+"-create")
    public_success(creation,71);handle=creation[0]["reply_words"][6];need(handle!=0,"original optimizer handle")
    slots=[handles["step"],handles["average"],handles["square"],handles["maximum"]if ams else 0];config=dict(amsgrad=ams,optimizer_handle=handle,slots=slots,operations=[]);case["configurations"].append(config)
    for mode in(6,5):
     request=state_request(handle,mode,slots);old_state=bytearray(created);new_state=bytearray(created)
     a=invoke(before,old_state,request,tag+"-mode%d-old"%mode);b=invoke(after,new_state,request,tag+"-mode%d-new"%mode)
     if rank<=4:public_success(a,77);public_success(b,77);equal_observation(a,b)
     else:
      need(a[0]["exception"]is None and a[0]["reply_words"][3]==9 and a[0]["state_status"]==9,"old high-rank refusal");public_success(b,77)
     config["operations"].append(dict(mode=mode,old=a[0]["label"],new=b[0]["label"],old_status=a[0]["reply_words"][3],new_status=b[0]["reply_words"][3],low_rank_all_buffers_and_original_events_equal=rank<=4))
     if mode==5:
      counts0={role:scalar(after,new_state,"getw",[descriptors[role]+312])for role in("parameter","step","average","square","maximum")}
      repeat=invoke(after,new_state,request,tag+"-repeat-bind");public_success(repeat,77);counts1={role:scalar(after,new_state,"getw",[descriptors[role]+312])for role in counts0}
      need(counts0==counts1,"repeat same-identity state binding has no extra private retain");config["same_identity_rebind"]=dict(label=repeat[0]["label"],before=counts0,after=counts1)
   target="adam_public_state_tensor_r46_v1";a=invoke(before,bytearray(owner),b"",label+"-valid-tensor-old",target,[handles["average"],nodes["parameter"],1]);b=invoke(after,bytearray(owner),b"",label+"-valid-tensor-new",target,[handles["average"],nodes["parameter"],1])
   if rank<=4:need(a[0]["result"]==b[0]["result"]==nodes["average"],"valid low-rank state");equal_observation(a,b)
   else:need(a[0]["result"]==0 and a[0]["state_status"]==9 and b[0]["result"]==nodes["average"]and b[0]["state_status"]==0 and b[1][2]==bytes(owner),"high-rank success with complete Owner unchanged")
   if rank==5:
    damaged=[]
    for name,offset,value in(("changed-incarnation",320,2),("rank65",0,65)):
     state=bytearray(owner);address=scalar(before,state,"object_address",[descriptors["average"]+offset]);need(address+8<=len(state),"actual physical mutation address");struct.pack_into("<Q",state,address,value);damaged.append((name,state,[handles["average"],nodes["parameter"],1]))
    negatives=[("wrong-shape",bytearray(owner),[handles["wrong_shape"],nodes["parameter"],1]),("nonscalar-step",bytearray(owner),[handles["average"],nodes["parameter"],0]),("parameter-alias",bytearray(owner),[handles["parameter"],nodes["parameter"],1]),("F64-state",bytearray(owner),[handles["F64"],nodes["parameter"],1])]+damaged+[("truncated-owner",bytearray(owner[:139280]),[handles["average"],nodes["parameter"],1]),("zero-handle",bytearray(owner),[0,nodes["parameter"],1])]
    case["negatives"]=[]
    for name,state,args in negatives:
     a=invoke(before,bytearray(state),b"",label+"-"+name+"-old",target,args);b=invoke(after,bytearray(state),b"",label+"-"+name+"-new",target,args)
     for k in("result","exception","state_status","all_before","all_after"):need(a[0][k]==b[0][k],"whole invalid-state/first-trap outcome "+name+"/"+k)
     need(b[0]["exception"]is not None or b[0]["result"]==0,"invalid state rejected");case["negatives"].append(dict(name=name,old=a[0]["label"],new=b[0]["label"],complete_outcome_equal=True,first_trap_equal=a[0]["exception"]==b[0]["exception"]))
   case["status"]="PASS_SOURCE_STATE_ADMISSION_AND_FIXED_REFUSALS";print(json.dumps(dict(rank=rank,status=case["status"],observations=len(r["observations"]))),flush=True)
  need(len(r["cases"])==2 and all(c["status"].startswith("PASS_")for c in r["cases"])and len(r["cases"][1]["negatives"])==8,"whole two-rank/eight-negative cohort")
  need(called<=set(before)|set(after),"no missing provider or host callee cut");final=[]
  for x in bound:
   _,row=read(Path(x["path"]),(x["content"]["bytes"],x["content"]["sha256"]));need(row==x,"full physical inputs unchanged");final.append(row)
  r.update(input_bindings_after=final,whole_source_inputs_unchanged=True,actual_callees=sorted(called),status="PASS_ORIGINAL_VM_ADAM_STATE_LOW4_HIGH5_AND_8_NEGATIVES")
  need(time.process_time()-cpu<=90 and time.monotonic()-start<120,"actual whole original budget")
 except BaseException as e:
  r["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
  if active_owner is not None:emit("failure.last-actual-owner.gz",bytes(active_owner),True)
 finally:
  signal.alarm(0);r.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start);emit("REPORT.json",enc(r));print(json.dumps({k:r.get(k)for k in("status","CPU_seconds","wall_seconds","failure")}),flush=True)
 return int(r["status"]!="PASS_ORIGINAL_VM_ADAM_STATE_LOW4_HIGH5_AND_8_NEGATIVES")
if __name__=="__main__":raise SystemExit(main())
