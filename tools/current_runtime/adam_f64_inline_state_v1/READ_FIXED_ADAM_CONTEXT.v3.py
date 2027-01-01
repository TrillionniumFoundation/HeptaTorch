#!/usr/bin/env python3
"""Read full fixed Adam/F64 source context; no model/native execution."""
import argparse,hashlib,json,os,re,resource,signal,time
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"whole output")
 need(p.read_bytes()==b,"whole readback")
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--package",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)))
 def expired(*x):raise TimeoutError("source-only15-second bound")
 signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,15);start,cpu=time.monotonic(),time.process_time()
 profile=a.package/"PROFILE.json";pr=profile.read_bytes();need((len(pr),pin(pr)["sha256"])==(118015,"9280af7b700c6be55c6ccc078e1815a0a60284fa2872f5fed3f1fcdfd73916e3"),"whole fixed38b5 MOV32 profile")
 source=a.package/"source82/tools/current_runtime/source";rp=source/"runtime.hepta";raw=rp.read_bytes();need((len(raw),pin(raw)["sha256"])==(15866790,"38b5a8b26f883d6de0a239994b9281fa911893681357752c238cfbb305b53bac"),"whole fixed baseline runtime")
 text=raw.decode();heads=list(re.finditer(r"^fn ([^(]+)\(",text,re.M));need(len(heads)==4540,"full unchanged4540")
 definitions={m.group(1):text[m.start():heads[i+1].start()if i+1<len(heads)else len(text)]for i,m in enumerate(heads)};need(len(definitions)==4540,"unique full bodies")
 names=[n for n in definitions if n.startswith(("owned_rankn_adam_","adam_f64_","adam_public_state_"))or n in("owned_rmsprop_real_rankn_public","owned_adam_fill_group","owned_adam_initialize","owned_adam_new_moment","owned_adam_new_step","owned_adam_audit_state","owned_adam_zero","adam_scalar66_preflight","adam_scalar66_element","adam_scalar67_apply","adam_scalar67_step_loop","adam_scalar67_config","adam_scalar67_step_word","adam_scalar66_f32_element","adam_scalar66_f32_amsgrad_element","adam_scalar64_create_tagged","private_tensor","ranknmmad3128_shape_equal")]
 units={};unitpins=[]
 mr=(source/"manifest.json").read_bytes();need((len(mr),pin(mr)["sha256"])==(12258,"24f56389e500d4f65410c2c1636e3490c120b6e7f09be8b4fcdbab7388e10ae3"),"fixed whole64 manifest");manifest=json.loads(mr)
 for u in manifest["units"]:
  p=source/u["path"];b=p.read_bytes();need(pin(b)["sha256"]==u["sha256"],"complete exact unit body");unitpins.append(dict(path=str(p),content=pin(b)))
  for m in re.finditer(rb"^fn ([^(]+)\([^\n]* entry\(",b,re.M):
   n=m.group(1).decode()
   if n in names:need(n not in units,"one unit definition");units[n]=p.name
 need(len(unitpins)==64 and set(units)==set(names),"all selected whole definitions in complete64")
 rows=[]
 (a.output/"functions").mkdir()
 for n in names:
  body=definitions[n].encode();put(a.output/"functions"/(n+".hepta"),body);rows.append(dict(name=n,unit=units[n],body=body.decode(),content=pin(body),calls=re.findall(r'"function":"([^"]+)"',body.decode())))
 need(rp.read_bytes()==raw and profile.read_bytes()==pr,"whole inputs unchanged")
 context=dict(schema="heptatorch.adam-F64.fixed-source-context.v1",source=pin(raw),profile=pin(pr),functions=rows,whole_selected_functions=len(rows),source_VM_executed=False,native_executed=False,all64_units=unitpins);cb=enc(context);put(a.output/"CONTEXT.json",cb)
 result=dict(status="PASS_READONLY_FIXED_COMPLETE_ADAM_F64_CONTEXT",functions=len(rows),context=pin(cb),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,native_executed=False,source_VM_executed=False);put(a.output/"REPORT.json",enc(result));print(json.dumps(result,sort_keys=True));signal.setitimer(signal.ITIMER_REAL,0)
if __name__=="__main__":main()

