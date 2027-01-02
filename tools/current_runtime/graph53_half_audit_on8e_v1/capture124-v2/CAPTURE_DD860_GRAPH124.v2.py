#!/usr/bin/env python3
"""Capture the exact new 124-frame public-graph refusal; preserve its complete lawful Owner bytes."""
import ctypes,gzip,hashlib,importlib.util,json,os,re,resource,signal,struct,sys,time,traceback
from pathlib import Path
ROOT=Path("/home/qq/HeptaTorch-work/precision-dd860-graph53-review-r71-v1/capture124-v2")
OUT=ROOT/"actual-v1/result"
BASIS=Path("/home/qq/HeptaTorch-work/source-dd860-graph12-strict-v2-r71-v1/actual-native12-v1/result")
IMAGE=Path("/home/qq/HeptaTorch-work/root-dd860ee8-native-r70-v1/native65/cold/heptatorch")
CLIENT=Path("/home/qq/HeptaTorch-work/source-adagrad-f64-step-and-lease-r71-v3/complete113-v1/client/heptatorch")
INPUTS=Path("/home/qq/HeptaTorch-work/owner-cast56-followup-r68-v1/diagnostic-inputs-v1")
CASES=(10,)
LIMITS=dict(CPU_seconds=90,worker_wall_seconds=120,outer_wall_seconds=150,address_space_bytes=2147483648,maximum_VM_steps=20000000)
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
 return dict(path=str(p),content=pin(b))
def identity(p):
 s=p.stat();return[str(s.st_dev),str(s.st_ino),str(s.st_size),str(s.st_mtime_ns),str(s.st_ctime_ns),str(s.st_mode)]
def bind(p,w=None):
 s=identity(p);b=p.read_bytes();v=pin(b);assert identity(p)==s and not p.is_symlink()
 if w:assert all(v[k]==x for k,x in w.items()),(str(p),v,w)
 return dict(path=str(p),content=v,physical_decimal_strings=s)
def load(p,name):
 sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sys.modules[name]=m;sp.loader.exec_module(m);return m
def frames(raw,magic):
 out=[];at=0
 while at<len(raw):
  assert at+16<=len(raw);m,n=struct.unpack_from("<8sQ",raw,at);assert m==magic and 32<=n<=1048576 and at+16+n<=len(raw)
  out.append(raw[at+16:at+16+n]);at+=16+n
 assert at==len(raw);return out
def proc(pid):
 try:
  raw=Path("/proc/%d/stat"%pid).read_bytes()
 except FileNotFoundError:return None
 end=raw.rfind(b")");a=raw[end+2:].split();assert int(raw[:raw.find(b"(")].strip())==pid and len(a)>=20
 return dict(pid=pid,ppid=int(a[1]),pgrp=int(a[2]),session=int(a[3]),start_ticks=str(int(a[19])),state=a[0].decode())
def children():
 p=Path("/proc/%d/task/%d/children"%(os.getpid(),os.getpid()));return [int(x)for x in p.read_text().split()]
def guard():
 if time.monotonic()>=DEADLINE:raise TimeoutError("original 120 second worker deadline")
def alarm(signum,frame):raise TimeoutError("original 120 second worker alarm")
def funcs(raw):
 ms=list(re.finditer(rb"^fn ([A-Za-z_0-9]+)\(",raw,re.M))
 return{m[1].decode():raw[m.start():(ms[i+1].start()if i+1<len(ms)else len(raw))].decode()for i,m in enumerate(ms)}
def ref_status(b):
 magic,version,count,status=struct.unpack_from("<8s3Q",b);assert magic==b"HTORSP03"and version==3
 if status:assert count==0 and len(b)==32
 return status
