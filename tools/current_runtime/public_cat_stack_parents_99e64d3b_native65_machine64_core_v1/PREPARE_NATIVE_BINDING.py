#!/usr/bin/env python3
import ast,hashlib,json,os,resource,signal,time,types
from pathlib import Path
B=Path("/workspace/library-files/heptatorch-execution-cp175")
ROOT=B/"source/public-cat-stack-parents-99e64d3b-native65-machine64-v1"
OLD=B/"source/public-cat-stack-rrelu-78728fdd-native65-machine64-v1/RUN_NATIVE65_ONCE.py"
P=B/"precision/public-cat-stack-f32-v1/variable-parents-v2/complete113-v1"
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def write(p,b):
 if not isinstance(b,bytes):b=(json.dumps(b,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only output");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole written inverse");return pin(b)
def main():
 need(resource.getrlimit(resource.RLIMIT_CPU)==(10,10)and resource.getrlimit(resource.RLIMIT_AS)==(268435456,268435456)and os.getpriority(os.PRIO_PROCESS,0)==19,"original 10CPU15wall256MiB")
 signal.alarm(15);begin=time.monotonic();cpu=time.process_time()
 old=OLD.read_bytes();need(pin(old)=={"bytes":12235,"sha256":"12a898a30b574e141225546b97cc8d9630f2162b1e06d013338777a46185cda2","git_blob_sha":"0ba47d0f4ad75b43398c8cf5e6d1ef0bec7f85aa"},"whole frozen prior native controller")
 text=old.decode();edits=[]
 def change(before,after,count=1):
  nonlocal text
  need(text.count(before)==count,"whole exact binding replacement");edits.append({"before":before,"after":after,"count":count});text=text.replace(before,after)
 change(str(B/"precision/public-cat-stack-f32-v1/complete113-v3/package"),str(P/"package"))
 change("native78728fdd-public-cat-stack-rrelu-local-v1","native99e64d3b-public-cat-stack-parents-local-v1")
 change('{"bytes":40450,"sha256":"f60fd8a1381c34e76572b05d8c36b073788e970f0e10d0ff4a4d8c239037c806"}','{"bytes":42287,"sha256":"3cb08d26c09ad062ba19c3c0377ae6e98479ee1b72db60fcdf6ce043b7db663d"}')
 change('{"bytes":16108734,"sha256":"78728fdda0ec07f1a6766659d9003f0a6be5d2673ab883e3060feaa9d18cf12b"}','{"bytes":16112053,"sha256":"99e64d3b6f4fa49f0dd5dac390c635ac4fea54540704af701066a4aae551334b"}')
 change('{"blocks":45030,"functions":4634,"instructions":213096,"units_planned":64}','{"blocks":45035,"functions":4634,"instructions":213151,"units_planned":64}',2)
 change("exact78728fdd public Cat Stack RReLU runtime","exact99e64d3b public variable-parent Cat Stack RReLU runtime")
 change("heptatorch.current78728fdd-public-cat-stack-rrelu.new-local-original65-diagnostic.v1","heptatorch.current99e64d3b-public-cat-stack-parents.new-local-original65-diagnostic.v1")
 inverse=text
 for row in reversed(edits):
  need(inverse.count(row["after"])==row["count"],"exact inverse edit count");inverse=inverse.replace(row["after"],row["before"])
 need(inverse.encode()==old,"whole original controller restored")
 new=text.encode();compile(new,str(ROOT/"RUN_NATIVE65_ONCE.py"),"exec",dont_inherit=True,optimize=0)
 write(ROOT/"ORIGINAL_78728_NATIVE65.py",old);cp=write(ROOT/"RUN_NATIVE65_ONCE.py",new)
 relation={"schema":"heptatorch.current99e64d3b-original65-exact-binding-inverse.v1","before":{"pin":pin(old),"text":old.decode()},"after":{"pin":cp,"text":text},"edits":edits,"entire_forward_and_inverse_equal":True,"all14_caps_and_original600_120_4GiB_unchanged":True,"algorithm_changed":False}
 rp=write(ROOT/"COMPLETE_NATIVE_CONTROLLER_INVERSE.json",relation)
 m=types.ModuleType("_new99e64d3b");m.__file__=str(ROOT/"RUN_NATIVE65_ONCE.py");exec(compile(new,m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__)
 profile,watched=m.inspect_inputs();need(len(watched)==116 and len(profile["files"])==110,"whole113 plus tools and exact control")
 basis=[]
 for p in (P/"ENTRY.py",P/"REPORT.json",P/"package/PROFILE.json"):
  b=p.read_bytes();basis.append({"path":str(p),"pin":pin(b)})
 for path,row in watched.items():need(m.read(Path(path),row)[1]==row,"same complete input version after check")
 free=os.statvfs(ROOT).f_bavail*os.statvfs(ROOT).f_frsize;need(free>=160*1024*1024,"at least160MiB available before one new native output")
 report={"schema":"heptatorch.current99e64d3b.original65-input-admission.v1","status":"PASS_COMPLETE_NEW113_TOOLS_AND_EXACT_CONTROLLER_BINDING","controller":cp,"complete_inverse":rp,"all116_inputs":watched,"source_basis":basis,"free_bytes":free,"CPU_seconds":time.process_time()-cpu,"elapsed_seconds":time.monotonic()-begin,"native_executed":False,"old_execution_replayed":False,"aggregate_cgroup_qualification":False}
 need(report["CPU_seconds"]<=10 and report["elapsed_seconds"]<=15,"complete original preflight budget");write(ROOT/"PRE_NATIVE_INPUT_ADMISSION.json",report);signal.alarm(0);print(json.dumps({"status":report["status"],"controller":cp,"report":pin((ROOT/"PRE_NATIVE_INPUT_ADMISSION.json").read_bytes())},sort_keys=True))
if __name__=="__main__":main()
