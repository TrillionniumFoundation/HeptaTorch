#!/usr/bin/env python3
"""Full public version5 frames against fixed actual Torch, using the unchanged source VM."""
import argparse,collections,gc,gzip,hashlib,importlib.util,itertools,json,os,re,resource,signal,struct,sys,time,traceback
from pathlib import Path
MAGIC=3978420459511174216
OLD=(15737580,"9f61ade1f6edbd4fac6da38f5afd55889e5717d413ba7c8b16be10642077604d")
NEW=(15789215,"015469e59111b68db0315fe26f6502682addf93eafcec70f1f54f522bdbe1095")
PROFILE=(56333,"c4c13181021c816c785d9fcbe7bd41f03a56cd2bfafb422e4c9026f8ed890b18")
VM_PIN=(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c")
CASES=(9882,"336cafe7de2197d1eeaf5c922a9c65c116da813a868f65ad2513304b4e80f28e")
REFERENCE=(126034,"c4f94e05cea0bc88ed29ace1bda992782e88ecf2ba64a86a40349f16e899fc0a")
CLOSURE=(408348,"df8e54e3e08bf91fd65e4813d68b6d64ac73689fd7bcb4783312e8f51737bf82")
STEPS=20000000
CHECKED_FIELDS=("dtype","rank","shape","strides","count","version","logical_bits","requires_grad")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.lstat();return{k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def read(p,w):
 need(p.is_absolute()and not p.is_symlink(),"absolute regular input");a=physical(p);b=p.read_bytes();need(physical(p)==a and(len(b),pin(b)["sha256"])==w,"full stable fixed input "+str(p));return b,dict(path=str(p),content=pin(b),physical=a)
def bodies(raw,count):
 matches=list(re.finditer(rb"^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n",raw,re.M));d={m[1].decode():m[0].decode()for m in matches};need(len(matches)==len(d)==count,"whole aggregate population");return d
def forbid(event,args):
 if event in("subprocess.Popen","os.system","os.exec","os.posix_spawn")or event.startswith("socket."):raise PermissionError("HIA source observer cannot spawn or access network")
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in("parent_runtime","package","vm","cases","reference","numeric_closure","output"):ap.add_argument("--"+k,type=Path,required=True)
 ap.add_argument("--case",type=int,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time()
 report=dict(schema="heptatorch.lowprecision-SGD.public-source-overlap12.v1",status="FAIL",case=a.case,observations=[],snapshots=[],files=[],native_HIA_executed=False,Torch_reexecuted=False,unchanged_original_source_VM=True,host_callee_cuts=False,source_constructed_trial_Owner=True,actual_Owner_host_transaction_executed=False,aggregate_cgroup_qualification=False,new_qualification=False,all_reference_fields_claimed=False,reference_checked_fields=list(CHECKED_FIELDS),limits=dict(CPU=90,child_wall=120,outer_wall=150,AS=2147483648,nice=19,VM_steps_per_instance=STEPS))
 called=set();owner=None;current=None
 def emit(name,raw,compressed=False):
  b=gzip.compress(raw,mtime=0)if compressed else raw
  if compressed:need(gzip.decompress(b)==raw,"whole gzip inverse")
  p=a.output/name
  with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
  need(p.read_bytes()==b,"complete output readback");r=dict(path=name,content=pin(b))
  if compressed:r["decoded"]=pin(raw)
  report["files"].append(r);return r
 def trace(m,label,result=None,error=None):
  called.update(m.calls);return dict(label=label,result=result,exception=error,steps=m.steps,calls=dict(m.calls),blocks=[[n,b,k]for(n,b),k in sorted(m.blocks.items())],returns=m.returns,stores=m.stores,store_identity_scope="Original VM store entries have no buffer identity; all four distinct buffers are separately captured before and after.")
 def frame(words,payload=b""):
  need(len(words)==8,"full64-byte record");return struct.pack("<12Q",MAGIC,1,96+len(payload),1,*words)+payload
 def sgd(handle,buffer=0,config=None,version=5,reserved=0,offset=96,payload_length=48):
  payload=struct.pack("<6Q",*(config or spec["configs"]["plain"]))[:payload_length]
  return frame([61130,version,handle,buffer,offset,reserved,0,0],payload)
 def invoke(texts,state,request,label):
  nonlocal current
  current=state;m=V.VM(texts,maximum_steps=STEPS);out=bytearray(256);scratch=bytearray(5056);need(len({id(request),id(out),id(state),id(scratch)})==4,"four disjoint actual buffer objects")
  before=[bytes(x)for x in(request,out,state,scratch)];value=None;error=None
  try:value=m.run("entry",[request,out,state,scratch])
  except Exception as e:error=dict(type=type(e).__name__,message=str(e),hia_stack=getattr(e,"hia_stack",None))
  after=[bytes(x)for x in(request,out,state,scratch)]
  for role,old,new in zip(("request","response","trial-owner","scratch"),before,after):
   emit(label+"."+role+".before.gz",old,True);emit(label+"."+role+".after.gz",new,True)
  row=dict(label=label,result=value,exception=error,reply_words=list(struct.unpack_from("<10Q",out)),state_status=struct.unpack_from("<Q",state)[0],steps=m.steps,all_before=[pin(x)for x in before],all_after=[pin(x)for x in after],complete_trace=emit(label+".complete-trace.json.gz",enc(trace(m,label,value,error)),True))
  report["observations"].append(row);print(json.dumps({k:row[k]for k in("label","result","exception","reply_words","steps")}),flush=True)
  need(before[0]==after[0]and before[3]==after[3],"immutable request and scratch");need(error is None,"complete HIA entry without missing provider or host cut");return row
 def snapshot(texts,state,nodes,label):
  before=bytes(state);m=V.VM(texts,maximum_steps=STEPS);values={}
  for node in nodes:
   p=m.run("dptr",[state,node]);rank=m.run("getw",[state,p]);shape=m.run("rankn_shape_base",[state,node]);strides=m.run("rankn_stride_base",[state,node]);dtype=m.run("tensor_dtype",[state,node]);count=m.run("getw",[state,p+8])
   need(rank<=64 and count<=66 and dtype in(5,6),"exact finite snapshot domain");bits=[]
   for i in range(count):
    address=m.run("u1524_rankn_fill_address",[state,node,i]);need(address!=0,"original independent checked snapshot address");bits.append(m.run("typed_load",[state,address,2]))
   values[str(node)]=dict(node=node,descriptor=p,rank=rank,dtype=dtype,count=count,shape=[m.run("getw",[state,shape+8*i])for i in range(rank)],strides=[m.run("getw",[state,strides+8*i])for i in range(rank)],version=m.run("tversion",[state,node]),handle=m.run("getw",[state,p+192]),requires_grad=bool(m.run("getw",[state,p+32])),logical_bits=bits)
  need(bytes(state)==before and not m.stores,"all snapshot calls read-only")
  emit(label+".snapshot-trace.json.gz",enc(trace(m,label,values)),True);report["snapshots"].append(dict(label=label,values=values));return values
 def compare_snapshot(got,want,label):
  differences=[dict(field=k,actual=got[k],expected=want[k])for k in CHECKED_FIELDS if type(got[k])is not type(want[k])or got[k]!=want[k]]
  report.setdefault("reference_comparisons",[]).append(dict(label=label,checked_fields=list(CHECKED_FIELDS),differences=differences))
  need(not differences,"actual Torch snapshot mismatch "+label+" "+str(differences[:3]))
 def success(row,version=5):
  w=row["reply_words"];need(row["state_status"]==0 and w[3]==w[5]==w[9]==0 and w[4]==61130 and w[8]==version and row["result"]==80,"full public SGD success response")
 def observe(state,label,bnode=None):
  got=snapshot(candidate,state,nodes+([bnode]if bnode else[]),label);want=refrows[label];compare_snapshot(got[str(parameter)],want["parameter"],label+"/parameter");compare_snapshot(got[str(gradient)],want["gradient"],label+"/gradient")
  need((bnode is None)==(want["momentum"]is None),"actual momentum presence")
  if bnode is not None:compare_snapshot(got[str(bnode)],want["momentum"],label+"/momentum")
  return got
 try:
  bound=[];pr,ph=read(a.package/"PROFILE.json",PROFILE);P=json.loads(pr);roles=dict(P["files"])
  for key in("builder","stack_inspector"):need(P[key]["path"]not in roles,"separate package role");roles[P[key]["path"]]=P[key]
  need(len(roles)==112 and {str(p.relative_to(a.package))for p in a.package.rglob("*")if p.is_file()}==set(roles)|{"PROFILE.json"},"all113 exact paths");bound.append(ph)
  for name,w in sorted(roles.items()):
   _,ph=read(a.package/name,(w["bytes"],w["sha256"]));bound.append(ph)
  need(P["source_counts"]==dict(functions=4539,blocks=44723,instructions=210816,units_planned=64),"whole source population")
  oldraw,ph=read(a.parent_runtime,OLD);bound.append(ph);raw,ph=read(a.package/"source82/tools/current_runtime/source/runtime.hepta",NEW)
  vr,vp=read(a.vm,VM_PIN);bound.append(vp);cr,cp=read(a.cases,CASES);bound.append(cp);rr,rp=read(a.reference,REFERENCE);bound.append(rp);nr,np=read(a.numeric_closure,CLOSURE);bound.append(np)
  spec=json.loads(cr);reference=json.loads(rr);need(reference["status"]=="PASS_ACTUAL_FIXED_TORCH_ALL12_LOWP_OVERLAP_STATES_ONLY"and len(reference["cases"])==12,"actual complete12 overlap fixed Torch source")
  case=spec["cases"][a.case];ref=reference["cases"][a.case];need(case["case"]==a.case and ref["spec"]==case,"entire predeclared fixture");refrows={r["label"]:r for r in ref["observations"]};need(len(refrows)==2,"both successive actual reference errors")
  original=bodies(oldraw,4525);candidate=bodies(raw,4539);N=json.loads(nr);need(N["source"]==pin(raw),"numeric whole source binding");providers={}
  for name,row in N["functions"].items():
   text=row["source"];need(pin(text.encode())==row["content"],"full source-owned callee")
   if name in candidate:need(candidate[name]==text,"whole aggregate numeric body")
   else:
    need(row["unit"]=="rng03","only fixed original external numeric unit");providers[name]=text
  need("round_f16"in providers,"full original Half provider");original.update(providers);candidate.update(providers)
  report.update(spec=case,input_bindings_before=bound,source=dict(parent=pin(oldraw),candidate=pin(raw),profile=pin(pr),cases=pin(cr),actual_reference=pin(rr),numeric_closure=pin(nr)),complete_external_provider_bodies=providers)
  vs=importlib.util.spec_from_file_location("original_hia_VM",a.vm);V=importlib.util.module_from_spec(vs);vs.loader.exec_module(V);sys.addaudithook(forbid)
  emit("FIXED_ORIGINAL_VM.py",vr);emit("EXACT_CASE_AND_ACTUAL_REFERENCE.json",enc(dict(case=case,reference=ref)))
  m=V.VM(original,maximum_steps=STEPS);owner=bytearray(139264+m.run("so_state_size",[64,262144]));initial=bytes(owner);need(m.run("init_state",[owner,64,262144])==1,"original Owner state init")
  handles=[];nodes=[];roles=["parameter","gradient"]+(["momentum"]if case["momentum"]is not None else[])
  for role in roles:
   words=[case["dtype"],case["rank"],0,len(case[role]["storage_bits"])]+case["shape"]+case[role]["strides"];geo=struct.pack("<"+"Q"*len(words),*words);data=struct.pack("<"+"H"*len(case[role]["storage_bits"]),*case[role]["storage_bits"]);wire=geo+data
   emit("fixture."+role+".wire.gz",wire,True);node=m.run("rankn_create_from_wire",[wire,owner,0,len(geo),len(geo),len(data),0]);need(node!=0 and m.run("getw",[owner,0])==0,"whole original rankN constructor "+role);handle=m.run("rankn_created_result",[owner,node,node]);need(handle!=0,"original public handle")
   if role=="parameter":need(m.run("u1524_rankn_leaf_enable",[owner,handle])==handle,"original leaf enable")
   handles.append(handle);nodes.append(node)
  parameter,gradient=nodes[:2];ph,gh=handles[:2];mh=handles[2]if len(handles)>2 else 0;report["fixture"]=dict(nodes=nodes,handles=handles,roles=roles,owner=pin(bytes(owner)))
  emit("fixture.initial-owner.gz",initial,True);emit("fixture.complete-owner.gz",bytes(owner),True);emit("fixture.complete-trace.json.gz",enc(trace(m,"original fixture",report["fixture"])),True);del m;gc.collect();baseline=bytes(owner)
  got=snapshot(candidate,owner,nodes,"initial")
  for role,node in zip(roles,nodes):compare_snapshot(got[str(node)],ref["initial"][role],"initial/"+role)
  owner=bytearray(baseline);r=invoke(candidate,owner,frame([92,ph,gh,0,0,0,0,0]),"public92-gradient-assignment");need(r["state_status"]==0 and r["reply_words"][3]==r["reply_words"][5]==0,"real public92 assignment")
  m=V.VM(candidate,maximum_steps=STEPS);need(m.run("gradient_binding",[owner,parameter])==gradient and not m.stores,"same real gradient node");emit("gradient-binding.trace.gz",enc(trace(m,"gradient binding",gradient)),True);assigned=bytes(owner)
  po=bytearray(assigned);co=bytearray(assigned);old=invoke(original,po,sgd(ph,mh,spec["configs"]["overlap"],version=4),"parent-version4-lowp-refusal");new=invoke(candidate,co,sgd(ph,mh,spec["configs"]["overlap"],version=4),"candidate-version4-lowp-refusal")
  for key in("result","exception","reply_words","state_status","all_before","all_after"):need(old[key]==new[key],"all old version4 observables "+key)
  need(old["reply_words"][3]in(7,9)and bytes(po)==bytes(co),"old lowp refusal exact")
  state=bytearray(assigned)
  for label in("first-error","second-error"):
   row=invoke(candidate,state,sgd(ph,mh,spec["configs"]["overlap"]),label);w=row["reply_words"]
   need(row["result"]==80 and row["state_status"]==0 and w[3]==w[5]==w[6]==0 and w[4]==61130 and w[7]==16 and w[8]==5 and w[9]==611304,"exact committed version5 semantic error envelope")
   got=snapshot(candidate,state,nodes,label);want=refrows[label]
   for role,node in zip(roles,nodes):compare_snapshot(got[str(node)],want[role],label+"/"+role)
   need((case["momentum"]is None)==(want["momentum"]is None),"new momentum remains unpublished on error")
   need(want["exception"]["type"]=="RuntimeError"and"more than one element"in want["exception"]["message"]and want["existing_buffer_identity_retained"]and want["gradient_identity_retained"],"actual corresponding Torch exception and object identities")
   audit=invoke(candidate,state,frame([53,0,0,0,0,0,0,0]),label+"-public53-audit");q=audit["reply_words"]
   need(audit["state_status"]==0 and q[3]==q[5]==0 and q[4]==53 and q[6]==1,"full public Owner audit after retained error state")
  need(len(report["observations"])==7,"all seven fixed overlap and original-refusal public frames")
  need(called<=set(candidate)|set(original),"no unresolved imported callee or host substitution")
  after=[]
  for before in bound:
   b,now=read(Path(before["path"]),(before["content"]["bytes"],before["content"]["sha256"]));need(now==before,"complete input after-read and physical identity");after.append(now)
  report["input_bindings_after"]=after;report["status"]="PASS_PUBLIC_LOWP_OVERLAP12_CASE_FIXED_TORCH_AND_OWNER_AUDIT_ONLY"
 except BaseException as e:
  report["failure"]=dict(type=type(e).__name__,message=str(e),hia_stack=getattr(e,"hia_stack",None),traceback=traceback.format_exc())
  if current is not None:emit("failure.current-trial-owner.gz",bytes(current),True)
 finally:
  report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,source_functions_executed=sorted(called),configured_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),configured_AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0))
  if report["status"].startswith("PASS_")and(report["CPU_seconds"]>90 or report["wall_seconds"]>120):report["semantic_status"]=report["status"];report["status"]="FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND"
  rb=enc(report);(a.output/"REPORT.json").write_bytes(rb);print(json.dumps(dict(status=report["status"],case=a.case,frames=len(report["observations"]),CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"],failure=report.get("failure"),report=pin(rb))),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())

