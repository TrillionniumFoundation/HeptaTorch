#!/usr/bin/env python3
"""Actual public SGD with legal repeated parameters; all arithmetic stays in HIA."""
import argparse,hashlib,importlib.util,json,math,os,resource,signal,struct,sys,time,traceback
from pathlib import Path
PLAN=(64488,"cce711edbd83e40ad6cdee26db5f0d70bdf87b516a141770ca18ecafe2fc093e")
REFERENCE=(2052861,"261a77d0a740f4190cc2129cb62849758f1683794a9c483d42315058a6e7ed00")
SCENARIO=(6371,"fcb690a3640f45f142e7d35c3c1e39f0a6191421f0cc3eee5caa3a08cf956184")
HELPER=(43508,"1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13")
IMAGE=(16441344,"0193559b3183d252b90ccfd4dfa93fa7b52c6e612836fb5528de061833001d8d")
BINDING=(278078,"9cb052043729944edeb2e6ca0835931e8fe575ebc648d6e6c85a8881f8b05c38")
OPTIM={"baseline":(42121,"c0a8abb602d48b5a9da942a03470376df9f141f2d5022018e8311fc6b9f2fc1d"),
       "candidate":(43013,"3e659af1adaed6a70145e6b783d5b2193207577d42de0d0212656f5cc4953d75")}
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19)
WIDTH={0:4,4:8,5:2,6:2};FORMAT={0:"I",4:"Q",5:"H",6:"H"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def norm(v):return json.loads(json.dumps(v,allow_nan=False))
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only record")
 need(p.read_bytes()==b,"whole close readback")
def module(p,n,want):
 b=p.read_bytes();need((len(b),pin(b)["sha256"])==want,"fixed complete helper "+str(p))
 sp=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def differences(a,b,path="$"):
 if type(a)is not type(b):return[dict(path=path,actual=a,expected=b)]
 if isinstance(a,dict):
  if a.keys()!=b.keys():return[dict(path=path,actual_keys=sorted(a),expected_keys=sorted(b))]
  return[d for k in a for d in differences(a[k],b[k],path+"."+str(k))]
 if isinstance(a,list):
  if len(a)!=len(b):return[dict(path=path,actual_length=len(a),expected_length=len(b))]
  return[d for i,(x,y)in enumerate(zip(a,b))for d in differences(x,y,path+"["+str(i)+"]")]
 return[]if a==b else[dict(path=path,actual=a,expected=b)]

def exact_original_float_rankn_fallback(index, requests, responses):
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
    need(version == 1 and code in (0,4,5,6) and rank <= 64 and len(fields) == 14+2*rank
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
    need(typed_value == dtype == code and width == {0:4,4:8,5:2,6:2}[code] and incarnation != 0
         and leaf in (0,1) and typed_view == view,
         'all four fixed floating dtype/width/leaf/alias obligations')
    row.update(typed_frame=index+3, rank=rank, dtype=code, complete_metadata=pin(payload),
               complete_typed_metadata=pin(typed_payload))
    return row

def audit_sgd_trace(P,path,row,image_pin):
 base=P.audit_trace(path)
 requests=P.frames((path/"requests.frames.bin").read_bytes(),b"HTOWNR01")
 responses=P.frames((path/"responses.frames.bin").read_bytes(),b"HTOWNS01")
 commands=[];audits=[];fallbacks=[]
 for index,((q,_),(r,_))in enumerate(zip(requests,responses)):
  need(q[:8]in(b"HTORCH03",b"HTINSP01",b"HTSTOR01",b"HTOPT066")and struct.unpack_from("<Q",q,16)[0]==len(q),"complete original request header")
  count=struct.unpack_from("<Q",q,8)[0];magic,version,response_count,status=struct.unpack_from("<8s3Q",r)
  need(magic==b"HTORSP03"and version==3,"original complete response schema")
  if status:
   fallbacks.append(exact_original_float_rankn_fallback(index,requests,responses));continue
  need(response_count==count,"all successful command/result populations");cursor=32
  for j in range(count):
   words=struct.unpack_from("<8Q",q,32+64*j)
   need(cursor+32<=len(r),"complete native record header")
   op,error,value,length=struct.unpack_from("<4Q",r,cursor);cursor+=32
   need(op==words[0]and error==0 and cursor+length<=len(r),"complete native command/result association")
   payload=r[cursor:cursor+length];cursor+=length
   if op in(9,61130):
    item=dict(frame=index+1,command_index=j,opcode=op,value=value,request_words=list(words))
    if op==9:
     need(words[3:]==(0,)*5 and value==1 and not payload,"exact original plain F32 SGD reply")
     item.update(mode=0,parameter_handle=words[1],lr_bits=words[2])
    elif words[1]==1:
     need(words[4:]==(0,)*4 and value==1 and not payload,"exact original plain F64 SGD reply")
     item.update(mode=1,parameter_handle=words[2],lr_bits=words[3])
    else:
     mode=words[1];need(mode in(4,5)and count==1 and words[5:]==(0,0,0)and words[4]>=96 and words[4]%8==0 and words[4]+48==len(q),"exact original stateful SGD command")
     need(payload==struct.pack("<2Q",mode,0),"original stateful no-error reply")
     item.update(mode=mode,parameter_handle=words[2],previous_momentum_handle=words[3],config_words=list(struct.unpack_from("<6Q",q,words[4])))
    commands.append(item)
   elif op==53:
    need(value==1 and not payload,"all native public53 success");audits.append(index+1)
  need(cursor==len(r),"whole native response EOF")
 matched=[]
 for action in row["native_actions"]:
  expected=action["expected_updates"];selected=[x for x in commands if action["frame_before"]<x["frame"]<=action["frame_after"]]
  need(len(selected)==len(expected),"all ordered occurrences, without duplicate suppression or extra update")
  for actual,want in zip(selected,expected):
   need(actual["mode"]==want["mode"]and actual["parameter_handle"]==want["parameter_handle"],"exact per-occurrence ordered native parameter")
   if want["mode"]in(4,5):
    need(actual["previous_momentum_handle"]==want["previous_momentum_handle"]and actual["config_words"]==want["config_words"],"whole native config and shared prior momentum identity")
    if want["momentum"]:
     need(actual["value"]!=0 and (not want["previous_momentum_handle"]or actual["value"]==want["previous_momentum_handle"]),"native momentum result identity")
    else:need(actual["value"]==0,"no momentum allocation when disabled")
   else:need(actual["lr_bits"]==want["lr_bits"],"exact original plain learning-rate bits")
   matched.append((actual["frame"],actual["command_index"]))
  if expected:
   for name,handle in action["momentum_handles_after"].items():
    relevant=[(x,w)for x,w in zip(selected,expected)if w["name"]==name and w.get("momentum")]
    if relevant:need(handle==relevant[-1][0]["value"],"last occurrence installs the shared momentum state")
 need(len(matched)==len(commands)and len(set(matched))==len(commands),"every numerical command joins one fixed API action")
 need(audits==[x["frame"]for x in row["public53"]],"complete public53 identity join")
 transport=json.loads((path/"transport.json").read_bytes())
 need(transport["binary_before"]==transport["binary_after"]==dict(bytes=image_pin[0],sha256=image_pin[1]),"whole actual executable before/after")
 need(transport["automatic_request_retry"]is False,"no native request retry")
 for name in("requests.frames.bin","responses.frames.bin","frames.jsonl"):
  need(transport[name]=={k:pin((path/name).read_bytes())[k]for k in("bytes","sha256")},"complete original transport role")
 need((path/"stderr.bin").read_bytes()==(path/"stdout-after-responses.bin").read_bytes()==b"","actual empty terminal files")
 base.update(ordered_SGD_commands=commands,public53_frames=audits,recognized_original_rankn_fallbacks=fallbacks,complete_stdout_EOF=True,complete_stderr_EOF=True)
 return base

def run_case(P,S,h,a,spec,expected,deadline,report):
 P.guard(deadline);row=dict(case=spec["case"],spec=spec,status="FAIL",phase="start",public53=[],native_actions=[],session_construction_entered=False,session_constructor_returned=False,native_process_started=None)
 report["cases"].append(row);trace=a.output/("case-%02d"%spec["case"]);starting=P.children();session=None;err=None;finish_ok=False;retained=[];bases={};views={}
 try:
  row["session_construction_entered"]=True
  session=h.TensorSession(a.image,expected_sha256=IMAGE[1],trace_directory=trace,timeout=min(15,deadline-time.monotonic()))
  row["session_constructor_returned"]=True;row["native_process_started"]=True;report["native_executed"]=True
  ident=P.process_identity(session.native.pid);need(ident and ident["ppid"]==os.getpid()and ident["pgrp"]==ident["session"]==ident["pid"],"unique actual owned native process");row["native_process"]=ident
  with(a.output/"NATIVE_CHILDREN.jsonl").open("a")as f:f.write(json.dumps(ident,sort_keys=True)+"\n");f.flush()
  class Adapter:
   def guard(self):P.guard(deadline)
   def construct(self,t,role,second):
    self.guard();d=t["dtype"];width=WIDTH[d];rs=t[role];words=[v^(1<<(8*width-1))for v in rs["storage_bits"]]if second else rs["storage_bits"]
    raw=struct.pack("<"+FORMAT[d]*len(words),*words);dtype={0:h.float32,4:h.float64,5:h.float16,6:h.bfloat16}[d]
    base=session.from_bytes(raw,(len(words),),dtype=dtype);out=base.as_strided(tuple(t["shape"]),tuple(rs["strides"]),storage_offset=rs["storage_offset"]).detach()
    if role=="parameter":out.requires_grad_(True)
    retained.extend((base,out));bases[id(out)]=base;need(base.to_bytes()==raw,"complete literal input storage")
    return out
   def optimizer(self,groups):return h.optim.SGD(groups)
   def snapshot(self,t):
    self.guard()
    if t is None:return None
    m=t.metadata();d=m.dtype.value;need(d in WIDTH,"four floating dtype fixture")
    width=WIDTH[d];fmt=FORMAT[d];raw=t.to_bytes();size=m.storage_bytes
    need(len(raw)==width*m.numel and type(size)is int and size>=0 and size%width==0,"complete typed logical and storage extents")
    base=bases.get(id(t))
    if base is None:
     key=session._handle(t);base=views.get(key)
     if base is None:base=t.as_strided((size//width,),(1,),storage_offset=0);retained.append(base);views[key]=base
    full=base.to_bytes();need(len(full)==size,"complete actual storage read")
    return dict(dtype=d,rank=len(m.shape),shape=list(m.shape),strides=list(m.strides),count=m.numel,version=m.version,logical_bits=list(struct.unpack("<"+fmt*m.numel,raw)),storage_words=list(struct.unpack("<"+fmt*(size//width),full)),storage_nbytes=size,storage_offset=m.storage_offset_bytes//width,is_leaf=m.is_leaf,requires_grad=m.requires_grad)
   def action_begin(self,call,opt,current_grads,reverse):
    self.guard();label=call["label"];action=dict(label=label,frame_before=session.native._completed,expected_updates=[],momentum_handles_after={});row["native_actions"].append(action);self.action=action;self.opt=opt;self.reverse=reverse
    if label not in("step1","step2","step3_after_load","no_gradient_step","step4"):return
    info={t["name"]:t for t in spec["parameters"]}
    stateful=any(g["momentum"]or g["weight_decay"]or g["maximize"]or any(len(info[reverse[id(p)]]["shape"])>4 or info[reverse[id(p)]]["dtype"]in(5,6)for p in g["params"])or not math.isfinite(g["lr"])or(g["lr"]>3.4028234663852886e38 and any(info[reverse[id(p)]]["dtype"]==0 for p in g["params"]))for g in opt.param_groups)
    for g in opt.param_groups:
     for p in g["params"]:
      name=reverse[id(p)]
      if current_grads[name]is None:continue
      d=info[name]["dtype"];item=dict(name=name,parameter_handle=session._handle(p))
      if stateful:
       old=opt.state.get(p,{}).get("momentum_buffer")if g["momentum"]else None
       item.update(mode=5 if d in(5,6)else 4,momentum=bool(g["momentum"]),previous_momentum_handle=0 if old is None else session._handle(old),config_words=list(struct.unpack("<6Q",struct.pack("<4d2Q",g["lr"],g["momentum"],g["dampening"],g["weight_decay"],int(g["nesterov"]),int(g["maximize"])))))
      else:item.update(mode=1 if d==4 else 0,lr_bits=struct.unpack("<Q"if d==4 else"<I",struct.pack("<d"if d==4 else"<f",g["lr"]))[0])
      action["expected_updates"].append(item)
   def action_end(self,call):
    self.action["frame_after"]=session.native._completed
    if self.opt is not None and call.get("exception")is None:
     self.action["momentum_handles_after"]={self.reverse[id(p)]:0 if v.get("momentum_buffer")is None else session._handle(v["momentum_buffer"])for p,v in self.opt.state.items()}
   def observe(self,value):
    self.guard();actual=norm(value);want=expected["stages"][len(row["stages"])-1]
    ds=differences(actual,want);row.setdefault("stage_checks",[]).append(dict(label=value["label"],differences=ds,frame=session.native._completed))
    need(not ds,value["label"]+" exact fixed Torch stage mismatch: "+str(ds[:4]))
   def audit(self,label):P.owner_audit(session,row,label,deadline)
  artifacts=S.run(spec,Adapter(),row);retained.append(artifacts)
  for key in("calls","checkpoint","warnings"):
   ds=differences(norm(row[key]),expected[key]);row.setdefault("final_checks",{})[key]=ds;need(not ds,"complete scenario "+key)
  need(len(row["stages"])==len(spec["stage_order"])==len(row["public53"]),"complete fixed observations and public53")
  row["phase"]="normal-close";P.guard(deadline);session.close()
  row["wire"]=audit_sgd_trace(P,trace,row,IMAGE);row["terminal"]=P.ensure_session_gone(session,starting);P.guard(deadline)
  finish_ok=True;row["status"]="PASS_ACTUAL_NATIVE_SGD_COMPLETE_FIXED_TORCH_CASE";row["phase"]="completed"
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
  put(a.output/("case-%02d.RESULT.json"%spec["case"]),enc(row));print(json.dumps(dict(case=spec["case"],status=row["status"],phase=row["phase"],stages=len(row.get("stages",[])),frames=row.get("wire",{}).get("frames"),failure=row.get("failure"))),flush=True)
 if isinstance(err,P.CohortDeadline):raise err
 need(not row.get("remaining_direct_children"),"no native child leak after failed case")
 return row

def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in("client","client-manifest","image","binding","plan","reference","output"):ap.add_argument("--"+k,type=Path,required=True)
 ap.add_argument("--client-kind",choices=("baseline","candidate"),required=True);ap.add_argument("--client-manifest-sha256",required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)))
 P=module(Path(__file__).with_name("PROC_EXIT_NATIVE_HELPERS.v2.py"),"duplicate_original_native_helpers",HELPER);S=module(Path(__file__).with_name("SCENARIO_PUBLIC_SGD26.v1.py"),"duplicate_public_scenario",SCENARIO)
 globals()["single_success_record"]=P.single_success_record
 start,cpu=time.monotonic(),time.process_time();deadline=start+120;child_initial=resource.getrusage(resource.RUSAGE_CHILDREN)
 def expired(*unused):raise P.CohortDeadline("original120-second complete native26 cohort")
 signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,120)
 report=dict(schema="heptatorch.sgd-duplicate.actual-native26.v1",status="FAIL",client_kind=a.client_kind,native_executed=False,Torch_executed=False,source_VM_executed=False,ordinary_valid_inputs_only=True,damaged_Owner_or_malformed_wire_tests=False,aggregate_cgroup_qualification=False,full_Owner_qualification=False,new_global_qualification=False,inherited_application_qualification=False,cases=[],limits=LIMITS)
 initial=[]
 try:
  initial=[P.binding(Path(__file__).resolve()),P.binding(Path(__file__).with_name("PROC_EXIT_NATIVE_HELPERS.v2.py"),HELPER),P.binding(Path(__file__).with_name("SCENARIO_PUBLIC_SGD26.v1.py"),SCENARIO),P.binding(a.plan,PLAN),P.binding(a.reference,REFERENCE),P.binding(a.binding,BINDING),P.binding(a.client_manifest)]
  br=json.loads(a.binding.read_bytes());need(br["schema"]=="heptatorch.sgd-duplicate.native65-image-binding.v1"and br["status"]=="PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING","fixed whole new image binding")
  need(P.strict_equal(br["original14_limits"],P.ORIGINAL14)and br["source_units"]==64 and br["completed_native_processes"]==65 and br["objects_reused"]is False and br["native_application_execution_inherited"]is False,"whole original14caps and complete65")
  need(br["runtime"]["content"]["sha256"]=="38b5a8b26f883d6de0a239994b9281fa911893681357752c238cfbb305b53bac"and br["image"]["path"]==str(a.image)and(br["image"]["content"]["bytes"],br["image"]["content"]["sha256"])==IMAGE,"explicit same38b5 MOV32 image, no other native identity")
  initial.append(P.binding(a.image,IMAGE))
  for x in br["checked_inputs"]:
   got=P.binding(Path(x["path"]),(x["content"]["bytes"],x["content"]["sha256"]));need(got["content"]==x["content"]and list(got["physical"])==x["physical"],"full source/native fixed same physical binding");initial.append(got)
  need(pin(a.client_manifest.read_bytes())["sha256"]==a.client_manifest_sha256,"explicit full client manifest")
  manifest=json.loads(a.client_manifest.read_bytes());need(len(manifest)==14 and set(manifest)=={p.name for p in(a.client/"heptatorch").glob("*.py")},"exact whole client14")
  for name,want in manifest.items():
   got=P.binding(a.client/"heptatorch"/name,(want["bytes"],want["sha256"]));need(got["content"]==want,"whole three-hash client");initial.append(got)
  need((manifest["optim.py"]["bytes"],manifest["optim.py"]["sha256"])==OPTIM[a.client_kind],"exact baseline/candidate optimizer identity")
  report["whole_inputs_before"]=initial;report["image_binding"]=br
  plan=json.loads(a.plan.read_bytes());reference=json.loads(a.reference.read_bytes())
  need(reference["status"]=="PASS_ACTUAL_FIXED_TORCH_SGD26_ALL261"and reference["Torch_executed"]is True and reference["native_HIA_executed"]is False and reference["source_VM_executed"]is False and reference["completed_cases"]==reference["passed_cases"]==26 and reference["completed_stages"]==261,"complete actual fixed Torch26 reference")
  need(len(plan["cases"])==len(reference["cases"])==26 and P.children()==[],"whole fixed cohort/isolated worker")
  sys.path.insert(0,str(a.client));import heptatorch as h
  for spec,expected in zip(plan["cases"],reference["cases"]):
   P.guard(deadline);need(P.strict_equal(spec,expected["spec"])and len(expected["stages"])==len(spec["stage_order"]),"exact unchanged predeclared case/reference")
   run_case(P,S,h,a,spec,expected,deadline,report)
   usage=resource.getrusage(resource.RUSAGE_CHILDREN);need(time.process_time()-cpu+usage.ru_utime+usage.ru_stime-child_initial.ru_utime-child_initial.ru_stime<=90,"complete observed worker-plus-native90 CPU")
  final=[P.binding(Path(x["path"]))for x in initial];need(final==initial,"whole inputs and physical identities unchanged");report["whole_inputs_after"]=final;P.guard(deadline)
  report["completed_cases"]=len(report["cases"]);report["passed_cases"]=sum(x["status"]=="PASS_ACTUAL_NATIVE_SGD_COMPLETE_FIXED_TORCH_CASE"for x in report["cases"]);report["completed_stages"]=sum(len(x.get("stages",[]))for x in report["cases"])
  report["frames"]=sum(x.get("wire",{}).get("frames",0)for x in report["cases"]);report["public53_successes"]=sum(len(x.get("wire",{}).get("public53_frames",[]))for x in report["cases"]);report["actual_SGD_commands"]=sum(len(x.get("wire",{}).get("ordered_SGD_commands",[]))for x in report["cases"])
  report["status"]="PASS_ACTUAL_NATIVE_SGD26_ALL261_FIXED_TORCH_STAGES"if report["completed_cases"]==report["passed_cases"]==26 and report["completed_stages"]==report["public53_successes"]==261 else"FAIL_ACTUAL_NATIVE_SGD26"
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
  put(a.output/"REPORT.json",enc(report));print(json.dumps({k:report.get(k)for k in("status","client_kind","completed_cases","passed_cases","completed_stages","frames","public53_successes","actual_SGD_commands","observed_aggregate_CPU_seconds","wall_seconds","failure")}),flush=True)
 return 0 if report["status"]=="PASS_ACTUAL_NATIVE_SGD26_ALL261_FIXED_TORCH_STAGES"else 1
if __name__=="__main__":raise SystemExit(main())

