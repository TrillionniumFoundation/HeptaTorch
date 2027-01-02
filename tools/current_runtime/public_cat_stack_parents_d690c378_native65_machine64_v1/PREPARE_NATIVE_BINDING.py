#!/usr/bin/env python3
import ast,hashlib,json,os,resource,signal,time,types
from pathlib import Path
B=Path("/workspace/library-files/heptatorch-execution-cp175")
ROOT=B/"source/public-cat-stack-parents-d690c378-native65-machine64-v1"
OLD=B/"source/public-cat-stack-parents-99e64d3b-native65-machine64-v1/RUN_NATIVE65_ONCE.py"
P=B/"precision/public-cat-stack-f32-v1/variable-parents-v3/complete113-v1"
NEW_OUT=Path("/tmp/heptatorch-public-cat-stack-parents-d690c378-native65-v1")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def write(p,b):
 if not isinstance(b,bytes):b=(json.dumps(b,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only output");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output inverse");return pin(b)
def main():
 need(resource.getrlimit(resource.RLIMIT_CPU)==(10,10)and resource.getrlimit(resource.RLIMIT_AS)==(268435456,268435456)and os.getpriority(os.PRIO_PROCESS,0)==19,"original10CPU15wall256MiB preparation")
 signal.alarm(15);begin=time.monotonic();cpu=time.process_time()
 old=OLD.read_bytes();need(pin(old)=={"bytes":12275,"sha256":"1345030761130dcfb81f227485a958a824012643eca5fa5fe3a46825519c131f","git_blob_sha":"25ac377ed0a14ff7c86a9e578bef667999b5a39a"},"whole original99 controller")
 text=old.decode();edits=[]
 def change(before,after,count=1):
  nonlocal text
  need(text.count(before)==count,"exact complete binding count");edits.append({"before":before,"after":after,"count":count});text=text.replace(before,after)
 change(str(B/"precision/public-cat-stack-f32-v1/variable-parents-v2/complete113-v1/package"),str(P/"package"))
 change('OUT=Path(__file__).resolve().parent/"native99e64d3b-public-cat-stack-parents-local-v1"','OUT=Path('+repr(str(NEW_OUT))+')')
 change('{"bytes":42287,"sha256":"3cb08d26c09ad062ba19c3c0377ae6e98479ee1b72db60fcdf6ce043b7db663d"}','{"bytes":44213,"sha256":"cdb4f6bbf1f3fa04841e7f192be9b483010175c612e8667fe35c497a423a090a"}')
 change('{"bytes":16112053,"sha256":"99e64d3b6f4fa49f0dd5dac390c635ac4fea54540704af701066a4aae551334b"}','{"bytes":16112131,"sha256":"d690c3787792f2183a3a89f826c13634a6f835d297b32c63e5f4f68afb0c94b1"}')
 change('{"blocks":45035,"functions":4634,"instructions":213151,"units_planned":64}','{"blocks":45035,"functions":4634,"instructions":213152,"units_planned":64}',2)
 change("exact99e64d3b public variable-parent Cat Stack RReLU runtime","exactd690c378 public variable-parent Cat Stack RReLU runtime")
 change("heptatorch.current99e64d3b-public-cat-stack-parents.new-local-original65-diagnostic.v1","heptatorch.currentd690c378-public-cat-stack-parents.new-local-original65-diagnostic.v1")
 back=text
 for e in reversed(edits):
  need(back.count(e["after"])==e["count"],"whole inverse binding count");back=back.replace(e["after"],e["before"])
 need(back.encode()==old,"complete original65 controller inverse")
 compile(text,str(ROOT/"RUN_NATIVE65_ONCE.py"),"exec",dont_inherit=True,optimize=0)
 write(ROOT/"ORIGINAL_99E64_NATIVE65.py",old);cp=write(ROOT/"RUN_NATIVE65_ONCE.py",text.encode())
 relation={"schema":"heptatorch.currentd690c378-original65-exact-binding-inverse.v1","before":{"pin":pin(old),"text":old.decode()},"after":{"pin":cp,"text":text},"edits":edits,"entire_forward_and_inverse_equal":True,"original14_caps_and600_120_4GiB_unchanged":True,"algorithm_changed":False,"output_volume_change":"new temporary volume for this independent actual output; original inputs remain unchanged"}
 rp=write(ROOT/"COMPLETE_NATIVE_CONTROLLER_INVERSE.json",relation)
 m=types.ModuleType("_d690_original65");m.__file__=str(ROOT/"RUN_NATIVE65_ONCE.py");exec(compile(text,m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__)
 profile,watched=m.inspect_inputs();need(len(watched)==116 and len(profile["files"])==110,"all original113 inputs plus tools/control")
 need(m.OUT==NEW_OUT and not NEW_OUT.exists(),"one genuinely new output identity")
 free=os.statvfs(NEW_OUT.parent).f_bavail*os.statvfs(NEW_OUT.parent).f_frsize;need(free>=160*1024*1024,"original160MiB free-space requirement on actual output volume")
 basis=[]
 for p in (P/"ENTRY.py",P/"REPORT.json",P/"package/PROFILE.json"):
  b=p.read_bytes();basis.append({"path":str(p),"pin":pin(b)})
 for p,r in watched.items():need(m.read(Path(p),r)[1]==r,"all exact116 physical inputs unchanged")
 report={"schema":"heptatorch.currentd690c378-original65-input-admission.v1","status":"PASS_COMPLETE_NEW113_TOOLS_AND_EXACT_CONTROLLER_BINDING","controller":cp,"complete_inverse":rp,"all116_inputs":watched,"source_basis":basis,"output":str(NEW_OUT),"output_volume_free_bytes":free,"CPU_seconds":time.process_time()-cpu,"elapsed_seconds":time.monotonic()-begin,"native_executed":False,"old_execution_replayed":False,"aggregate_cgroup_qualification":False}
 need(report["CPU_seconds"]<=10 and report["elapsed_seconds"]<=15,"original complete preparation bound");rr=write(ROOT/"PRE_NATIVE_INPUT_ADMISSION.json",report);signal.alarm(0);print(json.dumps({"status":report["status"],"controller":cp,"report":rr},sort_keys=True))
if __name__=="__main__":main()