def case_run(case,native,owner,report):
 row=dict(case=case,status="FAIL",frames=[],captures=[],source_observations=[],native_process_started=False);report["cases"].append(row)
 path=OUT/("case-%03d"%case);path.mkdir();old=json.loads((BASIS/("case-%03d.RESULT.json"%case)).read_bytes());before=[];n=None;finish=False
 try:
  for name,w in old["complete_saved_files"].items():before.append(bind(BASIS/("case-%03d"%case)/name,w))
  qr=(BASIS/("case-%03d"%case)/"requests.frames.bin").read_bytes();rr=(BASIS/("case-%03d"%case)/"responses.frames.bin").read_bytes()
  qs,rs=frames(qr,b"HTOWNR01"),frames(rr,b"HTOWNS01");assert case==10 and len(qs)==len(rs)==124
  assert old["spec"]["dtype"]in(5,6)and old["spec"]["requires_grad"]is True and old["spec"]["geometry"]in("transpose2","gapped2","channels_last4")
  assert [x["label"]for x in old["stages"]]==["forward_graph"]and "backward_interval"not in old and all(not x["differences"]for x in old["comparisons"])
  for i,(q,r)in enumerate(zip(qs,rs)):
   assert q[:8]in(b"HTORCH03",b"HTINSP01",b"HTSTOR01",b"HTOPT066",b"HTOPT067")and struct.unpack_from("<Q",q,16)[0]==len(q)
   count=struct.unpack_from("<Q",q,8)[0];assert 32+64*count<=len(q)
   expected=9 if i==len(qs)-1 else 0;assert ref_status(r)==expected
  assert struct.unpack_from("<8Q",qs[-1],32)==(53,0,0,0,0,0,0,0)
  guard();n=native.NativeSession(IMAGE,timeout=min(15,DEADLINE-time.monotonic()),expected_sha256="fdd357674e657012490ec2f760acb23a75dd96667824f57dbdcb4f11512fbbe6",trace_directory=path/"native");row["native_process_started"]=True
  who=proc(n.pid);assert who and who["ppid"]==os.getpid()and who["pgrp"]==who["session"]==n.pid;row["process_identity"]=who
  collector=owner.Collector(n,path/"owners");captured=None
  for i,(q,r)in enumerate(zip(qs,rs),1):
   guard();now=proc(n.pid);assert now and all(now[k]==who[k]for k in("pid","ppid","pgrp","session","start_ticks"))
   if i==len(qs):captured=collector.capture("before-original-refusal");row["captures"].append(captured["record"])
   error=None
   try:n.exchange(q)
   except native.NativeError as e:error=e.status
   assert error==(ref_status(r)or None)
   actual=frames((path/"native"/"responses.frames.bin").read_bytes(),b"HTOWNS01")
   assert len(actual)==i and actual[-1]==r
   row["frames"].append(dict(frame=i,request=pin(q),response=pin(r),exact_original_request=True,exact_original_response=True,status=error or 0))
  post=collector.capture("after-original-refusal");row["captures"].append(post["record"])
  row["complete_owner_bytes_equal"]=captured["raw"]==post["raw"]
  row["owner_pointer_equal"]=captured["record"]["pointer"]==post["record"]["pointer"]
  row["original_refusal_and_both_complete_owners_preserved"]=True
  guard();n.close();transport=json.loads((path/"native"/"transport.json").read_bytes())
  assert n.closed and n._process.returncode==0 and proc(n.pid)is None and not children() and transport["clean_eof"]is True and transport["cleanup_errors"]==[]and transport["stderr"]["bytes"]==transport["stdout_after_responses"]["bytes"]==0
  assert (path/"native"/"requests.frames.bin").read_bytes()==qr and(path/"native"/"responses.frames.bin").read_bytes()==rr
  finish=True;row["native_close"]=transport
  mem=captured["memory"];token=old["layout_interval"]["output_handle"];node=mem.row(1,token)[6];words=owner.indexed_node(mem,node);parent=words[6];parentwords=owner.indexed_node(mem,parent)
  row["actual_output_descriptor84"]=list(words);row["actual_parent_descriptor84"]=list(parentwords);row["output_node"]=node;row["parent_node"]=parent
  assert[bind(Path(b["path"]))for b in before]==before
  row["status"]="PASS_EXACT_LAWFUL_GRAPH124_PREFIX_AND_COMPLETE_OWNER_CAPTURE"
 except BaseException as e:row["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),hia_stack=getattr(e,"hia_stack",None))
 finally:
  if n is not None and not finish:
   try:
    if not n.closed:n.__exit__(RuntimeError,RuntimeError("diagnostic incomplete"),None)
   except BaseException as e:row["cleanup_failure"]=repr(e)
   row["exit_after_cleanup"]=n._process.poll();row["pid_after_cleanup"]=proc(n.pid)
  row["remaining_children"]=children();row["normal_native_finish"]=finish
  put(path/"CASE_REPORT.json",enc(row));print(json.dumps(dict(case=case,status=row["status"],frames=len(row["frames"]),observations=[(x["function"],x["result"])for x in row["source_observations"]],failure=row.get("failure"))),flush=True)
 assert row["status"].startswith("PASS_")and not row["remaining_children"],row.get("failure")
START=(time.monotonic(),resource.getrusage(resource.RUSAGE_SELF),resource.getrusage(resource.RUSAGE_CHILDREN));DEADLINE=START[0]+120
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.signal(signal.SIGALRM,alarm);signal.alarm(120)
assert ctypes.CDLL(None,use_errno=True).prctl(36,1,0,0,0)==0
OUT.mkdir(exist_ok=False);report=dict(schema="heptatorch.lowp-clone-graph12.exact-lawful-graph124-capture.v1",status="FAIL",limits=LIMITS,cases=[],native_cohort_qualification=False,whole_Owner_qualification=False,malformed_inputs_executed=False,Owner_bytes_modified=False,original_graph12_results_unchanged=True,source_VM_executed=False)
try:
 assert children()==[]
 original=bind(BASIS/"REPORT.json",dict(bytes=1238160,sha256="aa1fc19daeb71188ce0a7bfdac8c323b5e243aea6302f0d6c88b494e6998af06"));j=json.loads((BASIS/"REPORT.json").read_bytes())
 sourcepath=Path(j["image_binding"]["runtime"]["path"])
 watched=[original,bind(IMAGE,dict(bytes=16457728,sha256="fdd357674e657012490ec2f760acb23a75dd96667824f57dbdcb4f11512fbbe6")),bind(sourcepath,dict(bytes=16454860,sha256="dd860ee818459ce5bedd76b8717f5e209543d7f80580c6b32c47f15178c6a592"))]
 admission_specs=[
  ("/home/qq/HeptaTorch-work/root-dd860ee8-native-r70-v1/native-binding-v2/NATIVE_IMAGE_BINDING.json",264510,"c3f38db197c71689571e0ebe6298bd32f3d9410b6c3cc7bed663854a24a60cc1"),
  ("/home/qq/HeptaTorch-work/root-dd860ee8-native-r70-v1/machine-controls-v1/result/REPORT.json",152133,"df12b0d762bab3ab9787fb3b78a6cfa9085ffb0cb008f9f172213bf658617bd9"),
  ("/home/qq/HeptaTorch-work/source-adagrad-f64-dd860-native17-r71-v1/machine-admission-v1/NATIVE_MACHINE_IMAGE_BINDING.json",278758,"2dada5e35a64dd84f6092586a5586399c45ac68956457b7467b71eff8fb7de9a")]
 admitted=[]
 for pathname,size,digest in admission_specs:
  pp=Path(pathname);watched.append(bind(pp,dict(bytes=size,sha256=digest)));admitted.append(json.loads(pp.read_bytes()))
 bb,mm,aa=admitted
 assert bb==j["image_binding"]and bb["status"]=="PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING"and bb["schema"]=="heptatorch.exactdd860ee8.native65-image-binding.v1"
 assert bb["source_counts"]==dict(functions=4729,blocks=45835,instructions=217867,units_planned=64)
 assert len(bb["checked_inputs"])==316 and len({x["path"]for x in bb["checked_inputs"]})==316
 assert mm["status"]=="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"and mm["units_decoded"]==64 and mm["imported_call_occurrences"]==28009
 assert aa["complete_machine64_actual_admission"]is True and aa["machine64_source_and_image_bound"]is True and aa["machine64_imported_calls"]==28009
 assert aa["image"]==bb["image"]and aa["runtime"]==bb["runtime"]
 admitted_content={x["path"]:x["content"]for x in aa["checked_inputs"]}
 assert len(admitted_content)==len(aa["checked_inputs"])==340
 assert all(admitted_content[x["path"]]==x["content"]for x in bb["checked_inputs"])
 for x in aa["checked_inputs"]:watched.append(bind(Path(x["path"]),x["content"]))
 report["checked_complete_machine_admission_inputs"]=340
 report["checked_new_source_native65_inputs"]=316
 report["original_request_prefix_frames"]=123
 report["unchanged_final_public53_status"]=9
 files={p.relative_to(CLIENT).as_posix():p for p in CLIENT.rglob("*.py")}
 refs=[r for r in j["input_bindings_before"]if r["path"].startswith(str(CLIENT)+"/")and r["path"].endswith(".py")]
 assert len(files)==len(refs)==16
 for r in refs:watched.append(bind(Path(r["path"]),r["content"]))
 for name,w in [("owner_client.py",(9780,"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b")),("owner_observer.py",(14175,"663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318")),("ORIGINAL_SOURCE_VM.py",(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"))]:watched.append(bind(INPUTS/name,dict(bytes=w[0],sha256=w[1])))
 for case in CASES:
  p=BASIS/("case-%03d.RESULT.json"%case);wanted=next(x for x in j["cases"]if x["case"]==case)
  assert json.loads(p.read_bytes())==wanted
  watched.append(bind(p))
 report["inputs_before"]=watched
 native=load(CLIENT/"_native.py","contiguous32_frozen_native");owner=load(INPUTS/"owner_observer.py","contiguous32_frozen_owner")
 for case in CASES:case_run(case,native,owner,report)
 report["inputs_after"]=[bind(Path(x["path"]))for x in watched];assert report["inputs_after"]==watched;guard()
 report["status"]="PASS_NEW124_PUBLIC_GRAPH_EXACT_LAWFUL_PREFIX_AND_IMMUTABLE_OWNER_CAPTURE"
except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
finally:
 signal.alarm(0);a=resource.getrusage(resource.RUSAGE_SELF);b=resource.getrusage(resource.RUSAGE_CHILDREN)
 report["wall_seconds"]=time.monotonic()-START[0];report["aggregate_CPU_seconds"]=a.ru_utime+a.ru_stime-START[1].ru_utime-START[1].ru_stime+b.ru_utime+b.ru_stime-START[2].ru_utime-START[2].ru_stime;report["maxrss_KiB"]=max(a.ru_maxrss,b.ru_maxrss);report["final_children"]=children()
 if report["wall_seconds"]>120 or report["aggregate_CPU_seconds"]>90 or report["final_children"]:report["status"]="FAIL_RESOURCE_OR_CLEANUP"
 put(OUT/"REPORT.json",enc(report));print(json.dumps({k:report[k]for k in("status","wall_seconds","aggregate_CPU_seconds","maxrss_KiB","final_children")}),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_")else 1)
