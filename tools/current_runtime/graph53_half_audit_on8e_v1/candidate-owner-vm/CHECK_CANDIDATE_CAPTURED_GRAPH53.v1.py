#!/usr/bin/env python3
"""Candidate HIA complete audit on the independently captured dd860 lawful Owner; original VM unchanged."""
import collections,gzip,hashlib,importlib.util,json,lzma,os,re,resource,signal,struct,sys,time,traceback
from pathlib import Path
ROOT=Path("/home/qq/HeptaTorch-work/precision-graph53-half-audit-on8e-r71-v1/actual-candidate-owner-audit-v1")
CAP=Path("/home/qq/HeptaTorch-work/precision-dd860-graph53-review-r71-v1/capture124-v2/actual-v1/result")
SOURCE=Path("/home/qq/HeptaTorch-work/precision-graph53-half-audit-on8e-r71-v1/result-v2/package/source82/tools/current_runtime/source/runtime.hepta")
VMFILE=Path("/home/qq/HeptaTorch-work/owner-cast56-followup-r68-v1/diagnostic-inputs-v1/ORIGINAL_SOURCE_VM.py")
LIMITS=dict(CPU_seconds=90,worker_wall_seconds=120,outer_wall_seconds=150,address_space_bytes=2147483648,nice=19,maximum_VM_steps=20000000,maximum_trace_decoded_bytes=268435456)
EXPECTED={
 "source":dict(bytes=16474165,sha256="5af9c4e40dfb4ce27266ee87587f379eb85c8acecac39918fa6dd2f933c64308",git_blob_sha="b95523d0cd05c0e9703015f6a56c45b4ad3dc1d2"),
 "vm":dict(bytes=7092,sha256="35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c",git_blob_sha="be8f6ebdd2f7eed5d037abc773f4ba2374912f0e"),
 "capture":dict(bytes=462202,sha256="e451869b64aa5165380da1ee57032b598687e4bd7026a7c8e8e960605aee24d1",git_blob_sha="2a118a80ad1a78375d02ab38dfcbda113ecd4cb4"),
 "xz":dict(bytes=700,sha256="2c58b1942b93378a7d7613af715591572fb717ff241844ed58f24f59eae468f0",git_blob_sha="ace0250366c451ed2c4628930b113fac27353638"),
 "owner":dict(bytes=436880,sha256="cf937e96c7253ee12783bc2f7af31e0d0493bc5c0698c1bc4cf8eb2d87fe0a9f",git_blob_sha="17c9b5cbe40521b7faf9646d5afe531121a1e436")}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ident(p):
 s=p.stat();return [str(s.st_dev),str(s.st_ino),str(s.st_size),str(s.st_mtime_ns),str(s.st_ctime_ns),str(s.st_mode)]
def bind(p,w=None):
 a=ident(p);b=p.read_bytes();q=pin(b);assert not p.is_symlink() and ident(p)==a
 if w is not None:assert q==w,(str(p),q,w)
 return dict(path=str(p),content=q,physical_decimal_strings=a),b
def put(p,b):
 with p.open("xb")as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
 return dict(path=str(p),content=pin(b))
def fail_alarm(signum,frame):raise TimeoutError("original 120 second source diagnostic alarm")
def funcs(raw):
 ms=list(re.finditer(rb"^fn ([A-Za-z0-9_]+)\(",raw,re.M))
 d={m[1].decode():raw[m.start():(ms[i+1].start()if i+1<len(ms)else len(raw))]for i,m in enumerate(ms)}
 assert len(d)==len(ms)==4738
 return d
