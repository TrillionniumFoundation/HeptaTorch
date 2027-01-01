#!/usr/bin/env python3
"""Unchanged full HIA VM: original/candidate Adam state admission, actual buffers and failures."""
import copy,gc,gzip,zlib,hashlib,importlib.util,json,os,re,resource,signal,struct,sys,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE=Path("/workspace/library-files/heptatorch-execution-cp175")
OLD=BASE/"source/materialized-layout-on-control-flow-v1/actual-v1/package/source82/tools/current_runtime/source/runtime.hepta"
PACKAGE=ROOT/"source-v2/package"
VM=BASE/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py"
FIXTURE_ROOT=BASE/"owner/adam-rankn-state-v1/model-v1"
FIXTURE_REPORT=FIXTURE_ROOT/"REPORT.json"
FIXTURE_CONTROL=FIXTURE_ROOT.parent/"CHECK_ORIGINAL_VM_STATE.v1.py"
PINS={OLD:(15863089,"88f4da161e3c179e31072d55d199d7c8fec517155cd20f66a85f43c6b8a0ba81"),PACKAGE/"source82/tools/current_runtime/source/runtime.hepta":(15866145,"82680f16700731ccdfaebd9afce0e22f7c8a23275be26f7e25e0158864c62ec9"),PACKAGE/"PROFILE.json":(112541,"49044f3246ad975c8efd72cc3aeb78c779807814f3460f0e3cd061504c6793db"),VM:(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c")}
PINS[FIXTURE_REPORT]=(241313,"908c22995119b0b1c30e72bb8764d6267a0767ecd484191e8b66aa265c927a81")
PINS[FIXTURE_CONTROL]=(15303,"d0d9ea9069a4f31ab61e97236b0146389b6d3cab126f7ccdfdec59d8ed8adba9")
REFERENCE_VM_REPORT=ROOT/"model-v2/REPORT.json"
PINS[REFERENCE_VM_REPORT]=(535041,"ae1b55a969f361652e036ef11a514cc07820dc926b98753e83f5ea8e22ae1963")
STEPS=20_000_000
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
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
 out=ROOT/"model-v3";out.mkdir(exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)))
 def expired(*unused):raise TimeoutError("original120-second complete Adam source VM cohort")
 signal.signal(signal.SIGALRM,expired);signal.alarm(120);start,cpu=time.monotonic(),time.process_time()
 r=dict(status="FAIL",schema="heptatorch.adam-rankn.state.original-VM.v3",native_executed=False,Torch_executed=False,original_VM_unchanged=True,host_callee_cuts=False,fixture_construction_reexecuted=False,fixture_origin="Frozen complete V1 original-VM construction, fully CRC/EOF/SHA checked",arbitrary_malformed_Owner_first_trap_qualification=False,Owner_host_transaction_executed=False,full_Owner_qualification=False,aggregate_cgroup_qualification=False,limits=dict(CPU_seconds=90,wall_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,steps_per_VM=STEPS),files=[],observations=[],cases=[])
 bound=[];called=set();readonly_allowed=set();parse_cache={};active_owner=None;V=None
 def emit(name,b,compressed=False):
  raw=gzip.compress(b,compresslevel=1,mtime=0)if compressed else b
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
 def model(texts):
  need(time.process_time()<=90 and time.monotonic()-start<120,"same original per-cohort limits before next invocation")
  m=V.VM(texts,maximum_steps=STEPS);m.parsed=dict(parse_cache.setdefault(id(texts),{}));return m
 def retain_parser_cache(texts,m):
  saved=parse_cache[id(texts)]
  for name,body in m.parsed.items():
   if name in saved:need(saved[name]==body,"original parsed body is immutable")
   saved[name]=body
 def invoke(texts,state,request,label,target=None,extra=None):
  nonlocal active_owner
  active_owner=state;m=model(texts);response=bytearray(256);scratch=bytearray(5056)
  buffers=[request,response,state,scratch];need(len({id(x)for x in buffers})==4,"four disjoint buffers")
  before=[bytes(x)for x in buffers];value=None;error=None
  try:value=m.run(target,[state]+extra)if target else m.run("entry",buffers)
  except Exception as e:error=dict(type=type(e).__name__,message=str(e),hia_stack=getattr(e,"hia_stack",None))
  retain_parser_cache(texts,m);after=[bytes(x)for x in buffers];detail=trace(m,label,value,error)
  for role,a,b in zip(("request","response","trial-owner","scratch"),before,after):
   emit(label+"."+role+".before.gz",a,True);emit(label+"."+role+".after.gz",b,True)
  row=dict(label=label,target=target or"entry",arguments=extra,result=value,exception=error,state_status=struct.unpack_from("<Q",state)[0]if len(state)>=8 else None,reply_words=list(struct.unpack_from("<10Q",response)),all_before=[pin(x)for x in before],all_after=[pin(x)for x in after],trace=emit(label+".complete-trace.json.gz",enc(detail),True),steps=m.steps)
  r["observations"].append(row);need(before[0]==after[0]and before[3]==after[3],"request/scratch unchanged")
  expected=reference_observations[label]
  for key in row:
   if key!="trace":need(row[key]==expected[key],"whole original V2 observation unchanged "+label+"/"+key)
  packed,prior=read(REFERENCE_VM_REPORT.parent/expected["trace"]["path"],(expected["trace"]["content"]["bytes"],expected["trace"]["content"]["sha256"]));bound.append(prior);dec=zlib.decompressobj(31);decoded=dec.decompress(packed)+dec.flush()
  need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and pin(decoded)==expected["trace"]["decoded"],"whole original V2 trace CRC/EOF/SHA")
  need(json.loads(decoded)==json.loads(enc(detail)),"complete original V2 trace object exact; every call/block/return/store/error retained")
  r.setdefault("complete_trace_comparisons",[]).append(dict(label=label,old_trace=expected["trace"],new_trace=row["trace"],all_trace_fields_type_and_value_exact=True))
  return row,after,detail
 def public_success(x,opcode):
  row=x[0];w=row["reply_words"]
  need(row["exception"]is None and row["state_status"]==0 and w[3]==w[5]==0 and w[4]==opcode,"complete source public success")
  if opcode==77:need(w[6]==1 and w[7]==0,"native77 success value/payload")
 def equal_observation(a,b):
  for k in("result","exception","state_status","reply_words","all_before","all_after"):need(a[0][k]==b[0][k],"full original/candidate observable "+k)
  need(a[2]["stores"]==b[2]["stores"],"complete ordered original writes unchanged")
  delta={n:b[2]["calls"].get(n,0)-a[2]["calls"].get(n,0)for n in set(a[2]["calls"])|set(b[2]["calls"])}
  need(all(v>=0 and(n in readonly_allowed or v==0)for n,v in delta.items()),"only explicit read-prefix call additions")
  original=a[2]["returns"];at=0;added=[]
  for event in b[2]["returns"]:
   if at<len(original)and event==original[at]:at+=1
   else:need(event["function"]in readonly_allowed,"all additional returns belong to unchanged read-prefix providers");added.append(event)
  need(at==len(original),"complete original return sequence preserved in order")
  counts={}
  for x in added:counts[x["function"]]=counts.get(x["function"],0)+1
  need({n:v for n,v in delta.items()if v}==counts,"complete extra call/return population")
  r.setdefault("low_rank_trace_relations",[]).append(dict(old=a[0]["label"],new=b[0]["label"],whole_four_buffers_equal=True,whole_ordered_writes_equal=True,original_returns_order_preserved=True,additional_readonly_call_counts=counts,full_original_call_trace_equal=not added))
 def scalar(texts,state,fn,args):
  m=model(texts);before=bytes(state);value=m.run(fn,[state]+args);retain_parser_cache(texts,m);need(bytes(state)==before and not m.stores,"read-only fixture identity helper");called.update(m.calls);return value
 try:
  loaded={}
  for p,w in PINS.items():loaded[p],row=read(p,w);bound.append(row)
  profile=json.loads(loaded[PACKAGE/"PROFILE.json"]);need(profile["source_counts"]==dict(functions=4540,blocks=44503,instructions=210323,units_planned=64),"candidate population")
  roles=dict(profile["files"])
  for key in("builder","stack_inspector"):need(profile[key]["path"]not in roles,"separate tool");roles[profile[key]["path"]]=profile[key]
  need(len(roles)==112 and {str(p.relative_to(PACKAGE))for p in PACKAGE.rglob("*")if p.is_file()}==set(roles)|{"PROFILE.json"},"all113 source roles")
  for name,w in sorted(roles.items()):
   _,row=read(PACKAGE/name,(w["bytes"],w["sha256"]));bound.append(row)
  before=bodies(loaded[OLD]);after=bodies(loaded[PACKAGE/"source82/tools/current_runtime/source/runtime.hepta"])
  need({n for n in before if before[n]!=after[n]}=={"adam_public_state_command_r46_v1","adam_public_state_bind_r46_v1","adam_public_state_tensor_r46_v1"},"only actual three changed bodies")
  s=importlib.util.spec_from_file_location("original_HIA_VM",VM);V=importlib.util.module_from_spec(s);s.loader.exec_module(V);sys.addaudithook(forbid)
  todo=["rankn_previous_public_node","dptr","r43_local_getw_scan3920v1_26"]
  while todo:
   name=todo.pop()
   if name in readonly_allowed:continue
   readonly_allowed.add(name);f=V.parse(before[name])
   todo.extend(i[4]["function"]for block in f["blocks"].values()for i in block["code"]if i[0]=="op"and i[2]=="call")
  resource_failed_reference=json.loads(loaded[REFERENCE_VM_REPORT])
  need(len(resource_failed_reference["observations"])==46 and resource_failed_reference["failure"]["message"]=="actual whole original budget"and resource_failed_reference["CPU_seconds"]>90,"preserved actual full46 functional/resource-failed identity")
  reference_observations={x["label"]:x for x in resource_failed_reference["observations"]}
  r["resource_failed_reference"]=pin(loaded[REFERENCE_VM_REPORT]);r["resource_failed_reference_inherited"]=False
  frozen_report=json.loads(loaded[FIXTURE_REPORT]);need(frozen_report["status"]=="FAIL"and len(frozen_report["observations"])==21,"complete retained failed V1 provenance")
  frozen_files={x["path"]:x for x in frozen_report["files"]}
  def fixture_file(name):
   w=frozen_files[name];packed,row=read(FIXTURE_ROOT/name,(w["content"]["bytes"],w["content"]["sha256"]));bound.append(row);d=zlib.decompressobj(31);decoded=d.decompress(packed)+d.flush()
   need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(decoded)==w["decoded"],"complete original fixture gzip CRC/EOF and decoded pin");return packed,decoded
  r["input_bindings_before"]=bound;emit("ORIGINAL_SOURCE_VM.py",loaded[VM])
  emit("PREDECLARED_MODEL.json",enc(dict(ranks=[5,4],amsgrad=[0,1],mode_order=[5,6],fixture_source_report=pin(loaded[FIXTURE_REPORT]),fixture_reexecuted=False,operations=["old-new-initialize","old-new-bind","repeat-candidate-bind","old-new-valid-state-tensor"],high_rank_negatives=["wrong-shape","nonscalar-step","parameter-alias","F64-state","changed-incarnation","rank65","truncated-owner","zero-handle"],limits=r["limits"])))
  for rank in(5,4):
   label="rank%d"%rank;case=dict(rank=rank,status="FAIL",configurations=[]);r["cases"].append(case)
   prior=next(c for c in frozen_report["cases"]if c["rank"]==rank)
   need(set(prior["fixture"]["handles"])=={"parameter","gradient","step","average","square","maximum","wrong_shape","F64"},"complete original eight-tensor fixture")
   packed,decoded=fixture_file(label+".fixture-complete-owner.gz")
   need(pin(decoded)==prior["fixture"]["owner"],"complete previously executed original fixture body")
   owner=bytearray(decoded);shape=prior["fixture"]["shape"];handles=prior["fixture"]["handles"];nodes=prior["fixture"]["nodes"];descriptors=prior["fixture"]["descriptors"]
   emit(label+".fixture-complete-owner.gz",packed)
   for name in("fixture-initial-owner.gz","fixture-complete-trace.json.gz"):
    packed,decoded=fixture_file(label+"."+name);emit(label+"."+name,packed)
   for role in handles:
    packed,decoded=fixture_file(label+"."+role+".wire.gz");emit(label+"."+role+".wire.gz",packed)
   case["fixture"]=prior["fixture"];case["fixture_origin"]="Exact captured original88f4 V1 construction; rechecked whole compressed and decoded bodies; construction not reexecuted."
   assignment=invoke(before,owner,packet([92,handles["parameter"],handles["gradient"],0,0,0,0,0],versioned=False),label+"-public92")
   public_success(assignment,92);need(assignment[0]["reply_words"][6]==1,"real public92 gradient assignment");case["gradient_assignment"]=assignment[0]["label"];case["assigned_owner"]=pin(bytes(owner))
   for ams in(0,1):
    tag=label+"-ams%d"%ams;created=bytearray(owner);creation=invoke(before,created,create_request(handles["parameter"],ams),tag+"-create")
    public_success(creation,71);handle=creation[0]["reply_words"][6];need(handle!=0,"original optimizer handle")
    slots=[handles["step"],handles["average"],handles["square"],handles["maximum"]if ams else 0];config=dict(amsgrad=ams,optimizer_handle=handle,slots=slots,operations=[]);case["configurations"].append(config)
    for mode in(5,6):
     request=state_request(handle,mode,slots);old_state=bytearray(created);new_state=bytearray(created)
     a=invoke(before,old_state,request,tag+"-mode%d-old"%mode);b=invoke(after,new_state,request,tag+"-mode%d-new"%mode)
     if rank<=4:public_success(a,77);public_success(b,77);equal_observation(a,b)
     else:
      need(a[0]["exception"]is None and a[0]["reply_words"][3]==9 and a[0]["state_status"]==9,"old high-rank refusal");public_success(b,77)
     config["operations"].append(dict(mode=mode,old=a[0]["label"],new=b[0]["label"],old_status=a[0]["reply_words"][3],new_status=b[0]["reply_words"][3],low_rank_all_buffers_and_ordered_writes_equal=rank<=4))
     if mode==5:
      counts0={role:scalar(after,new_state,"getw",[descriptors[role]+312])for role in("parameter","step","average","square","maximum")}
      repeat=invoke(after,new_state,request,tag+"-repeat-bind");public_success(repeat,77);counts1={role:scalar(after,new_state,"getw",[descriptors[role]+312])for role in counts0}
      need(counts0==counts1,"repeat same-identity state binding has no extra private retain");config["same_identity_rebind"]=dict(label=repeat[0]["label"],before=counts0,after=counts1)
   target="adam_public_state_tensor_r46_v1";a=invoke(before,bytearray(owner),b"",label+"-valid-tensor-old",target,[handles["average"],nodes["parameter"],1]);b=invoke(after,bytearray(owner),b"",label+"-valid-tensor-new",target,[handles["average"],nodes["parameter"],1])
   if rank<=4:need(a[0]["result"]==b[0]["result"]==nodes["average"],"valid low-rank state");equal_observation(a,b)
   else:need(a[0]["result"]==0 and a[0]["state_status"]==7 and b[0]["result"]==nodes["average"]and b[0]["state_status"]==0 and b[1][2]==bytes(owner),"high-rank success with complete Owner unchanged")
   if rank==5:
    damaged=[]
    for name,offset,value in(("changed-incarnation",320,2),("rank65",0,65)):
     state=bytearray(owner);address=scalar(before,state,"object_address",[descriptors["average"]+offset]);need(address+8<=len(state),"actual physical mutation address");struct.pack_into("<Q",state,address,value);damaged.append((name,state,[handles["average"],nodes["parameter"],1]))
    negatives=[("wrong-shape",bytearray(owner),[handles["wrong_shape"],nodes["parameter"],1]),("nonscalar-step",bytearray(owner),[handles["average"],nodes["parameter"],0]),("parameter-alias",bytearray(owner),[handles["parameter"],nodes["parameter"],1]),("F64-state",bytearray(owner),[handles["F64"],nodes["parameter"],1])]+damaged+[("truncated-owner",bytearray(owner[:139280]),[handles["average"],nodes["parameter"],1]),("zero-handle",bytearray(owner),[0,nodes["parameter"],1])]
    case["negatives"]=[]
    for name,state,args in negatives:
     a=invoke(before,bytearray(state),b"",label+"-"+name+"-old",target,args);b=invoke(after,bytearray(state),b"",label+"-"+name+"-new",target,args)
     need(a[0]["all_before"]==b[0]["all_before"],"same full malformed input")
     if name in("wrong-shape","changed-incarnation"):
      need(a[0]["exception"]is None and b[0]["exception"]is None and a[0]["result"]==b[0]["result"]==0,"both complete high-rank refusals")
      need(a[0]["state_status"]==7 and b[0]["state_status"]==9,"old unsupported-rank refusal versus new metadata/shape refusal")
      need(a[1][:2]==b[1][:2]and a[1][3]==b[1][3]and a[1][2][8:]==b[1][2][8:],"only the classified error word may differ")
     else:
      for k in("result","state_status","all_after"):need(a[0][k]==b[0][k],"complete retained refusal buffers "+name+"/"+k)
      ae,be=a[0]["exception"],b[0]["exception"]
      need((ae is None)==(be is None),"same trap presence")
      if ae is not None:need(ae["type"]==be["type"]and ae["message"]==be["message"]and ae["hia_stack"][-1:]==be["hia_stack"][-1:],"same original bounds fault class and leaf provider")
     need(b[0]["exception"]is not None or b[0]["result"]==0,"invalid state rejected")
     case["negatives"].append(dict(name=name,old=a[0]["label"],new=b[0]["label"],old_error=a[0]["state_status"],new_error=b[0]["state_status"],complete_outcome_equal=all(a[0][k]==b[0][k]for k in("result","exception","state_status","all_after")),complete_original_exception_equal=a[0]["exception"]==b[0]["exception"],original_and_new_raw_traces_preserved=True))
   case["status"]="PASS_SOURCE_STATE_ADMISSION_AND_FIXED_REFUSALS";print(json.dumps(dict(rank=rank,status=case["status"],observations=len(r["observations"]))),flush=True)
  need(len(r["cases"])==2 and all(c["status"].startswith("PASS_")for c in r["cases"])and len(next(c for c in r["cases"]if c["rank"]==5)["negatives"])==8,"whole two-rank/eight-negative cohort")
  need(called<=set(before)|set(after),"no missing provider or host callee cut");final=[]
  for x in bound:
   _,row=read(Path(x["path"]),(x["content"]["bytes"],x["content"]["sha256"]));need(row==x,"full physical inputs unchanged");final.append(row)
  parser_records=[]
  for texts in(before,after):
   for name,body in sorted(parse_cache[id(texts)].items()):
    need(body==V.parse(texts[name]),"complete original parser regeneration for every cached body")
    parser_records.append(dict(source="before"if texts is before else"after",function=name,source_pin=pin(texts[name].encode()),complete_parsed_body=pin(enc(body))))
  need(len(r.get("complete_trace_comparisons",[]))==46,"all46 full original trace relations")
  r.update(input_bindings_after=final,whole_source_inputs_unchanged=True,actual_callees=sorted(called),parse_cache_records=parser_records,original_VM_source_and_execution_methods_unchanged=True,compression_change_only_transport=True)
  need(time.process_time()<=90 and time.monotonic()-start<120,"actual whole original budget")
  r["status"]="PASS_ORIGINAL_VM_ADAM_STATE_LOW4_HIGH5_AND_8_NEGATIVES"
 except BaseException as e:
  r["status"]="FAIL"
  r["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
  if active_owner is not None:emit("failure.last-actual-owner.gz",bytes(active_owner),True)
 finally:
  signal.alarm(0);r.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start);emit("REPORT.json",enc(r));print(json.dumps({k:r.get(k)for k in("status","CPU_seconds","wall_seconds","failure")}),flush=True)
 return int(r["status"]!="PASS_ORIGINAL_VM_ADAM_STATE_LOW4_HIGH5_AND_8_NEGATIVES")
if __name__=="__main__":raise SystemExit(main())
