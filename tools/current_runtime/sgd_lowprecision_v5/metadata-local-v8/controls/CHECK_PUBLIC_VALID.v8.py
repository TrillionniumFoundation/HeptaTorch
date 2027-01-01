#!/usr/bin/env python3
"""Ordinary valid version5 tensor calls against fixed actual Torch; separate v8 cohort."""
import argparse,collections,gc,gzip,hashlib,importlib.util,itertools,json,os,re,resource,signal,struct,sys,time,traceback
from pathlib import Path
MAGIC=3978420459511174216
OLD=(15737580,"9f61ade1f6edbd4fac6da38f5afd55889e5717d413ba7c8b16be10642077604d")
NEW=(15800068,"944ef40aff613b22b1c8e215c95dd2bb4c425e31f7741dc41c28c9d299051beb")
NUMERIC_PARENT=dict(bytes=15794403,sha256="e64d22676ec9fe55c202d6e542b6695f10b90e69e231cf90d6f1c53a11d004f5",git_blob_sha="0008fe6a126277afcc52fff60b2f97f24ac91beb")
PROFILE=(56522,"a815529e1c6b5327e33c3711ad912f86a5ae6389926cf7d7dcd91bb0f5697dcb")
VM_PIN=(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c")
CASES=(60041,"6df8c0547cedd5eaa084c1fc18fc61c8a8d2fe7ddbc4d107a43c6b811230707d")
REFERENCE=(1396372,"7aa3c2caf8d010e6d2a8288f8f7811cd330cf2c2e78c187d793fd8af7f1b296a")
CLOSURE=(408426,"b6cb1397839c7660d19121916b8fc88dda26d08fbb88d596cac817fe575234da")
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
 report=dict(schema="heptatorch.lowprecision-SGD.ordinary-valid-public-source-v8.v1",status="FAIL",case=a.case,observations=[],snapshots=[],files=[],native_HIA_executed=False,Torch_reexecuted=False,unchanged_original_source_VM=True,host_callee_cuts=False,source_constructed_trial_Owner=True,actual_Owner_host_transaction_executed=False,aggregate_cgroup_qualification=False,new_qualification=False,all_reference_fields_claimed=False,reference_checked_fields=list(CHECKED_FIELDS),limits=dict(CPU=90,child_wall=120,outer_wall=150,AS=2147483648,nice=19,VM_steps_per_instance=STEPS))
 report.update(ordinary_valid_tensor_cohort=True,expected_public_frames=8,historical17_frame_resource_failure_preserved=True,historical17_frame_suite_reexecuted=False,protocol_negative_tests_executed=False,damaged_Owner_tests_executed=False,original_reference_all7_states_required=True)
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
 def sgd(handle,buffer=0,config=None):
  payload=struct.pack("<6Q",*(config or spec["configs"]["plain"]))
  return frame([61130,5,handle,buffer,96,0,0,0],payload)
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
  need(P["source_counts"]==dict(functions=4544,blocks=44747,instructions=210904,units_planned=64),"whole source population")
  oldraw,ph=read(a.parent_runtime,OLD);bound.append(ph);raw,ph=read(a.package/"source82/tools/current_runtime/source/runtime.hepta",NEW)
  vr,vp=read(a.vm,VM_PIN);bound.append(vp);cr,cp=read(a.cases,CASES);bound.append(cp);rr,rp=read(a.reference,REFERENCE);bound.append(rp);nr,np=read(a.numeric_closure,CLOSURE);bound.append(np)
  spec=json.loads(cr);reference=json.loads(rr);need(reference["status"]=="PASS_ACTUAL_FIXED_TORCH_ALL20_SGD_FIXTURES_ONLY"and len(reference["cases"])==20,"actual complete20 fixed Torch source")
  case=spec["cases"][a.case];ref=reference["cases"][a.case];need(case["case"]==a.case and ref["spec"]==case,"entire predeclared fixture");refrows={r["label"]:r for r in ref["observations"]};need(len(refrows)==7,"all seven reference operations")
  original=bodies(oldraw,4525);candidate=bodies(raw,4544);N=json.loads(nr);need(N["source"]==NUMERIC_PARENT,"fixed prior numeric source identity");providers={}
  need(enc(N["original14"])==enc(P["original14_limits"]),"all14 unchanged original limits")
  need(N["roots"]==["r57_sgd_lowp_coefficient_v5","r57_sgd_lowp_alpha_overflow_v5","r57_sgd_lowp_element_v5"]and len(N["functions"])==29,"complete fixed numeric closure population")
  rng_path="source82/tools/current_runtime/source/units/rng03.hepta";rng_raw=a.package.joinpath(rng_path).read_bytes();need(pin(rng_raw)["sha256"]==roles[rng_path]["sha256"]and len(rng_raw)==roles[rng_path]["bytes"],"whole current original RNG provider unit")
  rng_matches=list(re.finditer(rb"^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n",rng_raw,re.M));rng_functions={m[1].decode():m[0].decode()for m in rng_matches};need(len(rng_matches)==len(rng_functions)==11,"all11 original RNG bodies")
  for name,row in N["functions"].items():
   text=row["source"];need(pin(text.encode())==row["content"],"full source-owned callee")
   if name in candidate:need(candidate[name]==text,"whole aggregate numeric body")
   else:
    need(row["unit"]=="rng03"and rng_functions.get(name)==text,"exact unchanged current RNG provider body");providers[name]=text
  need(set(providers)=={"round_f16","round_bf16"},"both complete original lowprecision providers")
  for name,row in N["functions"].items():
   callees=sorted(set(re.findall(r'\"function\":\"(\w+)\"',row["source"])));need(callees==row["callees"]and set(callees)<=set(N["functions"]),"complete numeric recursive call closure "+name)
  report["numeric_source_relation"]=dict(prior_source=N["source"],current_source=pin(raw),all29_numeric_bodies_byte_identical=True,all11_provider_unit_bodies_bound=True,rounding_and_NaN_helper_source_unchanged=True)
  original.update(providers);candidate.update(providers)
  report.update(spec=case,input_bindings_before=bound,source=dict(parent=pin(oldraw),candidate=pin(raw),profile=pin(pr),cases=pin(cr),actual_reference=pin(rr),numeric_closure=pin(nr)),complete_external_provider_bodies=providers)
  vs=importlib.util.spec_from_file_location("original_hia_VM",a.vm);V=importlib.util.module_from_spec(vs);vs.loader.exec_module(V);sys.addaudithook(forbid)
  emit("FIXED_ORIGINAL_VM.py",vr);emit("EXACT_CASE_AND_ACTUAL_REFERENCE.json",enc(dict(case=case,reference=ref)))
  m=V.VM(original,maximum_steps=STEPS);owner=bytearray(139264+m.run("so_state_size",[64,262144]));initial=bytes(owner);need(m.run("init_state",[owner,64,262144])==1,"original Owner state init")
  handles=[];nodes=[]
  for role in("parameter","gradient"):
   words=[case["dtype"],case["rank"],0,len(case[role]["storage_bits"])]+case["shape"]+case[role]["strides"];geo=struct.pack("<"+"Q"*len(words),*words);data=struct.pack("<"+"H"*len(case[role]["storage_bits"]),*case[role]["storage_bits"]);wire=geo+data
   emit("fixture."+role+".wire.gz",wire,True);node=m.run("rankn_create_from_wire",[wire,owner,0,len(geo),len(geo),len(data),0]);need(node!=0 and m.run("getw",[owner,0])==0,"whole original rankN constructor "+role);handle=m.run("rankn_created_result",[owner,node,node]);need(handle!=0,"original public handle")
   if role=="parameter":need(m.run("u1524_rankn_leaf_enable",[owner,handle])==handle,"original leaf enable")
   handles.append(handle);nodes.append(node)
  parameter,gradient=nodes;ph,gh=handles;report["fixture"]=dict(nodes=nodes,handles=handles,owner=pin(bytes(owner)))
  emit("fixture.initial-owner.gz",initial,True);emit("fixture.complete-owner.gz",bytes(owner),True);emit("fixture.complete-trace.json.gz",enc(trace(m,"original fixture",report["fixture"])),True);del m;gc.collect();baseline=bytes(owner)
  got=snapshot(candidate,owner,nodes,"initial");compare_snapshot(got[str(parameter)],ref["initial"]["parameter"],"initial/parameter");compare_snapshot(got[str(gradient)],ref["initial"]["gradient"],"initial/gradient")
  undefined=bytearray(baseline);success(invoke(candidate,undefined,sgd(ph),"undefined-gradient"));observe(undefined,"undefined-gradient")
  owner=bytearray(baseline);r=invoke(candidate,owner,frame([92,ph,gh,0,0,0,0,0]),"public92-gradient-assignment");need(r["state_status"]==0 and r["reply_words"][3]==r["reply_words"][5]==0,"real public92 assignment")
  m=V.VM(candidate,maximum_steps=STEPS);need(m.run("gradient_binding",[owner,parameter])==gradient and not m.stores,"same real gradient node");emit("gradient-binding.trace.gz",enc(trace(m,"gradient binding",gradient)),True);assigned=bytes(owner)
  for labels in[["plain"],["momentum-first","momentum-continued"],["nesterov-first"],["decay-maximize-first","decay-maximize-continued"]]:
   state=bytearray(assigned);bh=0;bn=None
   for label in labels:
    row=invoke(candidate,state,sgd(ph,bh,spec["configs"][label]),label);success(row);returned=row["reply_words"][6]
    if refrows[label]["momentum"]is not None:
     need(returned!=0,"live momentum public handle")
     if bh:need(returned==bh,"same momentum public identity across in-place updates")
     reader=V.VM(candidate,maximum_steps=STEPS);n=reader.run("rankn_previous_public_node",[state,returned]);need(n not in(0,parameter,gradient)and not reader.stores,"distinct original public momentum resolution")
     if bn:need(n==bn,"same momentum node")
     bn=n;bh=returned;emit(label+".buffer-resolve.trace.gz",enc(trace(reader,"buffer resolve",bn)),True)
    else:need(returned==0,"no momentum returned")
    observe(state,label,bn)
  need(len(report["observations"])==8,"all8 ordinary valid public frames")
  need({s["label"]for s in report["snapshots"]}=={"initial",*refrows},"all seven fixed Torch states plus initial")
  need(called<=set(candidate)|set(original),"no unresolved imported callee or host substitution")
  after=[]
  for before in bound:
   b,now=read(Path(before["path"]),(before["content"]["bytes"],before["content"]["sha256"]));need(now==before,"complete input after-read and physical identity");after.append(now)
  report["input_bindings_after"]=after;report["status"]="PASS_ORDINARY_VALID8_PUBLIC_LOWP_V8_AND_ALL7_FIXED_TORCH_STATES_ONLY"
 except BaseException as e:
  report["failure"]=dict(type=type(e).__name__,message=str(e),hia_stack=getattr(e,"hia_stack",None),traceback=traceback.format_exc())
  if current is not None:emit("failure.current-trial-owner.gz",bytes(current),True)
 finally:
  report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,source_functions_executed=sorted(called),configured_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),configured_AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0))
  if report["status"].startswith("PASS_")and(report["CPU_seconds"]>90 or report["wall_seconds"]>120):report["semantic_status"]=report["status"];report["status"]="FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND"
  rb=enc(report);(a.output/"REPORT.json").write_bytes(rb);print(json.dumps(dict(status=report["status"],case=a.case,frames=len(report["observations"]),CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"],failure=report.get("failure"),report=pin(rb))),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())

