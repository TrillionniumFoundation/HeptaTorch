#!/usr/bin/env python3
"""Actual fixed rank5/17/64 layout Adam12 against all108 reference stages."""
import argparse,hashlib,importlib.util,json,os,resource,signal,struct,sys,time,traceback
from pathlib import Path
HELPER_PIN=(43508,"1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13")
PLAN_PIN=(36315,"458f52f26abf72fd98914d629c58420904a69f011d6823d7c99dbefe6d4f9dbd")
REFERENCE_PIN=(1745961,"962d6d659260e5d91fa79e98aa0f478914837ce3c26c39b84903d172e028d9c7")
CLIENT_MANIFEST_PIN=(3088, 'b96b273417603709a098e1c5b2f79f7b0f46b71d07c874fe6c2d59d33db7628d')
IMAGE_PIN=(16384000, 'dc7da3f55fe58a7ce9512760f89ce2d5bc2e5426822659d5fe13f6cb2f94e9c4')
PROFILE_PIN=(86249, 'c22febfb63f43bd021b8f3d3d921a0c61bc217c029eabe3b31492ced3d2a6314')
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def norm(v):return json.loads(enc(v))
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"complete create-only output");f.flush()
 need(p.read_bytes()==b,"whole output readback")
def module(p,name,want):
 b=p.read_bytes();need((len(b),pin(b)["sha256"])==want,"whole fixed helper")
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def differences(a,b,path=""):
 if type(a)is not type(b):return[dict(path=path,actual=a,expected=b,reason="type")]
 if isinstance(a,dict):
  out=[]
  if a.keys()!=b.keys():out.append(dict(path=path,actual_keys=sorted(a),expected_keys=sorted(b)))
  for k in a.keys()&b.keys():out.extend(differences(a[k],b[k],path+"/"+str(k)))
  return out
 if isinstance(a,list):
  if len(a)!=len(b):return[dict(path=path,actual=a,expected=b,reason="length")]
  return[y for i,(x,z)in enumerate(zip(a,b))for y in differences(x,z,path+"/"+str(i))]
 return[]if a==b else[dict(path=path,actual=a,expected=b)]