START=(time.monotonic(),resource.getrusage(resource.RUSAGE_SELF))
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
signal.signal(signal.SIGALRM,fail_alarm);signal.alarm(120)
ROOT.mkdir(parents=True,exist_ok=False)
report=dict(schema="heptatorch.graph53.half-audit-on8e108.actual-captured-owner.complete-candidate-source-audit.v1",status="FAIL",limits=LIMITS,new_native_processes=0,new_Torch_processes=0,malformed_inputs=False,owner_file_mutation=False,original_application_result_unchanged=True,inputs_before=[])
vm=None;events=None;stream=None;outfile=None;source_raw=None;owner_raw=None;owner=None;trace_size=0;seq=0;digest=hashlib.sha256();selected=[];call_stack=[]
STATUS_FNS={"optimizer_audit","gradient_audit","dtype_audit","half_dtype_audit","f64_dtype_audit","scalar_previous_dtype_audit","halfclone2806_global_dtype_audit","to_view_audit","dtype_original_gradient_audit","ua2019_dtype_original_gradient_audit"}
SELECTED=STATUS_FNS|{"u1542_rankn_adview_admit","native_half_cast_fill_audit_r47_v1","r57_rankn_half_bound_leaf_audit_v1","adam_rankn_lowp_owner_audit_v1","native_half_graph_lease_public_state_r70_v1","native_half_graph_lease_counts_r70_v1"}
def emit(x):
 global trace_size,seq
 b=(json.dumps([seq,*x],separators=(",",":"),allow_nan=False)+"\n").encode()
 assert trace_size+len(b)<=LIMITS["maximum_trace_decoded_bytes"],"complete trace capacity"
 digest.update(b);trace_size+=len(b);stream.write(b);seq+=1
def small(x):
 if isinstance(x,(bytes,bytearray,memoryview)):return dict(buffer="captured_owner"if x is owner else "other_buffer",length=len(x))
 if isinstance(x,tuple):return [small(z)for z in x]
 assert type(x)in(int,bool)or x is None
 return x
try:
 paths=[("source",SOURCE),("vm",VMFILE),("capture",CAP/"REPORT.json"),("xz",CAP/"case-010/owners/cf937e96c7253ee12783bc2f7af31e0d0493bc5c0698c1bc4cf8eb2d87fe0a9f.owner.xz")]
 blobs={}
 for role,p in paths:
  q,b=bind(p,EXPECTED[role]);report["inputs_before"].append(q);blobs[role]=b
 capture=json.loads(blobs["capture"]);assert capture["status"]=="PASS_NEW124_PUBLIC_GRAPH_EXACT_LAWFUL_PREFIX_AND_IMMUTABLE_OWNER_CAPTURE"
 case=capture["cases"][0];assert len(capture["cases"])==1 and case["case"]==10 and len(case["frames"])==124
 assert all(x["exact_original_request"]and x["exact_original_response"]and x["status"]==(9 if i==123 else 0)for i,x in enumerate(case["frames"]))
 assert case["normal_native_finish"]and not case["remaining_children"]and case["complete_owner_bytes_equal"]is True
 assert [x["frame"]for x in case["captures"]]==[123,124]and all(x["sha256"]==EXPECTED["owner"]["sha256"]and x["length"]==436880 for x in case["captures"])
 dec=lzma.LZMADecompressor();owner_raw=dec.decompress(blobs["xz"]);assert dec.eof and not dec.unused_data and pin(owner_raw)==EXPECTED["owner"]
 assert struct.unpack_from("<Q",owner_raw,0)[0]==0
 report["captured_owner"]=pin(owner_raw);source_raw=blobs["source"];texts=funcs(source_raw)
 spec=importlib.util.spec_from_file_location("graph53_original_VM",VMFILE);mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod)
 assert pin(VMFILE.read_bytes())==EXPECTED["vm"]
 outfile=(ROOT/"COMPLETE_CALL_BLOCK_TRACE.jsonl.gz").open("xb")
 stream=gzip.GzipFile(filename="",mode="wb",fileobj=outfile,compresslevel=1,mtime=0)
 class Blocks(collections.Counter):
  def __setitem__(self,key,value):
   super().__setitem__(key,value)
   emit(["block",vm.steps,len(vm.stack),key[0],key[1],value])
 class TraceVM(mod.VM):
  def run(self,name,values):
   cid=seq;entry_args=[small(x)for x in values];emit(["enter",self.steps,len(self.stack),name,cid,entry_args]);call_stack.append(cid)
   try:
    r=super().run(name,values)
    record=dict(function=name,arguments=entry_args,result=small(r),enter_event=cid,return_event=seq,steps=self.steps,depth=len(self.stack))
    if name in SELECTED:selected.append(record)
    emit(["return",self.steps,len(self.stack),name,cid,small(r)])
    return r
   except BaseException as e:
    emit(["exception",self.steps,len(self.stack),name,cid,type(e).__name__,str(e),getattr(e,"hia_stack",[])])
    raise
   finally:
    assert call_stack.pop()==cid
 owner=bytearray(owner_raw);vm=TraceVM({k:v.decode().strip()for k,v in texts.items()},maximum_steps=LIMITS["maximum_VM_steps"]);vm.blocks=Blocks()
 result=vm.run("optimizer_audit",[owner]);report["candidate_optimizer_audit_return"]=result
 report["Owner_after_equals_recorded_native_after"]=bytes(owner)==owner_raw
 report["Owner_after"]=put(ROOT/"SOURCE_MODEL_AFTER.owner.xz",lzma.compress(bytes(owner),preset=1))
 report["selected_complete_returns"]=selected
 report["first_nonzero_status_audit_return"]=next((x for x in selected if x["function"]in STATUS_FNS and x["result"]!=0),None)
 report["all_runtime_definitions"]=len(texts)
 body_rows=[dict(name=n,content=pin(texts[n]),text=texts[n].decode())for n in sorted(vm.calls)]
 report["complete_invoked_bodies"]=put(ROOT/"COMPLETE_INVOKED_SOURCE_BODIES.json",enc(dict(source=EXPECTED["source"],functions=body_rows)))
 assert result==0,"candidate complete optimizer audit must return0 on the exact captured lawful Owner"
 assert bytes(owner)==owner_raw,"complete source-model final Owner must match the recorded native post53 Owner"
 assert all(bind(Path(q["path"]))[0]==q for q in report["inputs_before"])
 report["inputs_after_equal"]=True
 report["status"]="PASS_COMPLETE_CANDIDATE_GRAPH53_AUDIT_ON_NEW_CAPTURED_LAWFUL_OWNER"
