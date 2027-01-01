#!/usr/bin/env python3
"""Existing Half/BFloat16 Adam dtype rejection through ordinary legal Tensor APIs."""
import argparse,hashlib,importlib.util,json,os,resource,signal,struct,sys,time,traceback
from pathlib import Path
HELPER=(43508,"1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13")
TRACE_HELPER=(24542,"24d7ab87028cdbbbd4d8537b585fe409055f300e89008daac8f338683bedf551")
IMAGE=(16445440,"c414114764ee30c3d9bd547b535aa69c0c8cf548c158aaae96c9defa08c9b439")
BINDING=(280440,"df964d52b34ca70dc00c5a0d8ac3fa0f8fb656c9412003c5c1cf2a8690e71706")
OPTIM=(43217,"ab85b5e45d53422d00c9c7209598ef317d9c0be280f4dde5075ade9d5a036e30")
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only record")
 need(p.read_bytes()==b,"whole close/readback")
def module(p,n,want):
 b=p.read_bytes();need((len(b),pin(b)["sha256"])==want,"whole fixed helper "+str(p))
 sp=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def trace_audit(P,R,path,row):
 result=P.audit_trace(path);requests=P.frames((path/"requests.frames.bin").read_bytes(),b"HTOWNR01");responses=P.frames((path/"responses.frames.bin").read_bytes(),b"HTOWNS01")
 rejected=[];audits=[]
 for i,((q,_),(r,_))in enumerate(zip(requests,responses)):
  need(q[:8]in(b"HTORCH03",b"HTINSP01",b"HTSTOR01")and struct.unpack_from("<Q",q,16)[0]==len(q),"only normal public packets, no Adam numerical packet")
  count=struct.unpack_from("<Q",q,8)[0];magic,version,n,status=struct.unpack_from("<8s3Q",r)
  need(magic==b"HTORSP03"and version==3,"whole original result schema")
  if status:rejected.append(R.exact_original_float_rankn_fallback(i,requests,responses));continue
  need(n==count,"all complete public replies");offset=32
  for j in range(count):
   op,error,value,size=struct.unpack_from("<4Q",r,offset);offset+=32;words=struct.unpack_from("<8Q",q,32+64*j)
   need(op==words[0]and error==0 and offset+size<=len(r),"complete request/result association")
   payload=r[offset:offset+size];offset+=size
   if op==53:need(value==1 and not payload,"complete public53");audits.append(i+1)
  need(offset==len(r),"complete response EOF")
 need(audits==[x["frame"]for x in row["public53"]]and len(audits)==2,"both legal-stage public53")
 t=json.loads((path/"transport.json").read_bytes());need(t["binary_before"]==t["binary_after"]==dict(bytes=IMAGE[0],sha256=IMAGE[1])and t["automatic_request_retry"]is False,"complete executed image/no retry")
 for name in("requests.frames.bin","responses.frames.bin","frames.jsonl"):need(t[name]=={k:pin((path/name).read_bytes())[k]for k in("bytes","sha256")},"whole transport role")
 need((path/"stderr.bin").read_bytes()==(path/"stdout-after-responses.bin").read_bytes()==b"","actual empty terminal streams")
 result.update(public53=audits,recognized_original_rankn_fallbacks=rejected,Adam_numerical_commands=0);return result

