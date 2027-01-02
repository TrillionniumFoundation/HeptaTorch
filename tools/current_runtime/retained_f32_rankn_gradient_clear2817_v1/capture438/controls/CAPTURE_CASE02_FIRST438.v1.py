#!/usr/bin/env python3
"""Capture the exact lawful case02 prefix through its failed retained-view gradient clear, preserving both complete Owner states."""
import argparse,ctypes,gzip,hashlib,importlib.util,json,os,re,resource,signal,struct,sys,time,traceback
from pathlib import Path
ROOT=Path("/home/qq/HeptaTorch-work/precision-nonleaf-f64-seed-r70-v1")
OUT=ROOT/"gradient-clear-v1/case02-first438-capture-v1/result"
BASIS=ROOT/"native-view12-940-v1/result"
IMAGE=Path("/home/qq/HeptaTorch-work/root-9405176f-native-r70-v1/native65/cold/heptatorch")
CLIENT=Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/client-v1/client/heptatorch")
INPUTS=Path("/home/qq/HeptaTorch-work/owner-cast56-followup-r68-v1/diagnostic-inputs-v1")
CASES=(2,)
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
def capture_complete(native,owner,path,label,expected_frame):
 guard();observed=owner.proxy(native).owner();raw=observed["bytes"]
 assert native._completed==expected_frame and len(raw)==observed["length"]
 packed=gzip.compress(raw,compresslevel=6,mtime=0);target=path/(label+".owner.gz");put(target,packed)
 assert gzip.decompress(target.read_bytes())==raw
 record=dict(label=label,frame=expected_frame,pointer_decimal=str(observed["pointer"]),length=len(raw),live=observed["live"],raw=pin(raw),compressed=dict(path=str(target),content=pin(packed)),census_status="NOT_DECODED")
 put(path/(label+".OWNER_RECORD.json"),enc(record))
 try:
  memory=owner.Memory(raw)
  census=dict(next_node=memory.q(8),status_word_0=memory.q(0),all_eight_live_tables={str(k):{str(t):list(v)for t,v in owner.live_rows(memory,k).items()}for k in range(1,9)},all_descriptors84={str(i):list(owner.indexed_node(memory,i))for i in range(1,memory.q(8))})
  record["census"]=put(path/(label+".CENSUS.json"),enc(census));record["census_status"]="PASS_COMPLETE_RAW_DECODE"
 except BaseException as e:
  record["census_status"]="FAIL_DECODE_RETAINING_COMPLETE_ORIGINAL_BYTES";record["census_failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 put(path/(label+".CAPTURE_REPORT.json"),enc(record))
 return dict(raw=raw,record=record)

def case_run(case,native,owner,report):
 row=dict(case=case,status="FAIL",frames=[],captures=[],native_process_started=False);report["cases"].append(row)
 path=OUT/"case-02";path.mkdir();old=report["original_case"];before=[];n=None;finish=False
 try:
  assert case==2 and old["spec"]["case"]==2 and old["spec"]["dtype"]==0 and old["spec"]["seed_dtype"]==4 and old["spec"]["retain_view_grad"] is True and old["spec"]["base_shape"]==[6] and old["spec"]["shape"]==[1,1,1,2,3]
  assert old["base_handle"]==4311744513 and old["input_handle"]==4311744514 and old["seed_handle"]==4311744516
  assert [x["label"]for x in old["stages"]]==["initial","backward_first","backward_second"]and all(not x["differences"]for x in old["comparisons"])
  for name,w in old["complete_saved_files"].items():before.append(bind(BASIS/"case-02"/name,w))
  qr=(BASIS/"case-02/requests.frames.bin").read_bytes();rr=(BASIS/"case-02/responses.frames.bin").read_bytes()
  allq,allr=frames(qr,b"HTOWNR01"),frames(rr,b"HTOWNS01");assert len(allq)==len(allr)==438
  qs,rs=allq[:438],allr[:438]
  for i,(q,r)in enumerate(zip(qs,rs),1):
   assert q[:8]in(b"HTORCH03",b"HTINSP01",b"HTSTOR01",b"HTOPT066",b"HTOPT067")and struct.unpack_from("<Q",q,16)[0]==len(q)
   count=struct.unpack_from("<Q",q,8)[0];assert 32+64*count<=len(q)
   assert ref_status(r)==(7 if i==438 else 0)
  assert struct.unpack_from("<8Q",qs[-1],32)==(92,4311744514,0,0,0,0,0,0)
  assert len(qs[-1])==96 and pin(qs[-1])["sha256"]=="3d429dfde1d18a29beb4a2ff8324e67ed6909db98903565b22229e7573fd9937"
  assert len(rs[-1])==32 and pin(rs[-1])["sha256"]=="498c1913151890e72b3c5e382c3e303f94f0bd176175fb1811d40a484c3d2a42"
  prefixq=b"".join(b"HTOWNR01"+struct.pack("<Q",len(q))+q for q in qs);prefixr=b"".join(b"HTOWNS01"+struct.pack("<Q",len(r))+r for r in rs)
  assert qr.startswith(prefixq)and rr.startswith(prefixr)
  row["selected_prefix"]=dict(original_frames=438,replayed_frames=438,first_retained_view_clear=438,request=pin(prefixq),response=pin(prefixr),complete_original_request_stream_replayed=True)
  put(path/"ORIGINAL_EXACT_REQUEST_PREFIX.frames.bin",prefixq);put(path/"ORIGINAL_EXACT_RESPONSE_PREFIX.frames.bin",prefixr)
  guard();n=native.NativeSession(IMAGE,timeout=min(15,DEADLINE-time.monotonic()),expected_sha256="a3580b8f78e6d17a0ba5076de01f94884a48ff15a91fc3b57f0f707b547aafd1",trace_directory=path/"native");row["native_process_started"]=True
  who=proc(n.pid);assert who and who["ppid"]==os.getpid()and who["pgrp"]==who["session"]==n.pid;row["process_identity"]=who
  captured=None;post=None
  for i,(q,r)in enumerate(zip(qs,rs),1):
   guard();now=proc(n.pid);assert now and all(now[k]==who[k]for k in("pid","ppid","pgrp","session","start_ticks"))
   if i==438:captured=capture_complete(n,owner,path,"before-grad-clear",437);row["captures"].append(captured["record"])
   error=None
   try:n.exchange(q)
   except native.NativeError as e:error=e.status
   actual=frames((path/"native/responses.frames.bin").read_bytes(),b"HTOWNS01")
   row["frames"].append(dict(frame=i,request=pin(q),original_response=pin(r),actual_response=pin(actual[-1])if actual else None,actual_status=error or 0))
   if i==438:
    post=capture_complete(n,owner,path,"after-grad-clear",438);row["captures"].append(post["record"])
   assert error==(ref_status(r)or None)and len(actual)==i and actual[-1]==r
  assert captured is not None and post is not None
  a,b=captured["raw"],post["raw"]
  row["complete_owner_observation"]=dict(before_bytes=len(a),after_bytes=len(b),equal=a==b,equality_required=False,pointer_equal=captured["record"]["pointer_decimal"]==post["record"]["pointer_decimal"],overlapping_changed_bytes=sum(x!=y for x,y in zip(a,b)),length_delta=len(b)-len(a),retained_both_complete_raw_states=True)
  guard();n.close();transport=json.loads((path/"native/transport.json").read_bytes())
  assert n.closed and n._process.returncode==0 and proc(n.pid)is None and not children()and transport["clean_eof"]is True and transport["cleanup_errors"]==[]and transport["stderr"]["bytes"]==transport["stdout_after_responses"]["bytes"]==0
  assert(path/"native/requests.frames.bin").read_bytes()==prefixq and(path/"native/responses.frames.bin").read_bytes()==prefixr
  row["native_close"]=transport
  assert[bind(Path(b["path"]))for b in before]==before
  guard();finish=True;row["status"]="PASS_EXACT_FIRST438_CLEAR92_AND_COMPLETE_BEFORE_AFTER_OWNER_CAPTURE"
 except BaseException as e:row["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),hia_stack=getattr(e,"hia_stack",None))
 finally:
  if n is not None and not finish:
   try:
    if not n.closed:n.__exit__(RuntimeError,RuntimeError("diagnostic incomplete"),None)
   except BaseException as e:row["cleanup_failure"]=repr(e)
   row["exit_after_cleanup"]=n._process.poll();row["pid_after_cleanup"]=proc(n.pid)
  row["remaining_children"]=children();row["normal_native_finish"]=finish
  put(path/"CASE_REPORT.json",enc(row));print(json.dumps(dict(case=case,status=row["status"],frames=len(row["frames"]),failure=row.get("failure"))),flush=True)
 assert row["status"].startswith("PASS_")and not row["remaining_children"],row.get("failure")
START=(time.monotonic(),resource.getrusage(resource.RUSAGE_SELF),resource.getrusage(resource.RUSAGE_CHILDREN));DEADLINE=START[0]+120
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.signal(signal.SIGALRM,alarm);signal.alarm(120)
assert ctypes.CDLL(None,use_errno=True).prctl(36,1,0,0,0)==0
ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--request",type=Path,required=True);ap.add_argument("--request-sha256",required=True);args=ap.parse_args()
qraw=args.request.read_bytes();assert pin(qraw)["sha256"]==args.request_sha256;q=json.loads(qraw)
assert q["schema"]=="heptatorch.f32-nonleaf-seed.exact-first438-clear92-capture-request.v1"and q["kind"]=="candidate-native"and q["cohort"]==dict(cases=1,stages=1)and q["capture_limits"]==LIMITS
assert Path(q["worker_output"])==OUT and Path(q["worker_report_path"])==OUT/"REPORT.json"
OUT.mkdir(exist_ok=False);report=dict(schema="heptatorch.f32-nonleaf-seed.exact-first438-clear92-owner-capture.v1",status="FAIL",limits=LIMITS,cases=[],native_cohort_qualification=False,whole_Owner_qualification=False,malformed_inputs_executed=False,Owner_bytes_modified_by_observer=False,original_view12_results_unchanged=True,source_VM_executed=False)
try:
 assert children()==[]
 original=bind(BASIS/"REPORT.json",dict(bytes=1014931,sha256="e890882db83cceb4f86fdec52fd7a0f92cf723ddb7140c6abdc8e0302f63d1e5"));j=json.loads((BASIS/"REPORT.json").read_bytes())
 assert j["completed_cases"]==12 and j["passed_cases"]==6 and j["completed_stages"]==42
 sourcepath=Path(j["image_binding"]["runtime"]["path"])
 watched=[original,bind(args.request),bind(Path(__file__)),bind(IMAGE,dict(bytes=16437248,sha256="a3580b8f78e6d17a0ba5076de01f94884a48ff15a91fc3b57f0f707b547aafd1")),bind(sourcepath,dict(bytes=16433051,sha256="9405176fc48843ef2d06a3f4b34c2f1e850c59c59f3a5cc70410b64eae24035e"))]
 assert len(j["input_bindings_before"])==343
 for r in j["input_bindings_before"]:watched.append(bind(Path(r["path"]),r["content"]))
 files={p.relative_to(CLIENT).as_posix():p for p in CLIENT.rglob("*.py")}
 refs=[r for r in j["input_bindings_before"]if r["path"].startswith(str(CLIENT)+"/")and r["path"].endswith(".py")]
 assert len(files)==len(refs)==16
 for name,w in[("owner_client.py",(9780,"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b")),("owner_observer.py",(14175,"663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318"))]:watched.append(bind(INPUTS/name,dict(bytes=w[0],sha256=w[1])))
 report["inputs_before"]=watched;report["original_case"]=j["cases"][2]
 native=load(CLIENT/"_native.py","nonleaf_seed_original_native");owner=load(INPUTS/"owner_observer.py","nonleaf_seed_original_owner_observer")
 for case in CASES:case_run(case,native,owner,report)
 report["inputs_after"]=[bind(Path(x["path"]))for x in watched];assert report["inputs_after"]==watched;guard()
 report["status"]="PASS_EXACT_FIRST438_CLEAR92_AND_COMPLETE_BEFORE_AFTER_OWNER_CAPTURE";report["completed_cases"]=report["passed_cases"]=report["completed_stages"]=1
except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
finally:
 signal.alarm(0);a=resource.getrusage(resource.RUSAGE_SELF);b=resource.getrusage(resource.RUSAGE_CHILDREN)
 report["wall_seconds"]=time.monotonic()-START[0];report["aggregate_CPU_seconds"]=a.ru_utime+a.ru_stime-START[1].ru_utime-START[1].ru_stime+b.ru_utime+b.ru_stime-START[2].ru_utime-START[2].ru_stime;report["maxrss_KiB"]=max(a.ru_maxrss,b.ru_maxrss);report["final_children"]=children()
 if report["wall_seconds"]>120 or report["aggregate_CPU_seconds"]>90 or report["final_children"]:report["status"]="FAIL_RESOURCE_OR_CLEANUP"
 put(OUT/"REPORT.json",enc(report));print(json.dumps({k:report[k]for k in("status","wall_seconds","aggregate_CPU_seconds","maxrss_KiB","final_children")}),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_")else 1)