def exact_original_lowprecision_rankn_fallback(index, requests, responses):
    q, r = requests[index][0], responses[index][0]
    need(len(q) == 96 and q[:8] == b'HTORCH03' and
         struct.unpack_from('<3Q', q, 8) == (1, 96, 0) and
         r == struct.pack('<8s3Q', b'HTORSP03', 3, 0, 7),
         'only the exact empty status7 original legacy probe')
    words = struct.unpack_from('<8Q', q, 32)
    opcode, handle = words[:2]
    need(opcode in (13, 41) and handle != 0 and words[2:] == (0,)*6
         and index + 1 < len(requests), 'only original metadata/release fallback probes')
    action = 2 if opcode == 13 else 5
    following = (147, 1, action, handle, 0, 0, 0, 0)
    value, payload = single_success_record(requests[index+1][0], responses[index+1][0], following)
    need(requests[index+1][0][:8] == b'HTORCH03' and
         struct.unpack_from('<Q', requests[index+1][0], 24)[0] == 0,
         'unversioned exact147 fallback envelope')
    row = dict(rejected_frame=index+1, successful_frame=index+2,
               opcode=opcode, status=7, handle=handle, action=action)
    if opcode == 41:
        need(value == 1 and not payload, 'original full owned-reference release acknowledgment')
        return row
    need(value == handle and len(payload) >= 112 and len(payload) % 8 == 0,
         'complete original rankN metadata fallback')
    fields = struct.unpack('<'+'Q'*(len(payload)//8), payload)
    version, code, rank, count, offset, elements, storage, version_id, current_version, requires, view, base, geometry_hold, geometry_bytes = fields[:14]
    need(version == 1 and code in (0,5,6) and rank <= 64 and len(fields) == 14+2*rank
         and requires in (0,1) and view in (0,1) and storage and version_id,
         'original rankN metadata header domain')
    need((rank <= 4 and geometry_hold == geometry_bytes == 0) or
         (rank > 4 and geometry_hold != 0 and geometry_bytes == 64+16*rank),
         'complete original inline or external rankN geometry ownership')
    shape, strides = fields[14:14+rank], fields[14+rank:]
    product = 1
    for size in shape:
        product *= size
    need(product == count and count <= 16777216 and all(x <= 262144 for x in shape)
         and all(x < 1<<63 for x in strides) and offset <= elements,
         'complete original rankN geometry domain')
    need(not count or offset+sum((size-1)*step for size,step in zip(shape,strides)) < elements,
         'original initialized Storage extent')
    need(index+2 < len(requests), 'physical dtype request after rankN metadata')
    typed_request = requests[index+2][0]
    need(typed_request[:8] == b'HTINSP01' and
         struct.unpack_from('<Q',typed_request,24)[0] == 1,
         'original versioned physical dtype envelope')
    typed_value, typed_payload = single_success_record(
        typed_request,responses[index+2][0],(96,handle,6,0,0,0,0,0))
    need(len(typed_payload) == 40, 'complete original physical dtype metadata')
    dtype,width,incarnation,leaf,typed_view = struct.unpack('<5Q',typed_payload)
    need(typed_value == dtype == code and width == {0:4,5:2,6:2}[code] and incarnation != 0
         and leaf in (0,1) and typed_view == view,
         'all actual F32-step/Half/BFloat16 physical dtype/leaf/alias obligations')
    row.update(typed_frame=index+3, rank=rank, dtype=code, complete_metadata=pin(payload),
               complete_typed_metadata=pin(typed_payload))
    return row

def audit_adam_trace(P,trace,actions,public53,image_pin,amsgrad):
 result=P.audit_trace(trace)
 requests=P.frames((trace/"requests.frames.bin").read_bytes(),b"HTOWNR01")
 responses=P.frames((trace/"responses.frames.bin").read_bytes(),b"HTOWNS01")
 tr=json.loads((trace/"transport.json").read_bytes())
 need(tr["binary_before"]==tr["binary_after"]==dict(bytes=image_pin[0],sha256=image_pin[1]),"complete actual executed image")
 adam=[];audits=[];fallbacks=[]
 for i,((q,qw),(r,rw))in enumerate(zip(requests,responses)):
  need(len(q)>=32 and struct.unpack_from("<Q",q,16)[0]==len(q),"complete declared request extent")
  count=struct.unpack_from("<Q",q,8)[0];need(count>0 and len(q)>=32+64*count,"complete request records")
  magic,version,n,status=struct.unpack_from("<8s3Q",r)
  need(magic==b"HTORSP03"and version==3,"whole response format")
  if status:
   fallbacks.append(exact_original_lowprecision_rankn_fallback(i,requests,responses));continue
  need(n==count,"every success record matches actual request population");off=32;values=[]
  for j in range(count):
   need(off+32<=len(r),"complete success record");op,error,value,size=struct.unpack_from("<4Q",r,off);off+=32
   need(op==struct.unpack_from("<Q",q,32+64*j)[0]and error==0 and off+size<=len(r),"success opcode/extent")
   values.append((op,value,r[off:off+size]));off+=size
  need(off==len(r),"complete response EOF")
  if q[:8]==b"HTOPT067":
   need(count==1 and struct.unpack_from("<Q",q,24)[0]==1,"one original Adam67 record")
   words=struct.unpack_from("<8Q",q,32);need(71<=words[0]<=79,"unchanged Adam wire domain")
   adam.append(dict(frame=i+1,opcode=words[0],words=list(words),value=values[0][1],payload_hex=values[0][2].hex(),request=pin(qw),response=pin(rw)))
  for op,value,payload in values:
   if op==53:
    need(count==1 and value==1 and not payload,"complete public53 success")
    audits.append(i+1)
 need(audits==[x["frame"]for x in public53]and len(audits)==9,"all nine ordinary-stage actual public53 associations")
 modes=[x["words"][4]for x in adam if x["opcode"]==77]
 need(sum(x["opcode"]==71 for x in adam)==4 and sum(x["opcode"]==78 for x in adam)==4,"four real Adam handles created and dropped")
 need(modes.count(5)==3 and modes.count(6)==1 and sorted(m for m in modes if m not in(5,6))==list(range(1,5 if amsgrad else 4)),"actual mode5 bindings/mode6 initialization and complete state publication")
 steps=[x for x in adam if x["opcode"]==72]
 need(len(steps)==3,"three actual native Adam steps")
 for item in actions:
  hits=[x for x in steps if item["frame_before"]<x["frame"]<=item["frame_after"]]
  need(len(hits)==(1 if item["label"]in("step1","step2","step3_after_load")else 0),"actual action-to-step wire join")
 need(all(x["value"]==1 and not x["payload_hex"]for x in steps),"complete native step acknowledgment")
 result.update(adam67=adam,public53_frames=audits,original_metadata_fallbacks=fallbacks)
 return result
def run_case(P,h,a,image_pin,spec,expected,deadline,report):
 P.guard(deadline);row=dict(case=spec["case"],spec=spec,status="FAIL",phase="start",stages=[],actions=[],public53=[],session_construction_entered=False,session_constructor_returned=False,native_process_started=None)
 report["cases"].append(row);trace=a.output/("case-%02d"%spec["case"]);starting=P.children();session=None;err=None;finish_ok=False;retained=[];storage_views={};bases={}
 try:
  row["session_construction_entered"]=True
  session=h.TensorSession(a.image,expected_sha256=image_pin[1],trace_directory=trace,timeout=min(15,deadline-time.monotonic()))
  row["session_constructor_returned"]=True;row["native_process_started"]=True;report["native_executed"]=True
  ident=P.process_identity(session.native.pid);need(ident and ident["ppid"]==os.getpid()and ident["pgrp"]==ident["session"]==ident["pid"],"unique owned native process")
  row["native_process"]=ident
  with(a.output/"NATIVE_CHILDREN.jsonl").open("a")as f:f.write(json.dumps(ident,sort_keys=True)+"\n");f.flush()
  def construct(role,second=False):
   code=spec["dtype"];need(code in(5,6)and spec["rank"]<=64,"only predeclared Half/BFloat16 public construction through rank64")
   dtype,width,word=(h.float16,2,"H")if code==5 else(h.bfloat16,2,"H");sign=1<<(width*8-1)
   rs=spec[role];words=[w^sign for w in rs["storage_bits"]]if second else rs["storage_bits"]
   raw=struct.pack("<"+word*len(words),*words);base=session.from_bytes(raw,(len(words),),dtype=dtype)
   t=base.as_strided(tuple(spec["shape"]),tuple(rs["strides"]),storage_offset=rs["storage_offset"]).detach()
   if role=="parameter":t.requires_grad_(True)
   retained.extend([base,t]);bases[id(t)]=base
   need(base.to_bytes()==raw and list(struct.unpack("<"+word*t.numel(),t.to_bytes()))==([w^sign for w in rs["logical_bits"]]if second else rs["logical_bits"]),"complete literal storage and declared logical bits")
   return t
  row["phase"]="construction";p=construct("parameter");g=construct("gradient");p.grad=g
  need(p.grad is g,"actual same gradient object after public assignment")
  cls=h.optim.Adam if spec["optimizer"]=="Adam"else h.optim.AdamW;cfg=dict(spec["config"]);cfg["betas"]=tuple(cfg["betas"])
  opt=cls([p],**cfg);old_states=None
  def snapshot(t):
   P.guard(deadline)
   if t is None:return None,None
   m=t.metadata();raw=t.to_bytes();code=m.dtype.value;need(code in(0,5,6),"ordinary F32 step or rankN Half/BFloat16 parameter/moment")
   width,word=(4,"I")if code==0 else(2,"H");need(len(raw)==width*m.numel,"complete typed logical storage read")
   size=m.storage_bytes;need(type(size)is int and size>=0 and size%width==0,"whole typed storage extent")
   base=bases.get(id(t))
   if base is None:
    key=session._handle(t);base=storage_views.get(key)
    if base is None:
     base=t.as_strided((size//width,),(1,),storage_offset=0);retained.append(base);storage_views[key]=base
   full=base.to_bytes();need(len(full)==size,"whole native storage bytes")
   value=dict(dtype=code,rank=len(m.shape),shape=list(m.shape),strides=list(m.strides),count=m.numel,version=m.version,logical_bits=list(struct.unpack("<"+word*m.numel,raw)),storage_words=list(struct.unpack("<"+word*(size//width),full)),storage_nbytes=size,storage_offset=m.storage_offset_bytes//width,is_leaf=m.is_leaf,requires_grad=m.requires_grad)
   identity=dict(public_handle=session._handle(t),incarnation=m.incarnation,storage_id=m.storage_id,version_id=m.version_id)
   return value,identity
  def observe(label,optimizer=opt):
   row["phase"]=label+"/snapshot";state=optimizer.state.get(p,{});names=sorted(state);need(set(names)<=set(("step","exp_avg","exp_avg_sq","max_exp_avg_sq")),"original Adam state names")
   now=p.grad;pv,pi=snapshot(p);gv,gi=snapshot(now);ov,oi=snapshot(g);values={};identities={}
   for name in names:values[name],identities[name]=snapshot(state[name])
   value=dict(label=label,parameter=pv,gradient=gv,original_gradient=ov,state=values,state_keys=names,optimizer_state_count=len(optimizer.state),group_options={k:v for k,v in optimizer.param_groups[0].items()if k!="params"},parameter_group_count=len(optimizer.param_groups),parameter_is_group_parameter=optimizer.param_groups[0]["params"][0]is p,gradient_is_original=now is g,gradient_is_none=now is None,step_result=None,state_objects_alias_matrix={l:{r:state[l]is state[r]for r in names}for l in names},state_storage_alias_matrix={l:{r:identities[l]["storage_id"]==identities[r]["storage_id"]for r in names}for l in names})
   if old_states is not None:value["loaded_state_is_previous_state"]={n:state[n]is old_states[n]for n in names}
   value=norm(value);item=dict(label=label,actual=value,native_identity=dict(parameter=pi,gradient=gi,original_gradient=oi,state=identities),frame_after_snapshot=session.native._completed);row["stages"].append(item)
   want=expected["stages"][len(row["stages"])-1];item["differences"]=differences(value,want);need(not item["differences"],label+" full fixed Torch observation mismatch: "+str(item["differences"][:4]))
   P.owner_audit(session,row,label,deadline)
  def action(label,operation):
   P.guard(deadline);row["phase"]=label+"/action";item=dict(label=label,frame_before=session.native._completed);row["actions"].append(item)
   try:
    result=operation();need(result is None,"ordinary lifecycle API return");item["returned_none"]=True
   except BaseException as e:item["exception"]=dict(type=type(e).__name__,message=str(e));raise
   finally:item["frame_after"]=session.native._completed
  observe("initial")
  action("step1",opt.step);observe("step1")
  action("step2",opt.step);observe("step2")
  action("zero_false",lambda:opt.zero_grad(set_to_none=False));observe("zero_false")
  action("zero_true",lambda:opt.zero_grad(set_to_none=True));observe("zero_true")
  action("no_gradient_step",opt.step);observe("no_gradient_step")
  row["phase"]="new-gradient-construction";p.grad=construct("gradient",second=True);observe("new_gradient")
  saved=opt.state_dict();old_states=dict(opt.state[p])
  need(set(saved)=={"state","param_groups"}and set(saved["state"])=={0},"full single-param state checkpoint")
  cp=dict(state={str(k):{n:snapshot(t)[0]for n,t in v.items()}for k,v in saved["state"].items()},param_groups=saved["param_groups"],saved_tensors_alias_live={n:saved["state"][0][n]is t for n,t in old_states.items()})
  row["checkpoint"]=norm(cp);row["checkpoint_differences"]=differences(row["checkpoint"],expected["checkpoint"]);need(not row["checkpoint_differences"],"whole state_dict checkpoint")
  restored=cls([p],**cfg);action("loaded_checkpoint",lambda:restored.load_state_dict(saved));observe("loaded_checkpoint",restored)
  action("step3_after_load",restored.step);observe("step3_after_load",restored)
  row["previous_optimizer_state_after_restored_step"]={k:snapshot(v)[0]for k,v in opt.state[p].items()}
  need(P.strict_equal(row["previous_optimizer_state_after_restored_step"],expected["previous_optimizer_state_after_restored_step"]),"restored checkpoint aliases original optimizer state")
  need([x["label"]for x in row["stages"]]==[x["label"]for x in expected["stages"]]and len(row["stages"])==9,"all original nine observations")
  row["phase"]="normal-close";opt.close();restored.close();P.guard(deadline);session.close()
  row["wire"]=audit_adam_trace(P,trace,row["actions"],row["public53"],image_pin,cfg["amsgrad"]);row["terminal"]=P.ensure_session_gone(session,starting);P.guard(deadline)
  finish_ok=True;row["status"]="PASS_ACTUAL_NATIVE_ADAM_ALL_NINE_FIXED_TORCH_STAGES";row["phase"]="completed"
 except BaseException as e:
  err=e;row["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  if not finish_ok:
   if session is not None and not session.native.closed:
    try:session.native.__exit__(type(err)if err else RuntimeError,err,None)
    except BaseException as e:row["cleanup_failure"]=dict(type=type(e).__name__,message=str(e))
   row["remaining_direct_children"]=P.children()
   if session is not None:row["native_exit_after_cleanup"]=session.native._process.poll();row["native_pid_after_cleanup"]=P.process_identity(session.native.pid)
   else:row["native_process_started"]=None
  row["finish_ok"]=finish_ok
  if trace.exists():row["complete_saved_files"]={p.name:pin(p.read_bytes())for p in sorted(trace.iterdir())if p.is_file()}
  put(a.output/("case-%02d.RESULT.json"%spec["case"]),enc(row));print(json.dumps(dict(case=spec["case"],status=row["status"],phase=row["phase"],stages=len(row["stages"]),frames=row.get("wire",{}).get("frames"),failure=row.get("failure"))),flush=True)
 if isinstance(err,P.CohortDeadline):raise err
 need(not row.get("remaining_direct_children"),"no native child remains after failure")
 return row
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in("client","client-manifest","image","binding","plan","reference","output"):ap.add_argument("--"+k,type=Path,required=True)
 ap.add_argument("--binding-sha256",required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)))
 P=module(Path(__file__).with_name("PROC_EXIT_NATIVE_HELPERS.v2.py"),"adam_fixed_helpers",HELPER_PIN)
 # Bind the complete original parser helpers used by the exact dtype-specialized fallback.
 globals()["single_success_record"]=P.single_success_record
 start,cpu=time.monotonic(),time.process_time();deadline=start+120;child_initial=resource.getrusage(resource.RUSAGE_CHILDREN)
 def expired(*unused):raise P.CohortDeadline("original120-second complete lowprecision Adam12 admitted cohort")
 signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,120)
 report=dict(schema="heptatorch.adam-lowprecision.actual-native-rankn-layout12.v1",status="FAIL",native_executed=False,Torch_executed=False,source_VM_executed=False,ordinary_valid_Half_BFloat16_and_F32_step_tensors_only=True,damaged_Owner_tests=False,malformed_wire_tests=False,aggregate_cgroup_qualification=False,full_Owner_qualification=False,new_global_qualification=False,inherited_application_qualification=False,cases=[],limits=LIMITS)
 initial=[]
 try:
  initial=[P.binding(Path(__file__).resolve()),P.binding(Path(__file__).with_name("PROC_EXIT_NATIVE_HELPERS.v2.py"),HELPER_PIN),P.binding(a.plan,PLAN_PIN),P.binding(a.reference,REFERENCE_PIN),P.binding(a.client_manifest,CLIENT_MANIFEST_PIN),P.binding(a.binding)]
  br=a.binding.read_bytes();need(pin(br)["sha256"]==a.binding_sha256,"explicit new completed source/image binding");binding=json.loads(br)
  need(binding["schema"]=="heptatorch.integrated240d4341.optimizers.machine64-image-binding.v1"and binding["status"]=="PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING","new actual complete source/image binding")
  need(P.strict_equal(binding["original14_limits"],P.ORIGINAL14) and type(binding["source_units"])is int and binding["source_units"]==64 and type(binding["completed_native_processes"])is int and binding["completed_native_processes"]==65 and binding["objects_reused"]is False and binding["native_application_execution_inherited"]is False,"original full64+link and all14caps")
  need(binding["runtime"]["content"]["sha256"]=='240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7' and binding["runtime"]["content"]["bytes"]==16237479,"exact new Adam source profile")
  image_pin=(binding["image"]["content"]["bytes"],binding["image"]["content"]["sha256"]);need(binding["image"]["path"]==str(a.image)and 0<image_pin[0]<=P.ORIGINAL14["image_bytes"]and image_pin==IMAGE_PIN and (binding["profile"]["content"]["bytes"],binding["profile"]["content"]["sha256"])==PROFILE_PIN,"exact new image and profile")
  need(binding["complete_machine64_actual_admission"]is True and binding["machine64_source_and_image_bound"]is True and binding["machine64_units"]==64 and binding["machine64_imported_calls"]==27476 and binding["machine64_stack"]["required_stack_bytes"]==471744,"same actual complete D7 machine64")
  initial.append(P.binding(a.image,image_pin))
  for x in binding["checked_inputs"]:initial.append(P.binding(Path(x["path"]),(x["content"]["bytes"],x["content"]["sha256"])))
  manifest=json.loads(a.client_manifest.read_bytes());need(len(manifest)==16 and {str(x.relative_to(a.client/"heptatorch"))for x in(a.client/"heptatorch").rglob("*.py")}==set(manifest),"whole unified client16")
  for name,want in manifest.items():
   x=P.binding(a.client/"heptatorch"/name,(want["bytes"],want["sha256"]));need(x["content"]==want,"complete three-hash client pin");initial.append(x)
  report["whole_inputs_before"]=initial;report["image_binding"]=binding
  plan=json.loads(a.plan.read_bytes());reference=json.loads(a.reference.read_bytes())
  need(reference["status"]=="PASS_ACTUAL_FIXED_TORCH_ALL12_ADAM_LOWP_RANKN_LAYOUT_LIFECYCLES_ONLY"and len(plan["cases"])==len(reference["cases"])==12 and reference["completed_cases"]==reference["passed_cases"]==12 and reference["completed_stages"]==108 and plan["dtype_codes"]==[5,6]and plan["ranks"]==[5,17,64],"whole actual new fixed12/108 reference")
  selected=list(range(12))
  need([x["case"]for x in plan["cases"]]==selected and {r:[x["case"]for x in plan["cases"]if x["rank"]==r]for r in(5,17,64)}=={5: [0, 3, 6, 9], 17: [1, 4, 7, 10], 64: [2, 5, 8, 11]},"all fixed layout cases and exact rank populations")
  report["reference_total_cases"]=12;report["admitted_reference_indices"]=selected;report["covered_ranks"]=[5,17,64];report["full_rank17_rank64_qualification"]=False;report["unsupported_counted_as_Torch_compatible"]=False
  need(P.children()==[],"isolated native worker");sys.path.insert(0,str(a.client));import heptatorch as h
  for index in selected:
   spec,expected=plan["cases"][index],reference["cases"][index]
   P.guard(deadline);need(P.strict_equal(spec,expected["spec"])and expected["status"]=="PASS_ACTUAL_FIXED_TORCH_ORDINARY_ADAM_LIFECYCLE_ONLY","exact predeclared ordinary case/reference")
   run_case(P,h,a,image_pin,spec,expected,deadline,report)
   usage=resource.getrusage(resource.RUSAGE_CHILDREN);need(time.process_time()-cpu+usage.ru_utime+usage.ru_stime-child_initial.ru_utime-child_initial.ru_stime<=90,"complete observed worker-plus-native90 CPU")
  final=[P.binding(Path(x["path"]))for x in initial];need(final==initial,"whole source/image/client/reference inputs and physical identities unchanged");report["whole_inputs_after"]=final;P.guard(deadline)
  report["completed_cases"]=len(report["cases"]);report["passed_cases"]=sum(x["status"]=="PASS_ACTUAL_NATIVE_ADAM_ALL_NINE_FIXED_TORCH_STAGES"for x in report["cases"]);report["completed_stages"]=sum(len(x["stages"])for x in report["cases"])
  report["frames"]=sum(x.get("wire",{}).get("frames",0)for x in report["cases"]);report["public53_successes"]=sum(len(x.get("wire",{}).get("public53_frames",[]))for x in report["cases"])
  report["actual_Adam_steps"]=sum(sum(y["opcode"]==72 for y in x.get("wire",{}).get("adam67",[]))for x in report["cases"])
  report["status"]="PASS_ACTUAL_NATIVE_ADAM_LOWP_RANKN_LAYOUT12_ALL108_FIXED_TORCH_STAGES"if report["completed_cases"]==report["passed_cases"]==12 and report["completed_stages"]==report["public53_successes"]==108 and report["actual_Adam_steps"]==36 else"FAIL_ACTUAL_NATIVE_ADAM_LOWP_RANKN_LAYOUT12"
 except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  signal.setitimer(signal.ITIMER_REAL,0);usage=resource.getrusage(resource.RUSAGE_CHILDREN)
  report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,reaped_native_CPU_seconds=usage.ru_utime+usage.ru_stime-child_initial.ru_utime-child_initial.ru_stime,configured_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),configured_AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0))
  report["observed_aggregate_CPU_seconds"]=report["CPU_seconds"]+report["reaped_native_CPU_seconds"]
  report["observed_original_resource_bounds"]=report["observed_aggregate_CPU_seconds"]<=90 and report["wall_seconds"]<=120 and report["configured_CPU"]==[90,90]and report["configured_AS"]==[2147483648,2147483648]and report["nice"]==19
  if not report["observed_original_resource_bounds"]:report["semantic_status_before_resource_check"]=report["status"];report["status"]="FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND"
  report["constructor_start_unknown"]=any(x["session_construction_entered"]and not x["session_constructor_returned"]for x in report["cases"])
  if report["constructor_start_unknown"]and report["native_executed"]is False:report["native_executed"]=None
  report["final_direct_children"]=P.children()
  if report["final_direct_children"]:report["status"]="FAIL_NATIVE_CHILDREN_REMAIN"
  put(a.output/"REPORT.json",enc(report));print(json.dumps({k:report.get(k)for k in("status","completed_cases","passed_cases","completed_stages","frames","public53_successes","actual_Adam_steps","observed_aggregate_CPU_seconds","wall_seconds","failure")}),flush=True)
 return 0 if report["status"]=="PASS_ACTUAL_NATIVE_ADAM_LOWP_RANKN_LAYOUT12_ALL108_FIXED_TORCH_STAGES"else 1
if __name__=="__main__":raise SystemExit(main())
