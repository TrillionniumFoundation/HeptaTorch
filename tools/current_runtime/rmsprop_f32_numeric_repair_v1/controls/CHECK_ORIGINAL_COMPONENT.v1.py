#!/usr/bin/env python3
"""New cut-free HIA component observation from already captured ordinary RMSprop case19."""
import argparse,hashlib,importlib.util,json,os,re,resource,signal,struct,time,traceback
from pathlib import Path
SOURCE=(15889836,"1ccddf5458bc5e40f2f454dbb6a42a40eccfcb3ab13ccaea7e90f43853a26873")
REFERENCE=(1829080,"c388a0e1334c4b11c5e9820535297ca320f20c4e2ac0c6440057c0a925949bc9")
NATIVE=(3049620,"7b0b14b110cb858d14442c16b8fa96a661210429438ca2ee6ae322a4b1e47ead")
VM_PIN=(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"complete write")
 need(p.read_bytes()==b,"full readback")
def read(p,w):
 b=p.read_bytes();need((len(b),hashlib.sha256(b).hexdigest())==w,"full fixed role");return b
def f32word(x):return struct.unpack("<I",struct.pack("<f",x))[0]
def f64word(x):return struct.unpack("<Q",struct.pack("<d",x))[0]
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in("source","reference","native","vm","output"):ap.add_argument("--"+n,type=Path,required=True)
 a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(120);os.nice(max(0,19-os.nice(0)))
 start=time.monotonic();cpu=time.process_time();report={"status":"FAIL","schema":"heptatorch.rmsprop-case19.original-HIA-component.v1","Torch_executed":False,"native_executed":False,"Owner_tests":False,"original_VM_changed":False,"observations":[]}
 try:
  source_raw=read(a.source,SOURCE);reference_raw=read(a.reference,REFERENCE);native_raw=read(a.native,NATIVE);vm_raw=read(a.vm,VM_PIN)
  spec=importlib.util.spec_from_file_location("_original_vm",a.vm);V=importlib.util.module_from_spec(spec);exec(compile(vm_raw,str(a.vm),"exec"),V.__dict__)
  source=source_raw.decode();starts=[(m.start(),m.group(1))for m in re.finditer(r"^fn (\w+)\(",source,re.M)]
  all_defs={n:source[p:(starts[i+1][0]if i+1<len(starts)else len(source))].rstrip()+"\n"for i,(p,n)in enumerate(starts)}
  roots=["rmsprop_math_gradient","rmsprop_math_square_avg","rmsprop_math_grad_avg","rmsprop_math_denominator","rmsprop_math_momentum","rmsprop_math_parameter","rmsprop_math_alpha_weight","sqrtf","divf","fmaf","mulf","addf","subf"]
  definitions={};todo=list(roots)
  while todo:
   name=todo.pop()
   if name in definitions:continue
   need(name in all_defs,"full exact callee provider");definitions[name]=all_defs[name]
   V.parse(definitions[name]);todo.extend(re.findall(r'"function":"([^"]+)"',definitions[name]))
  put(a.output/"COMPLETE_ORIGINAL_HIA_CLOSURE.json",enc(definitions));del all_defs,source,source_raw
  vm=V.VM(definitions,maximum_steps=20000000)
  expected=json.loads(reference_raw)["cases"][19];actual=json.loads(native_raw)["cases"][19]
  before=expected["stages"][5]["observed"];after=expected["stages"][6]["observed"]
  need(actual["stages"][5]["actual"]["observed"]==before,"whole actual previous native/Torch state equal")
  ps=before["parameters"][0]["parameter"]["logical_bits"];gs=before["parameters"][0]["gradient"]["logical_bits"]
  old={x["key"]:x["tensor"]["logical_bits"]for x in before["state"][0]};new={x["key"]:x["tensor"]["logical_bits"]for x in after["state"][0]}
  native_new={x["key"]:x["tensor"]["logical_bits"]for x in actual["stages"][6]["actual"]["observed"]["state"][0]}
  group=before["param_groups"][0]
  alpha=f32word(group["alpha"]);weight=vm.run("rmsprop_math_alpha_weight",[f64word(group["alpha"])])
  eps=f32word(group["eps"]);wd=f32word(group["weight_decay"]);momentum=f32word(group["momentum"])
  for index,(p,g)in enumerate(zip(ps,gs)):
   gradient=vm.run("rmsprop_math_gradient",[p,g,wd,int(group["maximize"]),int(group["weight_decay"]!=0)])
   variance=vm.run("rmsprop_math_square_avg",[old["square_avg"][index],gradient,alpha,weight])
   average=vm.run("rmsprop_math_grad_avg",[old["grad_avg"][index],gradient,weight,int(index<32)])
   denominator=vm.run("rmsprop_math_denominator",[variance,average,eps,int(group["centered"])])
   buffer=vm.run("rmsprop_math_momentum",[old["momentum_buffer"][index],gradient,denominator,momentum])
   separate_variance=vm.run("subf",[variance,vm.run("mulf",[average,average])])
   separate_denominator=vm.run("addf",[vm.run("sqrtf",[separate_variance]),eps])
   separate_buffer=vm.run("rmsprop_math_momentum",[old["momentum_buffer"][index],gradient,separate_denominator,momentum])
   scaled=vm.run("mulf",[weight,gradient]);separate_square=vm.run("addf",[vm.run("mulf",[old["square_avg"][index],alpha]),vm.run("mulf",[scaled,gradient])])
   row={"index":index,"gradient":gradient,"variance":variance,"average":average,"original_denominator":denominator,
        "original_buffer":buffer,"native_buffer":native_new["momentum_buffer"][index],"Torch_buffer":new["momentum_buffer"][index],
        "separate_variance":separate_variance,"separate_denominator":separate_denominator,"separate_buffer":separate_buffer,
        "Torch_square":new["square_avg"][index],"separate_square":separate_square,
        "original_HIA_matches_native":buffer==native_new["momentum_buffer"][index],
        "separate_centered_math_matches_Torch":separate_buffer==new["momentum_buffer"][index]}
   need(variance==new["square_avg"][index]and average==new["grad_avg"][index],"original HIA state roots reproduce actual states")
   report["observations"].append(row)
  report.update(status="PASS_COMPLETE_NEW_ORIGINAL_HIA_COMPONENT_OBSERVATION",functions=len(definitions),full_closure=pin(enc(definitions)),VM_steps=vm.steps,original_HIA_all_native=all(r["original_HIA_matches_native"]for r in report["observations"]),separate_centered_all_Torch=all(r["separate_centered_math_matches_Torch"]for r in report["observations"]),calls=dict(vm.calls),whole_domain_qualification=False,public_runtime_qualification=False)
  put(a.output/"COMPLETE_VM_RETURNS.json",enc(vm.returns));put(a.output/"COMPLETE_VM_BLOCKS.json",enc([{"function":f,"block":b,"count":n}for(f,b),n in sorted(vm.blocks.items())]))
  need(read(a.source,SOURCE)and read(a.reference,REFERENCE)and read(a.native,NATIVE)and read(a.vm,VM_PIN),"all original fixed inputs final reread")
 except BaseException as ex:report["failure"]={"type":type(ex).__name__,"message":str(ex),"traceback":traceback.format_exc()}
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits={"CPU":90,"wall":120,"outer":150,"AS":268435456,"VM_steps":20000000})
 if report["CPU_seconds"]>90 or report["wall_seconds"]>120:report["status"]="FAIL_RESOURCE"
 put(a.output/"REPORT.json",enc(report));print(json.dumps({k:report.get(k)for k in("status","functions","VM_steps","original_HIA_all_native","separate_centered_all_Torch","CPU_seconds","wall_seconds","failure")}),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
