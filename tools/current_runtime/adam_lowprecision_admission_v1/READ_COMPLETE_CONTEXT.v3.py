#!/usr/bin/env python3
"""Read complete fixed Adam/Half/BFloat16 source context; no model/native execution."""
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
 profile=a.package/"PROFILE.json";pr=profile.read_bytes();need((len(pr),pin(pr)["sha256"])==(129472,"6bcb9635dfc935c44239150c7507d83093bc7f72d0c28a94ad22ff33a8dd3b1b"),"whole fixed8b83e0a1 profile")
 source=a.package/"source82/tools/current_runtime/source";rp=source/"runtime.hepta";raw=rp.read_bytes();need((len(raw),pin(raw)["sha256"])==(15869210,"8b83e0a19c9142758dd3c590645e15e236c5a51871d4c4f2c91490d99e41e6fd"),"whole fixed baseline runtime")
 text=raw.decode();heads=list(re.finditer(r"^fn ([^(]+)\(",text,re.M));need(len(heads)==4540,"full unchanged4540")
 definitions={m.group(1):text[m.start():heads[i+1].start()if i+1<len(heads)else len(text)]for i,m in enumerate(heads)};need(len(definitions)==4540,"unique full bodies")
 names=[n for n in definitions if any(x in n for x in("adam","rmsprop","r57_sgd_lowp","half_mul","owned_amsgrad","typedview2765","native_half_cast","half_dtype","r57_rankn_half","retainedlayout_leaf","r45_ad_leaf","optimizer_audit"))or n in("private_tensor","public_node","ranknmmad3128_shape_equal","ranknmmad3128_dtype","ranknmmad3128_plain","ranknmmad3128_leaf","ranknmmad3128_any","rankn_shape_base","rankn_to_copy_offset","gradient_leaf_state_r53_v1","get2","put2","get4","put4","getw","putw","dtype_width")]
 units={};unitpins=[]
 mr=(source/"manifest.json").read_bytes();need((len(mr),pin(mr)["sha256"])==(12251,"28180722efccd19322faac4086a65ba7ca0a291b81b22cd4642bcff0b5b7722c"),"fixed whole64 manifest");manifest=json.loads(mr)
 for u in manifest["units"]:
  p=source/u["path"];b=p.read_bytes();need(pin(b)["sha256"]==u["sha256"],"complete exact unit body");unitpins.append(dict(path=str(p),content=pin(b)))
  for m in re.finditer(rb"^fn ([^(]+)\([^\n]* entry\(",b,re.M):
   n=m.group(1).decode()
   if n in names:units.setdefault(n,[]).append(p.name)
 need(len(unitpins)==64 and set(units)==set(names),"all selected whole definitions in complete64")
 expected_shared={"getw":["rng03.hepta","scan3920v1_00.hepta"],"putw":["rng03.hepta","scan3920v1_01.hepta"],"get4":["rng03.hepta","f64_bcast_union_r38_v1.hepta"],"put4":["rng03.hepta","scan3920v1_04.hepta"]}
 need({n:us for n,us in units.items()if len(us)>1}==expected_shared,"only four exact original repeated provider names")
 rows=[]
 (a.output/"functions").mkdir()
 for n in names:
  body=definitions[n].encode();put(a.output/"functions"/(n+".hepta"),body);rows.append(dict(name=n,unit=units[n],body=body.decode(),content=pin(body),calls=re.findall(r'"function":"([^"]+)"',body.decode())))
 need(rp.read_bytes()==raw and profile.read_bytes()==pr,"whole inputs unchanged")
 for row in unitpins:need(pin(Path(row["path"]).read_bytes())==row["content"],"every complete unit unchanged")
 provider=(source/"units/rng03.hepta").read_bytes();need(pin(provider)==next(row["content"]for row in unitpins if Path(row["path"]).name=="rng03.hepta"),"complete fixed external rounding provider");put(a.output/"rng03.hepta",provider)
 context=dict(schema="heptatorch.adam-lowprecision.fixed-source-context.v1",source=pin(raw),profile=pin(pr),functions=rows,whole_selected_functions=len(rows),source_VM_executed=False,native_executed=False,all64_units=unitpins,complete_rounding_provider=dict(body=provider.decode(),content=pin(provider)));cb=enc(context);put(a.output/"CONTEXT.json",cb)
 result=dict(status="PASS_READONLY_FIXED_COMPLETE_ADAM_LOWP_CONTEXT",functions=len(rows),context=pin(cb),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,native_executed=False,source_VM_executed=False);need(result["CPU_seconds"]<=10 and result["wall_seconds"]<15,"observed original10CPU15wall source-only bound");put(a.output/"REPORT.json",enc(result));print(json.dumps(result,sort_keys=True));signal.setitimer(signal.ITIMER_REAL,0)
if __name__=="__main__":main()