def run_case(P,R,h,a,spec,deadline,report):
 P.guard(deadline);row=dict(case=spec["case"],spec=spec,status="FAIL",phase="start",public53=[],session_construction_entered=False,session_constructor_returned=False,native_process_started=None)
 report["cases"].append(row);path=a.output/("case-%02d"%spec["case"]);starting=P.children();session=None;error=None;finish_ok=False;opt=None;retained=[]
 try:
  row["session_construction_entered"]=True
  session=h.TensorSession(a.image,expected_sha256=IMAGE[1],trace_directory=path,timeout=min(15,deadline-time.monotonic()))
  row["session_constructor_returned"]=True;row["native_process_started"]=True;report["native_executed"]=True
  ident=P.process_identity(session.native.pid);need(ident and ident["ppid"]==os.getpid()and ident["pgrp"]==ident["session"]==ident["pid"],"owned actual native process");row["native_process"]=ident
  with(a.output/"NATIVE_CHILDREN.jsonl").open("a")as f:f.write(json.dumps(ident,sort_keys=True)+"\n");f.flush()
  dtype={5:h.float16,6:h.bfloat16}[spec["dtype"]];shape=tuple(spec["shape"]);strides=tuple([1]*spec["rank"]);need(shape==tuple([1]*spec["rank"]),"predeclared lawful one-element shape")
  for label in("parameter","gradient"):
   words=spec[label]["storage_bits"];need(len(words)==1 and spec[label]["logical_bits"]==words and spec[label]["strides"]==list(strides)and spec[label]["storage_offset"]==0,"complete declared two-byte input");raw=struct.pack("<H",words[0]);base=session.from_bytes(raw,(1,),dtype=dtype);t=base.as_strided(shape,strides).detach();retained.extend((base,t));need(base.to_bytes()==raw and t.to_bytes()==raw,"whole literal data")
   if label=="parameter":p=t;p.requires_grad_(True)
   else:g=t
  p.grad=g;need(p.grad is g,"legal gradient assignment identity")
  def snapshot(t):
   m=t.metadata();return dict(dtype=m.dtype.value,rank=len(m.shape),shape=list(m.shape),strides=list(m.strides),count=m.numel,storage_offset_bytes=m.storage_offset_bytes,storage_bytes=m.storage_bytes,version=m.version,incarnation=m.incarnation,storage_id=m.storage_id,version_id=m.version_id,requires_grad=m.requires_grad,is_leaf=m.is_leaf,logical_hex=t.to_bytes().hex())
  row["before"]=dict(parameter=snapshot(p),gradient=snapshot(g));P.owner_audit(session,row,"before-constructor",deadline)
  row["phase"]="public-constructor";start=session.native._completed;cls=h.optim.Adam if spec["optimizer"]=="Adam"else h.optim.AdamW
  cfg=dict(spec["config"]);cfg["betas"]=tuple(cfg["betas"])
  try:opt=cls([p],**cfg);row["constructor"]=dict(returned=True,exception=None)
  except BaseException as e:
   if isinstance(e,P.CohortDeadline):raise
   row["constructor"]=dict(returned=False,exception=dict(type=type(e).__name__,message=str(e)))
  row["constructor_frames"]=dict(before=start,after=session.native._completed)
  expected=dict(type="NotImplementedError",message="native Adam currently exposes F32/F64 parameters")
  need(row["constructor"]["exception"]==expected,"exact existing legal dtype boundary")
  need(opt is None,"existing low-precision dtype gate refuses construction")
  row["after"]=dict(parameter=snapshot(p),gradient=snapshot(g));need(row["before"]==row["after"]and p.grad is g,"constructor leaves all observed tensor fields unchanged")
  P.owner_audit(session,row,"after-constructor",deadline);P.guard(deadline);session.close();row["wire"]=trace_audit(P,R,path,row);row["terminal"]=P.ensure_session_gone(session,starting);P.guard(deadline)
  finish_ok=True;row["status"]="PASS_ACTUAL_EXISTING_PUBLIC_BOUNDARY";row["phase"]="completed";row["Half_BFloat16_Adam_compatibility"]=False
 except BaseException as e:error=e;row["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  if not finish_ok:
   if session is not None and not session.native.closed:
    try:session.native.__exit__(type(error)if error else RuntimeError,error,None)
    except BaseException as e:row["cleanup_failure"]=dict(type=type(e).__name__,message=str(e))
   row["remaining_direct_children"]=P.children()
   if session is not None:row["native_exit_after_cleanup"]=session.native._process.poll();row["native_pid_after_cleanup"]=P.process_identity(session.native.pid)
   else:row["native_process_started"]=None
  row["finish_ok"]=finish_ok
  if path.exists():row["complete_saved_files"]={p.name:pin(p.read_bytes())for p in sorted(path.iterdir())if p.is_file()}
  put(a.output/("case-%02d.RESULT.json"%spec["case"]),enc(row));print(json.dumps(dict(case=spec["case"],status=row["status"],dtype=spec["dtype"],rank=spec["rank"],optimizer=spec["optimizer"],constructor=row.get("constructor"),failure=row.get("failure"))),flush=True)
 if isinstance(error,P.CohortDeadline):raise error
 need(not row.get("remaining_direct_children"),"no leaked native child")

def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in("client","client-manifest","image","binding","plan","output"):ap.add_argument("--"+k,type=Path,required=True)
 ap.add_argument("--client-manifest-sha256",required=True);ap.add_argument("--plan-sha256",required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)))
 P=module(Path(__file__).with_name("PROC_EXIT_NATIVE_HELPERS.v2.py"),"adam_f64_original_helpers",HELPER);R=module(Path(__file__).with_name("ORIGINAL_PUBLIC_TRACE_READER.py"),"adam_f64_original_trace_reader",TRACE_HELPER);R.single_success_record=P.single_success_record
 start,cpu=time.monotonic(),time.process_time();deadline=start+120;child_initial=resource.getrusage(resource.RUSAGE_CHILDREN)
 def expired(*unused):raise P.CohortDeadline("original120-second complete legal Adam boundary cohort")
 signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,120)
 report=dict(schema="heptatorch.adam-lowprecision.existing-public-boundary.v1",status="FAIL",native_executed=False,Torch_executed=False,source_VM_executed=False,ordinary_valid_inputs_only=True,damaged_Owner_or_malformed_wire_tests=False,aggregate_cgroup_qualification=False,full_Owner_qualification=False,new_global_qualification=False,Half_BFloat16_Adam_compatibility=False,HIA_Adam_update_executed=False,cases=[],limits=LIMITS);initial=[]
 try:
  initial=[P.binding(Path(__file__).resolve()),P.binding(Path(__file__).with_name("PROC_EXIT_NATIVE_HELPERS.v2.py"),HELPER),P.binding(Path(__file__).with_name("ORIGINAL_PUBLIC_TRACE_READER.py"),TRACE_HELPER),P.binding(a.plan),P.binding(a.binding,BINDING),P.binding(a.client_manifest),P.binding(a.image,IMAGE)]
  br=json.loads(a.binding.read_bytes());need(br["schema"]=="heptatorch.adam-f64.native65-image-binding.v1"and br["status"]=="PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING","whole actual source/image input, not inherited application result")
  need(P.strict_equal(br["original14_limits"],P.ORIGINAL14)and br["source_units"]==64 and br["completed_native_processes"]==65 and br["objects_reused"]is False and br["native_application_execution_inherited"]is False,"all fixed source/build/14caps")
  need(br["runtime"]["content"]["sha256"]=="fce3c16f1d1657c14f54b73fafa6974815951ec81f16f9eb2ea4406cffe787ac"and br["image"]["path"]==str(a.image)and(br["image"]["content"]["bytes"],br["image"]["content"]["sha256"])==IMAGE,"exact same fce3 F64-inline candidate input; not a new high-rank-source qualification")
  for x in br["checked_inputs"]:
   got=P.binding(Path(x["path"]),(x["content"]["bytes"],x["content"]["sha256"]));need(got["content"]==x["content"]and list(got["physical"])==x["physical"],"complete fixed source/native physical binding");initial.append(got)
  need(pin(a.client_manifest.read_bytes())["sha256"]==a.client_manifest_sha256 and pin(a.plan.read_bytes())["sha256"]==a.plan_sha256,"fixed complete plan/manifest")
  manifest=json.loads(a.client_manifest.read_bytes());need(len(manifest)==14 and set(manifest)=={p.name for p in(a.client/"heptatorch").glob("*.py")},"complete old14 client")
  for name,want in manifest.items():
   got=P.binding(a.client/"heptatorch"/name,(want["bytes"],want["sha256"]));need(got["content"]==want,"whole old client");initial.append(got)
  need((manifest["optim.py"]["bytes"],manifest["optim.py"]["sha256"])==OPTIM,"unmodified old Adam client")
  plan=json.loads(a.plan.read_bytes());want=[dict(case=i,optimizer=optimizer,dtype=dtype,rank=rank)for i,(optimizer,dtype,rank)in enumerate((o,d,r)for o in("Adam","AdamW")for d in(5,6)for r in(0,4,5))]
  need([{k:x[k]for k in("case","optimizer","dtype","rank")}for x in plan["cases"]]==want and P.children()==[],"all12 predeclared legal cases/isolated worker");report["whole_inputs_before"]=initial;report["image_binding"]=br
  sys.path.insert(0,str(a.client));import heptatorch as h
  for spec in plan["cases"]:
   run_case(P,R,h,a,spec,deadline,report)
   usage=resource.getrusage(resource.RUSAGE_CHILDREN);need(time.process_time()-cpu+usage.ru_utime+usage.ru_stime-child_initial.ru_utime-child_initial.ru_stime<=90,"observed aggregate original90 CPU")
  final=[P.binding(Path(x["path"]))for x in initial];need(final==initial,"all fixed inputs/identities unchanged");report["whole_inputs_after"]=final;P.guard(deadline)
  report["completed_cases"]=len(report["cases"]);report["passed_cases"]=sum(x["status"]=="PASS_ACTUAL_EXISTING_PUBLIC_BOUNDARY"for x in report["cases"]);report["completed_stages"]=report["passed_cases"];report["frames"]=sum(x.get("wire",{}).get("frames",0)for x in report["cases"])
  report["status"]="PASS_ACTUAL_12_LEGAL_BOUNDARIES_WITH_LOWP_UNIMPLEMENTED"if report["completed_cases"]==report["passed_cases"]==12 else"FAIL"
 except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  signal.setitimer(signal.ITIMER_REAL,0);usage=resource.getrusage(resource.RUSAGE_CHILDREN)
  report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,reaped_native_CPU_seconds=usage.ru_utime+usage.ru_stime-child_initial.ru_utime-child_initial.ru_stime,configured_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),configured_AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0))
  report["observed_aggregate_CPU_seconds"]=report["CPU_seconds"]+report["reaped_native_CPU_seconds"];report["observed_original_resource_bounds"]=report["observed_aggregate_CPU_seconds"]<=90 and report["wall_seconds"]<=120 and report["configured_CPU"]==[90,90]and report["configured_AS"]==[2147483648,2147483648]and report["nice"]==19
  if not report["observed_original_resource_bounds"]:report["semantic_status_before_resource_check"]=report["status"];report["status"]="FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND"
  report["constructor_start_unknown"]=any(x["session_construction_entered"]and not x["session_constructor_returned"]for x in report["cases"])
  if report["constructor_start_unknown"]and report["native_executed"]is False:report["native_executed"]=None
  report["final_direct_children"]=P.children()
  if report["final_direct_children"]:report["status"]="FAIL_NATIVE_CHILDREN_REMAIN"
  put(a.output/"REPORT.json",enc(report));print(json.dumps({k:report.get(k)for k in("status","completed_cases","passed_cases","frames","observed_aggregate_CPU_seconds","wall_seconds","failure")}),flush=True)
 return 0 if report["status"]=="PASS_ACTUAL_12_LEGAL_BOUNDARIES_WITH_LOWP_UNIMPLEMENTED"else 1
if __name__=="__main__":raise SystemExit(main())
