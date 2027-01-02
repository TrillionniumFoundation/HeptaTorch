#!/usr/bin/env python3
"""One ordinary optimizer default-dtype16/144 baseline with complete fixed Torch observations and actual native I/O."""
import argparse,hashlib,importlib.util,json,os,resource,signal,struct,sys,time,traceback,warnings
from pathlib import Path
HELPER_PIN=(43508,"1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13")
PLAN_PIN=(30129,"16ba2618a5ae90403815699e25dc2c11a7b3413f99f3a1548a254510dca00609")
REFERENCE_PIN=(888590,"29ae4893fe0f57cbceff0d3e5dfe2edad12421d1b82e614d2f93db6c4bb9a986")
REFERENCE_TERMINAL_PIN=(3021,"fb70dab1b5b33be792800d544e79fcf6be0215a154dc04866930d8c42c70f6f2")
SCENARIO_PIN=(6587,"2d27ae7c8e796d27a50e7e338f0686587e60a411f614df931e38cb01b8c0ec63")
COMPARATOR_PIN=(561,"8629b236a7c57afe4636f60803eaccab88e6fb6156ca3652b62b996bfce141a1")
CLIENT_MANIFEST_PIN=(2064,"a8628f5ea58c74e06dae31768f0d447e27893da812800ea18ee8d36a09664666")
IMAGE_PIN=None # initialized from the fixed application request and complete65/MACHINE binding
PROFILE_PIN=(60558,"47f1feb493bff8173ee37ab35966d7fbff322002eadefd72ee4cd8864f2f4ad6")
RUNTIME_PIN=(16473525,"8e10881b409ef7a50c774f07306ae9155a18155f7247f256bf25c05c151edc55")
COUNTS=dict(functions=4738,blocks=45898,instructions=218087,units_planned=64)
IMPORTED_CALLS=28069
FROZEN_COMPARATOR_TEXT="def differences(a,b,path='$'):\n if type(a)is not type(b):return[dict(path=path,reason='type',actual=a,expected=b)]\n if isinstance(a,dict):\n  if a.keys()!=b.keys():return[dict(path=path,actual_keys=sorted(a),expected_keys=sorted(b))]\n  return[y for k in a for y in differences(a[k],b[k],path+'.'+k)]\n if isinstance(a,list):\n  if len(a)!=len(b):return[dict(path=path,actual_length=len(a),expected_length=len(b))]\n  return[y for i,(x,z)in enumerate(zip(a,b))for y in differences(x,z,path+'['+str(i)+']')]\n return[]if a==b else[dict(path=path,actual=a,expected=b)]\n"
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19)
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def norm(value):return json.loads(enc(value))
def put(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as stream:need(stream.write(raw)==len(raw),"complete create-only output");stream.flush()
 need(path.read_bytes()==raw,"whole output readback")
def module(path,name,want):
 raw=path.read_bytes();need((len(raw),pin(raw)["sha256"])==want,"full fixed control "+str(path))
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
 exec(compile(raw,str(path),"exec"),m.__dict__);return m
def differences(a,b,path='$'):
 if type(a)is not type(b):return[dict(path=path,reason='type',actual=a,expected=b)]
 if isinstance(a,dict):
  if a.keys()!=b.keys():return[dict(path=path,actual_keys=sorted(a),expected_keys=sorted(b))]
  return[y for k in a for y in differences(a[k],b[k],path+'.'+k)]
 if isinstance(a,list):
  if len(a)!=len(b):return[dict(path=path,actual_length=len(a),expected_length=len(b))]
  return[y for i,(x,z)in enumerate(zip(a,b))for y in differences(x,z,path+'['+str(i)+']')]
 return[]if a==b else[dict(path=path,actual=a,expected=b)]
def exact_original_f32_f64_rankn_fallback(index, requests, responses):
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
    need(version == 1 and code in (0,4) and rank <= 64 and len(fields) == 14+2*rank
         and requires in (0,1) and view in (0,1) and storage and version_id,
         'original rankN metadata header domain')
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
    need(typed_value == dtype == code and width == {0:4,4:8}[code] and incarnation != 0
         and leaf in (0,1) and typed_view == view,
         'all original F32/F64 physical dtype/leaf/alias obligations')
    row.update(typed_frame=index+3, rank=rank, dtype=code, complete_metadata=pin(payload),
               complete_typed_metadata=pin(typed_payload))
    return row

def audit_default_dtype_trace(P,trace,stages,spec,public53):
 result=P.audit_trace(trace)
 requests=P.frames((trace/"requests.frames.bin").read_bytes(),b"HTOWNR01")
 responses=P.frames((trace/"responses.frames.bin").read_bytes(),b"HTOWNS01")
 transport=json.loads((trace/"transport.json").read_bytes())
 need(transport["binary_before"]==transport["binary_after"]==dict(bytes=IMAGE_PIN[0],sha256=IMAGE_PIN[1]),"exact actual default-dtype16 image")
 need(len(requests)==len(responses),"all actual request/response frames")
 family=spec["optimizer"]
 need(family in ("Adagrad","RMSprop","Adam","AdamW"),"fixed ordinary optimizer family")
 kind={"Adagrad":5,"RMSprop":4,"Adam":1,"AdamW":2}[family]
 magic_version=(b"HTOPT067",1)if family in ("Adam","AdamW")else(b"HTORCH03",0)
 records=[];audits=[];fallbacks=[];default_controls=[]
 for i,((q,qw),(r,rw))in enumerate(zip(requests,responses)):
  need(len(q)>=32 and struct.unpack_from("<Q",q,16)[0]==len(q),"complete request extent")
  count=struct.unpack_from("<Q",q,8)[0];need(count>0 and len(q)>=32+64*count,"full request record population")
  magic,version,n,status=struct.unpack_from("<8s3Q",r);need(magic==b"HTORSP03"and version==3,"complete response envelope")
  if status:
   fallbacks.append(exact_original_f32_f64_rankn_fallback(i,requests,responses));continue
  need(n==count,"all successful records accounted");off=32
  for j in range(count):
   need(off+32<=len(r),"whole response record")
   op,error,value,size=struct.unpack_from("<4Q",r,off);off+=32
   need(op==struct.unpack_from("<Q",q,32+64*j)[0]and error==0 and off+size<=len(r),"whole response opcode/data")
   payload=r[off:off+size];off+=size
   if 71<=op<=79:
    need(count==1 and (q[:8],struct.unpack_from("<Q",q,24)[0])==magic_version,"fixed family's existing optimizer profile")
    words=list(struct.unpack_from("<8Q",q,32))
    if op==71:need(words[1]==kind and len(payload)==32 and value!=0,"actual family-specific optimizer creation")
    elif op in(72,78):need(value==1 and not payload,"complete update/drop acknowledgment")
    elif op==77:
     allowed=(1,2,5)if family=="Adagrad"else((1,2,5,6)if family=="RMSprop"else(1,2,3,5,6))
     need(words[4]in allowed and not payload,"only fixed public state publication, initialization and binding")
     need(value==1 if words[4]in(5,6)else value!=0,"complete state acknowledgment")
    else:raise AssertionError("unrequested optimizer opcode")
    records.append(dict(frame=i+1,opcode=op,words=words,value=value,payload_hex=payload.hex(),request=pin(qw),response=pin(rw)))
   if op in (60080,60081):
    words=list(struct.unpack_from("<8Q",q,32))
    need(count==1 and q[:8]==b"HTORCH03" and struct.unpack_from("<Q",q,24)[0]==0 and words[2:]==[0]*6 and not payload,"complete existing default scalar control")
    need(words[1] in (0,4) if op==60080 else words[1]==0,"ordinary F32/F64 scalar control domain")
    default_controls.append(dict(frame=i+1,opcode=op,argument=words[1],value=value,request=pin(qw),response=pin(rw)))
   if op==53:need(count==1 and value==1 and not payload,"complete public53");audits.append(i+1)
  need(off==len(r),"complete response EOF")
 need(len(spec["parameters"])==len(spec["groups"])==1 and spec["groups"][0]["parameters"]==[0] and spec["parameters"][0]["undefined_gradient"]is False,"frozen sixteen-case single-parameter scope")
 need(spec["state_keys"]==({"Adagrad":["step","sum"],"RMSprop":["step","square_avg"],"Adam":["step","exp_avg","exp_avg_sq"],"AdamW":["step","exp_avg","exp_avg_sq"]}[family]),"complete fixed state field set")
 initializations=2 if family=="Adagrad"else 1
 handles=initializations+4
 modes=[x["words"][4]for x in records if x["opcode"]==77]
 need(sum(x["opcode"]==71 for x in records)==handles and sum(x["opcode"]==78 for x in records)==handles,"all eager/lazy initialization, four updates and complete handle drops")
 wanted={1:initializations,2:initializations,5:4}
 if family!="Adagrad":wanted[6]=1
 if family in ("Adam","AdamW"):wanted[3]=1
 need({mode:modes.count(mode)for mode in set(modes)}==wanted,"all exact per-family initialization/publication/bind modes")
 updates=[x for x in records if x["opcode"]==72]
 need(len(updates)==4,"all four actual active-gradient updates")
 previous=0
 for stage in stages:
  hits=[x for x in updates if previous<x["frame"]<=stage["frame_after"]]
  want=1 if stage["stage"]in("first-step","second-step-with-closure","zero-gradient-step","rebound-gradient-step")else 0
  need(len(hits)==want,"same-stage exact optimizer update association")
  previous=stage["frame_after"]
 need(audits==[x["frame"]for x in public53]and len(audits)==9,"all9 real public53 stage associations")
 desired=0 if spec["default_scalar_dtype"]=="F32"else 4
 restored_default=0 if spec["restore_default_scalar_dtype"]=="F32"else 4
 sequence=[(60081,0,0),(60080,desired,1),(60081,0,desired)]
 sequence += [(60081,0,desired)]*4+[(60080,restored_default,1)]+[(60081,0,restored_default)]*5
 sequence += [(60080,0,1),(60081,0,0)]
 need([(x["opcode"],x["argument"],x["value"])for x in default_controls]==sequence,"complete initial/default-switch/per-stage/restored scalar dtype sequence")
 need(default_controls[2]["frame"]<stages[0]["frame_after_snapshot"] and default_controls[-2]["frame"]>stages[-1]["frame_after"],"default dtype selected before observations and restored after final stage")
 switches=[x for x in default_controls if x["opcode"]==60080]
 need(len(switches)==3 and stages[3]["frame_after"]<switches[1]["frame"]<stages[4]["frame_after_snapshot"],"actual default switch at checkpoint boundary")
 per_stage=default_controls[3:7]+default_controls[8:13]
 previous=default_controls[2]["frame"]
 for stage,query in zip(stages,per_stage):
  need(previous<query["frame"]<=stage["frame_after_snapshot"],"each stage's actual default-dtype query")
  previous=stage["frame_after"]
 result.update(optimizer_family=family,optimizer_records=records,public53_frames=audits,original_metadata_fallbacks=fallbacks,actual_updates=len(updates),default_scalar_controls=default_controls)
 return result
def run_case(P,S,h,a,spec,expected,deadline,report):
 P.guard(deadline);row=dict(case=spec["case"],name=spec["name"],status="FAIL",stages=[],public53=[],phase="constructor",session_construction_entered=False,session_constructor_returned=False,native_process_started=None)
 report["cases"].append(row);trace=a.output/("case-%02d-trace"%spec["case"]);starting=P.children();session=None;error=None;finish_ok=False
 retained=[];bases={};storage_views={};caught=[];original_default=None;default_restored=False
 try:
  row["session_construction_entered"]=True
  session=h.TensorSession(a.image,expected_sha256=IMAGE_PIN[1],trace_directory=trace,timeout=min(15,deadline-time.monotonic()))
  row["session_constructor_returned"]=True;row["native_process_started"]=True;report["native_executed"]=True
  ident=P.process_identity(session.native.pid)
  need(ident and ident["ppid"]==os.getpid()and ident["pgrp"]==ident["session"]==ident["pid"],"owned unique native process")
  row["native_process"]=ident
  with(a.output/"NATIVE_CHILDREN.jsonl").open("a")as f:f.write(json.dumps(ident,sort_keys=True)+"\n");f.flush()
  need(spec["default_scalar_dtype"] in ("F32","F64"),"fixed ordinary scalar dtype")
  query=session.native.command(60081,0)
  need(query.opcode==60081 and query.value==0 and not query.payload,"fresh native default F32")
  original_default=query.value;desired=0 if spec["default_scalar_dtype"]=="F32" else 4
  changed=session.native.command(60080,desired)
  need(changed.opcode==60080 and changed.value==1 and not changed.payload,"existing native default scalar setter")
  current=session.native.command(60081,0)
  need(current.opcode==60081 and current.value==desired and not current.payload,"actual selected native scalar dtype")
  row["default_scalar_dtype"]={"before":original_default,"selected":current.value}
  class Backend:
   state_keys=tuple(spec["state_keys"])
   def make(self,words,shape,strides,offset,requires,keep):
    P.guard(deadline);code=spec["parameter_dtype_code"];need(code in(0,4),"fixed floating parameter dtype")
    width=4 if code==0 else 8;raw=S.packed(words,width)
    base=session.from_bytes(raw,(len(words),),dtype=h.float32 if code==0 else h.float64)
    value=base.as_strided(shape,strides,storage_offset=offset).detach()
    value.requires_grad_(requires)
    need(base.to_bytes()==raw,"full literal typed fixture bytes")
    keep.extend((base,value));retained.extend((base,value));bases[id(value)]=base
    return value
   def optimizer(self,groups,constructor):
    P.guard(deadline);name=spec["optimizer"];need(name in("Adagrad","RMSprop","Adam","AdamW"),"fixed optimizer family")
    return getattr(h.optim,name)(groups,**constructor)
   def set_default_scalar_dtype(self,name):
    P.guard(deadline);need(name in("F32","F64"),"fixed ordinary checkpoint default switch")
    row=session.native.command(60080,0 if name=="F32"else 4)
    need(row.opcode==60080 and row.value==1 and not row.payload,"existing native scalar dtype setter")
   def default_scalar_dtype(self):
    P.guard(deadline);row=session.native.command(60081,0)
    need(row.opcode==60081 and row.value in(0,4)and not row.payload,"actual per-stage native scalar dtype")
    return "F32"if row.value==0 else"F64"
   def grad_enabled(self):return h.is_grad_enabled()
   def close_optimizer(self,optimizer):P.guard(deadline);optimizer.close()
   def storage_identity(self,value):return value.metadata().storage_id
   def tensor_snapshot(self,value):
    P.guard(deadline);metadata=value.metadata()
    need(metadata.dtype in (h.float32,h.float64),"actual floating parameter/step/sum states")
    dtype=0 if metadata.dtype is h.float32 else 4;width=4 if dtype==0 else 8
    raw=value.to_bytes();need(len(raw)==metadata.numel*width,"complete actual dtype logical extent")
    size=metadata.storage_bytes;need(type(size)is int and size>=0 and size%width==0,"complete actual dtype storage extent")
    base=bases.get(id(value))
    if base is None:
     key=session._handle(value);base=storage_views.get(key)
     if base is None:
      base=value.as_strided((size//width,),(1,),storage_offset=0);retained.append(base);storage_views[key]=base
    full=base.to_bytes();need(len(full)==size,"whole actual native Storage read")
    return dict(dtype=dtype,rank=len(metadata.shape),count=metadata.numel,shape=list(metadata.shape),
                strides=list(metadata.strides),storage_offset=metadata.storage_offset_bytes//width,
                storage_nbytes=size,logical_bits=S.bits(raw,width),storage_words=S.bits(full,width),
                requires_grad=bool(metadata.requires_grad),is_leaf=bool(metadata.is_leaf),version=metadata.version)
  def emit(case,index,actual):
   P.guard(deadline);need(case==spec["case"]and index==len(row["stages"]),"fixed case/stage order")
   row["phase"]=actual["stage"];value=norm(actual);want=expected["stages"][index]
   entry=dict(stage=actual["stage"],actual=value,differences=differences(value,want),frame_after_snapshot=session.native._completed)
   row["stages"].append(entry);put(a.output/("case-%02d"%case)/("stage-%02d.json"%index),enc(entry))
   need(not entry["differences"],actual["stage"]+" full fixed Torch difference: "+str(entry["differences"][:4]))
   P.owner_audit(session,row,actual["stage"],deadline)
   entry["frame_after"]=session.native._completed
  with warnings.catch_warnings(record=True) as caught:
   warnings.simplefilter("always")
   complete=S.run_case(spec,Backend(),emit)
  actual_warnings=[dict(category=x.category.__name__,message=str(x.message))for x in caught]
  expected_warnings=[{k:x[k]for k in ("category","message")}for x in expected["warnings"]]
  need(actual_warnings==expected_warnings,"complete original duplicate parameter warnings")
  row["ordinary_return"]={k:v for k,v in complete.items()if k!="stages"}
  need(not differences(row["ordinary_return"],expected["ordinary_return"]),"complete ordinary scenario return")
  need(len(row["stages"])==9 and complete["stages_observed"]==9,"complete nine ordinary stages")
  restored=session.native.command(60080,original_default)
  need(restored.opcode==60080 and restored.value==1 and not restored.payload,"restore original native scalar dtype")
  verified=session.native.command(60081,0)
  need(verified.opcode==60081 and verified.value==original_default and not verified.payload,"actual restored scalar dtype")
  default_restored=True;row["default_scalar_dtype"]["restored"]=verified.value
  row["phase"]="normal-close";P.guard(deadline);session.close()
  row["wire"]=audit_default_dtype_trace(P,trace,row["stages"],spec,row["public53"])
  row["terminal"]=P.ensure_session_gone(session,starting)
  row["complete_saved_files"]={p.name:pin(p.read_bytes())for p in sorted(trace.iterdir())if p.is_file()}
  P.guard(deadline);finish_ok=True;row["status"]="PASS_ACTUAL_NATIVE_DEFAULT_DTYPE_ALL9_FIXED_TORCH_STAGES";row["phase"]="complete"
 except BaseException as ex:
  error=ex;row["failure"]=dict(type=type(ex).__name__,message=str(ex),traceback=traceback.format_exc())
 finally:
  row["warnings"]=[dict(category=x.category.__name__,message=str(x.message),filename=x.filename,lineno=x.lineno)for x in caught]
  row["default_dtype_restored_before_close"]=default_restored
  if not finish_ok:
   if session is not None and not session.native.closed:
    try:session.native.__exit__(type(error)if error else RuntimeError,error,None)
    except BaseException as ex:row["cleanup_failure"]=dict(type=type(ex).__name__,message=str(ex))
   row["remaining_direct_children"]=P.children()
   if session is not None:row["native_exit_after_cleanup"]=session.native._process.poll();row["native_pid_after_cleanup"]=P.process_identity(session.native.pid)
   if trace.exists():row["complete_saved_files"]={p.name:pin(p.read_bytes())for p in sorted(trace.iterdir())if p.is_file()}
  row["finish_ok"]=finish_ok;put(a.output/("case-%02d.RESULT.json"%spec["case"]),enc(row))
  print(json.dumps(dict(case=spec["case"],status=row["status"],phase=row["phase"],stages=len(row["stages"]),failure=row.get("failure"))),flush=True)
 if isinstance(error,P.CohortDeadline):raise error
 need(not row.get("remaining_direct_children"),"no actual native process survives failure")
 return row
def main():
 global IMAGE_PIN
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in("client","client-manifest","image","binding","plan","reference","reference-terminal","scenarios","comparator","output"):ap.add_argument("--"+name,type=Path,required=True)
 ap.add_argument("--binding-sha256",required=True)
 ap.add_argument("--image-bytes",type=int,required=True);ap.add_argument("--image-sha256",required=True)
 a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 need(0<a.image_bytes<=16777216 and len(a.image_sha256)==64 and all(c in "0123456789abcdef"for c in a.image_sha256),"exact explicitly fixed new image identity")
 IMAGE_PIN=(a.image_bytes,a.image_sha256)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)))
 P=module(Path(__file__).with_name("PROC_EXIT_NATIVE_HELPERS.v2.py"),"_original_native_helpers",HELPER_PIN)
 globals()["single_success_record"]=P.single_success_record
 start,cpu=time.monotonic(),time.process_time();deadline=start+120;children_start=resource.getrusage(resource.RUSAGE_CHILDREN)
 def expired(*unused):raise P.CohortDeadline("original complete defaultdtype16 120wall")
 signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,120)
 report=dict(schema="heptatorch.optimizer-default-dtype.public-native16.v1",status="FAIL",cases=[],native_executed=False,
             Torch_executed=False,source_VM_executed=False,damaged_Owner_tests=False,malformed_wire_tests=False,
             aggregate_cgroup_qualification=False,full_Owner_qualification=False,new_global_qualification=False,
             inherited_application_qualification=False,limits=LIMITS)
 try:
  initial=[P.binding(Path(__file__).resolve()),P.binding(Path(__file__).with_name("PROC_EXIT_NATIVE_HELPERS.v2.py"),HELPER_PIN),
           P.binding(a.plan,PLAN_PIN),P.binding(a.reference,REFERENCE_PIN),P.binding(a.reference_terminal,REFERENCE_TERMINAL_PIN),P.binding(a.scenarios,SCENARIO_PIN),P.binding(a.comparator,COMPARATOR_PIN),
           P.binding(a.client_manifest,CLIENT_MANIFEST_PIN),P.binding(a.binding)]
  raw=a.binding.read_bytes();need(pin(raw)["sha256"]==a.binding_sha256,"full fixed current source/native binding")
  binding=json.loads(raw)
  need(binding["schema"]=="heptatorch.optimizer-default-dtype.8e10881b.native65-machine-image-binding.v1"and binding["status"]=="PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING","new whole113/65 admission")
  need(P.strict_equal(binding["original14_limits"],P.ORIGINAL14)and type(binding["source_units"])is int and binding["source_units"]==64 and type(binding["completed_native_processes"])is int and binding["completed_native_processes"]==65 and binding["objects_reused"]is False and binding["native_application_execution_inherited"]is False,"original14 complete65")
  need(binding.get("complete_machine64_actual_admission")is True and binding.get("machine64_source_and_image_bound")is True,"actual complete MACHINE64 of this exact image before new application")
  need((binding["runtime"]["content"]["bytes"],binding["runtime"]["content"]["sha256"])==RUNTIME_PIN,"exact new 8e10881b default-dtype source")
  need((binding["image"]["content"]["bytes"],binding["image"]["content"]["sha256"])==IMAGE_PIN and binding["image"]["path"]==str(a.image),"same real image")
  need((binding["profile"]["content"]["bytes"],binding["profile"]["content"]["sha256"])==PROFILE_PIN,"same full profile")
  need(P.strict_equal(binding["source_counts"],COUNTS)and binding["machine64_imported_calls"]==IMPORTED_CALLS and binding["machine64_units"]==64,"exact source and MACHINE census")
  for item in binding["checked_inputs"]:initial.append(P.binding(Path(item["path"]),(item["content"]["bytes"],item["content"]["sha256"])))
  initial.append(P.binding(a.image,IMAGE_PIN))
  manifest=json.loads(a.client_manifest.read_bytes())
  need(len(manifest)==16 and {p.relative_to(a.client/"heptatorch").as_posix() for p in(a.client/"heptatorch").rglob("*.py")}==set(manifest),"complete current16 client")
  for name,want in manifest.items():initial.append(P.binding(a.client/"heptatorch"/name,(want["bytes"],want["sha256"])))
  report["whole_inputs_before"]=initial;report["image_binding"]=binding
  cases=json.loads(a.plan.read_bytes());reference=json.loads(a.reference.read_bytes())
  need(reference["status"]=="PASS_COMPLETE_FIXED_TORCH_DEFAULT_DTYPE16_144" and reference["completed_cases"]==reference["passed_cases"]==16 and reference["completed_stages"]==144,"complete actual fixed reference")
  need(reference["site_before"]==reference["site_after"] and reference["site_before"]["files"]==15400 and reference["site_before"]["bytes"]==794430212 and reference["site_before"]["whole_population"] is True,"complete original wheel population before and after")
  need(reference["input_bindings_before"]==reference["input_bindings_after"],"complete unchanged reference inputs")
  rt=json.loads(a.reference_terminal.read_bytes())
  need(rt["status"]=="PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL" and rt["exit_code"]==0 and rt["stdout_EOF"] is True and rt["stderr_EOF"] is True and rt["child_reaped"] is True and rt["cleanup_complete"] is True and rt["all_owned_process_identities_gone"] is True and rt["protocol_pass"] is True,"original reference actual terminal")
  need(rt["completed_cases"]==rt["passed_cases"]==16 and rt["completed_stages"]==144 and rt["worker_report"]==pin(a.reference.read_bytes()) and rt["actual_child_CPU_seconds"]<=90 and rt["complete_final_readback_elapsed_seconds"]<=150,"exact16/144 reference report/terminal resource join")
  S=module(a.scenarios,"_exact_frozen_default_dtype_scenarios",SCENARIO_PIN)
  comparison_raw=a.comparator.read_text()
  need(comparison_raw==FROZEN_COMPARATOR_TEXT,"whole frozen comparator embedded verbatim")
  need(len(cases["cases"])==len(reference["cases"])==16 and cases["expected_cases"]==16 and cases["expected_stages"]==144 and list(S.STAGES)==cases["stages"],"all fixed16/144")
  need([(x["optimizer"],x["parameter_dtype_code"],x["default_scalar_dtype"])for x in cases["cases"]]==[(o,d,t)for o in("Adagrad","RMSprop","Adam","AdamW")for d in(0,4)for t in("F32","F64")],"complete fixed optimizer/parameter/default matrix")
  need(P.children()==[],"isolated native worker")
  sys.path.insert(0,str(a.client));import heptatorch as h
  for spec,expected in zip(cases["cases"],reference["cases"]):
   need(spec==expected["spec"] and spec["case"]==expected["case"] and spec["name"]==expected["name"] and expected["status"]=="PASS_COMPLETE_REFERENCE_CASE" and expected["ordinary_return"]["stages_observed"]==9 and len(expected["stages"])==9,"exact whole paired reference case")
   run_case(P,S,h,a,spec,expected,deadline,report)
   usage=resource.getrusage(resource.RUSAGE_CHILDREN)
   need(time.process_time()-cpu+usage.ru_utime+usage.ru_stime-children_start.ru_utime-children_start.ru_stime<=90,"original total worker/native90CPU")
  final=[P.binding(Path(x["path"]))for x in initial]
  need(final==initial,"every full source/image/client/reference input and physical identity unchanged");report["whole_inputs_after"]=final;P.guard(deadline)
  report.update(completed_cases=len(report["cases"]),passed_cases=sum(x["status"]=="PASS_ACTUAL_NATIVE_DEFAULT_DTYPE_ALL9_FIXED_TORCH_STAGES"for x in report["cases"]),completed_stages=sum(len(x["stages"])for x in report["cases"]),
                frames=sum(x.get("wire",{}).get("frames",0)for x in report["cases"]),public53_successes=sum(len(x.get("wire",{}).get("public53_frames",[]))for x in report["cases"]))
  report["status"]="PASS_ACTUAL_NATIVE_DEFAULT_DTYPE16_ALL144_FIXED_TORCH_STAGES"if report["completed_cases"]==report["passed_cases"]==16 and report["completed_stages"]==report["public53_successes"]==144 else"FAIL_ACTUAL_NATIVE_DEFAULT_DTYPE16"
 except BaseException as ex:report["failure"]=dict(type=type(ex).__name__,message=str(ex),traceback=traceback.format_exc())
 finally:
  signal.setitimer(signal.ITIMER_REAL,0);usage=resource.getrusage(resource.RUSAGE_CHILDREN)
  report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,
                reaped_native_CPU_seconds=usage.ru_utime+usage.ru_stime-children_start.ru_utime-children_start.ru_stime,
                configured_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),configured_AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0))
  report["observed_aggregate_CPU_seconds"]=report["CPU_seconds"]+report["reaped_native_CPU_seconds"]
  report["observed_original_resource_bounds"]=report["observed_aggregate_CPU_seconds"]<=90 and report["wall_seconds"]<=120 and report["configured_CPU"]==[90,90]and report["configured_AS"]==[2147483648,2147483648]and report["nice"]==19
  if not report["observed_original_resource_bounds"]:report["semantic_status_before_resource_check"]=report["status"];report["status"]="FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND"
  report["constructor_start_unknown"]=any(x["session_construction_entered"]and not x["session_constructor_returned"]for x in report["cases"])
  if report["constructor_start_unknown"]and report["native_executed"]is False:report["native_executed"]=None
  report["final_direct_children"]=P.children()
  if report["final_direct_children"]:report["status"]="FAIL_NATIVE_CHILDREN_REMAIN"
  put(a.output/"REPORT.json",enc(report));print(json.dumps({k:report.get(k)for k in("status","completed_cases","passed_cases","completed_stages","frames","public53_successes","observed_aggregate_CPU_seconds","wall_seconds","failure")}),flush=True)
 return 0 if report["status"]=="PASS_ACTUAL_NATIVE_DEFAULT_DTYPE16_ALL144_FIXED_TORCH_STAGES"else 1
if __name__=="__main__":raise SystemExit(main())
