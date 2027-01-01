#!/usr/bin/env python3
"""Copy exact frozen native controls and completed reference bytes; no execution of either."""
import argparse,hashlib,json,os,resource,signal,time
from pathlib import Path
ROWS=json.loads(r'''[{"target":"ORIGINAL_GENERIC_NATIVE24.py","path":"/workspace/library-files/heptatorch-execution-cp175/owner/adam-f64-state-v1/CHECK_NATIVE_ADAM_F64_24.v1.py","content":{"bytes":24325,"sha256":"040879e4f65975c1de68079a5a7a6a3bb4ef5baa7f10812bdfe6e2eaa1ccab19","git_blob_sha":"de9496982b97c6144a99a8e5f50a00a33e7c887d"}},{"target":"ORIGINAL_GENERIC_OUTER24.py","path":"/workspace/library-files/heptatorch-execution-cp175/owner/adam-f64-state-v1/RUN_NATIVE_ADAM_F64_24_ONCE.v1.py","content":{"bytes":4523,"sha256":"399ddf7fd8905e18e0412e3abea7d10d1d7a2faad5bffe701ddfcc271a1702fb","git_blob_sha":"ded54c4404878cc93430356c64276a4776901071"}},{"target":"ORIGINAL_NATIVE65_BINDING_READER.py","path":"/workspace/library-files/heptatorch-execution-cp175/owner/adam-f64-state-v1/READ_COMPLETE_F64_NATIVE_BINDING.v1.py","content":{"bytes":12144,"sha256":"2d5e792d7496822032a34553eb00627b7a4bf9ec4add8c5e8e120aa6d9f1f855","git_blob_sha":"c15625f0de3a6f6f0f9ccfc8b34f724c4b83178c"}},{"target":"PROC_EXIT_NATIVE_HELPERS.v2.py","path":"/workspace/library-files/heptatorch-execution-cp175/owner/adam-f64-state-v1/PROC_EXIT_NATIVE_HELPERS.v2.py","content":{"bytes":43508,"sha256":"1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13","git_blob_sha":"3bab5a762ac47b6c0f9d614cf5bcb8d5fbed8e73"}},{"target":"PROC_EXIT_PIPE_SUPERVISOR.v2.py","path":"/workspace/library-files/heptatorch-execution-cp175/owner/adam-f64-state-v1/PROC_EXIT_PIPE_SUPERVISOR.v2.py","content":{"bytes":15402,"sha256":"803b353a1b3f3c443d8bc34b84a96de18e7ada0697a5a3d6551d0c2af6bbb739","git_blob_sha":"dcbb9f2de2d228f84c61bae4fe348a97aee0ad07"}},{"target":"PREDECLARED_F64_RANK64_20.json","path":"/workspace/library-files/heptatorch-execution-cp175/root-f64-adam-rank64-v1/PREDECLARED_F64_RANK64_20.json","content":{"bytes":46377,"sha256":"4f001b10387c0de22473d329ffdf5764aa964e09e17ce8681db14de2c7c867b4","git_blob_sha":"5c4f1b18702bfec7f4bd67f88894e45d13b6319d"}},{"target":"FIXED_REFERENCE20_REPORT.json","path":"/workspace/library-files/heptatorch-execution-cp175/root-f64-adam-rank64-v1/actual-reference20-v1/result/REPORT.json","content":{"bytes":2230675,"sha256":"b189905c0ce527d502467b84e0b3b8536ed56a60453f7ef687c11e0cce2648c0","git_blob_sha":"2938b12901d87de962ccc3f25516ac71279159c0"}},{"target":"FIXED_REFERENCE20_TERMINAL.json","path":"/workspace/library-files/heptatorch-execution-cp175/root-f64-adam-rank64-v1/actual-reference20-v1/TERMINAL.json","content":{"bytes":3307,"sha256":"c61db4e42f86d5379e348f88bf68e2feafcb8d6131955a2e6e333e0509f6980c","git_blob_sha":"33c9b4b17b6919855e629d93b73e37236503e441"}},{"target":"ORIGINAL_PARENT_CLIENT14_MANIFEST.json","path":"/workspace/library-files/heptatorch-execution-cp175/owner/adam-f64-state-v1/client-source-v1/CLIENT14_MANIFEST.json","content":{"bytes":2683,"sha256":"a071a944787fe8dfa0651f93a035ab642f229f1009a072a044e7dfd801a6e256","git_blob_sha":"5396137c7b0b37fdd47115e1a733a358bbbb75ff"}}]''')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 assert not any(q.is_symlink()for q in(p,*p.parents))
 s=p.stat();return tuple(getattr(s,"st_"+k)for k in("dev","ino","mode","size","mtime_ns","ctime_ns"))