except BaseException as e:
 report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),hia_stack=getattr(e,"hia_stack",None))
finally:
 if vm is not None:
  report["VM_steps"]=vm.steps;report["calls"]={k:v for k,v in sorted(vm.calls.items())};report["block_counts"]=[dict(function=k[0],block=k[1],count=v)for k,v in sorted(vm.blocks.items())]
  report["all_actual_store_bytes"]=vm.stores;report["selected_complete_returns"]=selected
  report["complete_scalar_returns"]=put(ROOT/"COMPLETE_SCALAR_RETURNS.json",enc(vm.returns))
 if stream is not None:
  stream.close();outfile.close()
  q=(ROOT/"COMPLETE_CALL_BLOCK_TRACE.jsonl.gz");report["complete_trace"]=dict(path=str(q),content=pin(q.read_bytes()),decoded_bytes=trace_size,decoded_sha256=digest.hexdigest(),events=seq)
 if owner_raw is not None:report["captured_input_still_exact"]=pin(owner_raw)==EXPECTED["owner"]
 report["CPU_seconds"]=resource.getrusage(resource.RUSAGE_SELF).ru_utime+resource.getrusage(resource.RUSAGE_SELF).ru_stime-START[1].ru_utime-START[1].ru_stime
 report["wall_seconds"]=time.monotonic()-START[0];report["maxrss_KiB"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
 if report["CPU_seconds"]>90 or report["wall_seconds"]>120:report["status"]="FAIL_ORIGINAL_RESOURCE_BOUND"
 report["report_output"]=str(ROOT/"REPORT.json")
 saved=put(ROOT/"REPORT.json",enc(report));signal.alarm(0)
 print(json.dumps(dict(status=report["status"],report=saved,steps=report.get("VM_steps"),CPU=report["CPU_seconds"],wall=report["wall_seconds"],first_nonzero=report.get("first_nonzero_status_audit_return"),failure=report.get("failure")),allow_nan=False),flush=True)
sys.exit(0 if report["status"].startswith("PASS_")else 1)
