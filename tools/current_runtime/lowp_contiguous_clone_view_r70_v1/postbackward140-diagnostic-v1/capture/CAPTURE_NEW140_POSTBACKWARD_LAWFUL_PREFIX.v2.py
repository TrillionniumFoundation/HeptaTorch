#!/usr/bin/env python3
"""Capture the new exact lawful 140-frame post-backward contiguous refusal; preserve its complete Owner bytes."""
import ctypes,gzip,hashlib,importlib.util,json,os,re,resource,signal,struct,sys,time,traceback
from pathlib import Path
ROOT=Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1")
OUT=ROOT/"actual-lawful-postbackward140-v1"
BASIS=ROOT/"prepared-native-4a70-v1/run-v1/result"
IMAGE=Path("/home/qq/HeptaTorch-work/root-4a70fd0c-native-r70-v1/native65/cold/heptatorch")
CLIENT=ROOT/"client-v1/client/heptatorch"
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
  qs,rs=frames(qr,b"HTOWNR01"),frames(rr,b"HTOWNS01");assert case==10 and len(qs)==len(rs)==140
  assert old["spec"]["dtype"]in(5,6)and old["spec"]["requires_grad"]is True and old["spec"]["geometry"]in("transpose2","gapped2","channels_last4")
  assert [x["label"]for x in old["stages"]]==["initial","forward","backward"]and old["backward_executed"]is True and all(not x["differences"]for x in old["comparisons"])
  for i,(q,r)in enumerate(zip(qs,rs)):
   assert q[:8]in(b"HTORCH03",b"HTINSP01",b"HTSTOR01",b"HTOPT066",b"HTOPT067")and struct.unpack_from("<Q",q,16)[0]==len(q)
   count=struct.unpack_from("<Q",q,8)[0];assert 32+64*count<=len(q)
   expected=9 if i==len(qs)-1 else(7 if i+1==108 else(1 if i+1 in((35,)if case in(14,28)else(35,74))else 0));assert ref_status(r)==expected
   if expected==1:assert count==1 and struct.unpack_from("<Q",q,32)[0]==145
   if expected==7:assert i+1==108 and q[:8]==b"HTINSP01"and count==1 and struct.unpack_from("<8Q",q,32)==(96,4311744515,5,0,0,0,0,0)
  assert struct.unpack_from("<8Q",qs[-1],32)==(53,0,0,0,0,0,0,0)
  guard();n=native.NativeSession(IMAGE,timeout=min(15,DEADLINE-time.monotonic()),expected_sha256="d6bc499bc5b103cb952a96d850d64df4c914c3d97b1f59c2572ce33606c151b9",trace_directory=path/"native");row["native_process_started"]=True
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
  assert captured["raw"]==post["raw"]and captured["record"]["pointer"]==post["record"]["pointer"]
  row["original_refusal_preserved_complete_owner"]=True
  guard();n.close();transport=json.loads((path/"native"/"transport.json").read_bytes())
  assert n.closed and n._process.returncode==0 and proc(n.pid)is None and not children() and transport["clean_eof"]is True and transport["cleanup_errors"]==[]and transport["stderr"]["bytes"]==transport["stdout_after_responses"]["bytes"]==0
  assert (path/"native"/"requests.frames.bin").read_bytes()==qr and(path/"native"/"responses.frames.bin").read_bytes()==rr
  finish=True;row["native_close"]=transport
  mem=captured["memory"];token=old["output_handle"];node=mem.row(1,token)[6];words=owner.indexed_node(mem,node);parent=words[6];parentwords=owner.indexed_node(mem,parent)
  row["actual_output_descriptor84"]=list(words);row["actual_parent_descriptor84"]=list(parentwords);row["output_node"]=node;row["parent_node"]=parent
  assert[bind(Path(b["path"]))for b in before]==before
  row["status"]="PASS_EXACT_LAWFUL_CONTIGUOUS_PREFIX_AND_COMPLETE_OWNER_CAPTURE"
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
OUT.mkdir(exist_ok=False);report=dict(schema="heptatorch.lowp-contiguous32.exact-lawful-postbackward140-capture.v1",status="FAIL",limits=LIMITS,cases=[],native_cohort_qualification=False,whole_Owner_qualification=False,malformed_inputs_executed=False,Owner_bytes_modified=False,original_contiguous32_results_unchanged=True,source_VM_executed=False)
try:
 assert children()==[]
 original=bind(BASIS/"REPORT.json",dict(bytes=1509874,sha256="4d2b031d1f692c0943053038f3ed7cb756aa4d231e0e38a6a5d92a18b418a81e"));j=json.loads((BASIS/"REPORT.json").read_bytes())
 sourcepath=Path(j["image_binding"]["runtime"]["path"])
 watched=[original,bind(IMAGE,dict(bytes=16424960,sha256="d6bc499bc5b103cb952a96d850d64df4c914c3d97b1f59c2572ce33606c151b9")),bind(sourcepath,dict(bytes=16419917,sha256="4a70fd0cf6c233ed2219ec055addd887294e25dda02699be5d9a0fc870d6b533"))]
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
 report["status"]="PASS_NEW140_POSTBACKWARD_EXACT_LAWFUL_PREFIX_AND_IMMUTABLE_OWNER_CAPTURE"
except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
finally:
 signal.alarm(0);a=resource.getrusage(resource.RUSAGE_SELF);b=resource.getrusage(resource.RUSAGE_CHILDREN)
 report["wall_seconds"]=time.monotonic()-START[0];report["aggregate_CPU_seconds"]=a.ru_utime+a.ru_stime-START[1].ru_utime-START[1].ru_stime+b.ru_utime+b.ru_stime-START[2].ru_utime-START[2].ru_stime;report["maxrss_KiB"]=max(a.ru_maxrss,b.ru_maxrss);report["final_children"]=children()
 if report["wall_seconds"]>120 or report["aggregate_CPU_seconds"]>90 or report["final_children"]:report["status"]="FAIL_RESOURCE_OR_CLEANUP"
 put(OUT/"REPORT.json",enc(report));print(json.dumps({k:report[k]for k in("status","wall_seconds","aggregate_CPU_seconds","maxrss_KiB","final_children")}),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_")else 1)