def put(p,b):
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 start=time.monotonic();cpu=time.process_time();a.output.mkdir(parents=True,exist_ok=False);observed=[]
 for r in ROWS:
  p=Path(r["path"]);ph=physical(p);b=p.read_bytes();assert pin(b)==r["content"] and physical(p)==ph
  put(a.output/r["target"],b);assert physical(p)==ph and pin(p.read_bytes())==r["content"]
  observed.append(dict(source=r["path"],physical=ph,target=r["target"],content=r["content"],exact_bytes_copied=True))
 # Python preserves the exact integer bit patterns; source files are copied verbatim.
 plan=json.loads((a.output/"PREDECLARED_F64_RANK64_20.json").read_bytes());refraw=(a.output/"FIXED_REFERENCE20_REPORT.json").read_bytes();ref=json.loads(refraw);term=json.loads((a.output/"FIXED_REFERENCE20_TERMINAL.json").read_bytes())
 assert len(plan["cases"])==plan["F64_cases"]==20 and plan["F32_controls"]==0
 assert plan["ordinary_valid_Tensor_API_only"]is True and plan["damaged_Owner_or_malformed_wire"]is False
 assert ref["status"]=="PASS_ACTUAL_FIXED_TORCH_ALL20_ADAM_F64_RANK64_LIFECYCLES_ONLY" and ref["completed_cases"]==ref["passed_cases"]==20 and ref["completed_stages"]==180
 assert term["worker_report"]==pin(refraw) and term["exit_code"]==0 and term["stdout_EOF"] and term["stderr_EOF"] and term["child_reaped"] and term["retry_count"]==0 and not term["timed_out"]
 assert term["actual_child_CPU_within_original_bound"] and term["final_readback_within_original_outer_bound"] and term["actual_child_CPU_seconds"]<=90 and term["complete_final_readback_elapsed_seconds"]<=150
 for i,(c,e)in enumerate(zip(plan["cases"],ref["cases"])):
  assert c["case"]==i and c["dtype"]==4 and c["rank"]in(5,17,64) and c==e["spec"] and e["status"]=="PASS_ACTUAL_FIXED_TORCH_ORDINARY_ADAM_LIFECYCLE_ONLY" and len(e["stages"])==9
 report=dict(schema="heptatorch.adam-f64-rank64.fixed20-complete-materialization.v1",status="PASS_ALL_FIXED_NATIVE_CONTROLS_AND_REFERENCE20_BYTES",observed=observed,exact_plan_and_reference_bytes_not_reserialized=True,completed_original_reference_cases=20,completed_original_reference_stages=180,new_Torch_execution=False,new_native_execution=False,new_VM_execution=False,limits=dict(CPU_seconds=10,alarm_seconds=15,AS_bytes=256<<20,nice=19),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 assert report["CPU_seconds"]<=10 and report["wall_seconds"]<=15;put(a.output/"REPORT.json",enc(report));print(json.dumps({k:report[k]for k in("status","CPU_seconds","wall_seconds")}),flush=True);signal.alarm(0)
if __name__=="__main__":main()
