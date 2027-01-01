#!/usr/bin/env python3
"""Read complete fixed Adagrad and RMSprop state definitions; execute no tensor code."""
import argparse,hashlib,json,os,re,resource,signal,stat,time
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def need(v,m):
 if not v:raise ValueError(m)
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--package",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 start=time.monotonic();cpu=time.process_time();need(not a.output.exists(),"fresh read context");a.output.mkdir(parents=True)
 path=a.package/"source82/tools/current_runtime/source/runtime.hepta";s=path.stat();raw=path.read_bytes()
 need(pin(raw)=={"bytes":15889856,"sha256":"de372dbbb3ab0b1cb195887f28742aab4cc7d2dabb6d928b070be6505c4090edd"},"fixed whole parent runtime")
 bodies={m.group(1):m.group(0) for m in re.finditer(r"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n",raw.decode(),re.M|re.S)}
 need(len(bodies)==4543,"whole parent population")
 selected=sorted(n for n in bodies if "adagrad" in n or n.startswith("rmsprop_public_") or n in {
 "owned_rmsprop_optional_release","private_tensor_release","private_tensor_retain","adam_public_state_tensor_r46_v1",
 "owned_rmsprop_state_count","owned_rmsprop_key","owned_rmsprop_key_group","owned_rmsprop_occurrence",
 "owned_rmsprop_parameter_moment","owned_rmsprop_default_new_step","owned_rankn_adam_address","owned_rankn_adam_publish",
 "rmsprop_math_denominator","rmsprop_math_parameter","rmsprop_math_gradient","adam_scalar64_previous_owned_optimizer_command"})
 rows={}
 for n in selected:
  body=bodies[n].encode();calls=re.findall(r'"function":"([^"]+)"',bodies[n])
  rows[n]={**pin(body),"body":bodies[n],"calls":calls}
 result={"schema":"heptatorch.adagrad.f32.fixed-source-context.v1","status":"PASS_WHOLE_SOURCE_READ_ONLY","runtime":pin(raw),"runtime_functions":len(bodies),"selected":len(rows),"functions":rows,"source_VM_executed":False,"native_executed":False,"Torch_executed":False}
 end=path.stat();need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(end.st_dev,end.st_ino,end.st_size,end.st_mtime_ns,end.st_ctime_ns),"unchanged physical source")
 payload=encode(result);(a.output/"CONTEXT.json").write_bytes(payload);need((a.output/"CONTEXT.json").read_bytes()==payload,"whole output")
 report={"status":result["status"],"context":pin(payload),"functions":len(rows),"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"limits":{"CPU":10,"wall":15,"outer":20,"AS":268435456,"nice":19},"source_VM_executed":False,"native_executed":False,"Torch_executed":False}
 (a.output/"REPORT.json").write_bytes(encode(report));print(json.dumps(report),flush=True)
if __name__=="__main__":main()
