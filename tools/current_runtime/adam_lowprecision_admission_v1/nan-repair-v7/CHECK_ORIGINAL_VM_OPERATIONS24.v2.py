#!/usr/bin/env python3
"""Run exact HIA pure scalar operation closures with the original VM against the new fixed24 lawful reference."""
import argparse,hashlib,importlib.util,json,os,re,resource,signal,sys,time,traceback,zlib
from pathlib import Path,PurePosixPath
PROFILE=(137751,"cabc377f15f6d4ce0c30344dce7ce9969525db1b74b2dcf4359131a1c9200c5f")
REFERENCE=(272457,"eda4b31ec559a5875ca245366ee5e365d5ed26df92c7c42f017e95b31a7ffa8c")
PLAN=(35638,"859608fd16bc74da4273de08d850755c0e5e4d7cd819d957af966a61813e7bc2")
VM=(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c")
COUNTS=dict(functions=4581,blocks=44685,instructions=211173,units_planned=64)
LIMITS=dict(blocks=2560,blocks_per_function=256,functions=256,image_bytes=16777216,instructions=8192,link_bytes=33554432,object_bytes=1048576,objects=64,parameters=16,results=3,source_bytes=1048576,stack_bytes=8388608,stack_path_bytes=8384512,stack_reserve_bytes=4096)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only evidence")
 need(p.read_bytes()==b,"whole evidence readback")
def physical(p):
 s=p.stat();return{k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in("package","reference","plan","vm","output"):ap.add_argument("--"+k,type=Path,required=True)
 a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time()
 report=dict(schema="heptatorch.adam-lowprecision.original-VM-fixed-operations24.v7",status="FAIL",source_VM_executed=False,native_HIA_executed=False,Torch_executed=False,Owner_buffer_or_wire_used=False,aggregate_cgroup_qualification=False,cases=[])
 bound=[];bodies={}
 def read(p,want):
  st=physical(p);need(p.is_file()and not p.is_symlink(),"regular exact input");b=p.read_bytes();need(physical(p)==st and(len(b),pin(b)["sha256"])==tuple(want),"whole stable exact input "+str(p));bound.append(dict(path=str(p),physical=st,content=pin(b)));return b
 try:
  pb=read(a.package/"PROFILE.json",PROFILE);profile=json.loads(pb);need(profile["source_counts"]==COUNTS and profile["original14_limits"]==LIMITS,"unchanged original caps and exact source population")
  files=dict(profile["files"])
  for role in("builder","stack_inspector"):
   x=profile[role];want=dict(bytes=x["bytes"],sha256=x["sha256"]);need(x["path"]not in files or files[x["path"]]==want,"same exact source role");files[x["path"]]=want
  need(len(files)==112 and {str(p.relative_to(a.package))for p in a.package.rglob("*")if p.is_file()}==set(files)|{"PROFILE.json"},"whole exact113 source population")
  for n,w in files.items():
   pp=PurePosixPath(n);need(not pp.is_absolute()and str(pp)==n and ".."not in pp.parts,"original relative source member");bodies[n]=read(a.package/n,(w["bytes"],w["sha256"]))
  manifest=json.loads(bodies[profile["source_manifest"]]);need(len(manifest["units"])==64,"all original64 units")
  definitions={};unitrows=[]
  for unit in manifest["units"]:
   matches=[n for n,w in files.items()if Path(n).name==Path(unit["path"]).name and w["sha256"]==unit["sha256"]];need(len(matches)==1,"single exact full unit")
   name=matches[0];text=bodies[name].decode();found=list(re.finditer(r"^fn ([A-Za-z0-9_]+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n[\s\S]*?^end\n",text,re.M))
   need(found,"complete unit bodies")
   for m in found:definitions.setdefault(m[1],[]).append(dict(unit=name,body=m[0]))
   unitrows.append(dict(path=name,content=pin(bodies[name]),definitions=len(found)))
  rb=read(a.reference,REFERENCE);ref=json.loads(rb);qb=read(a.plan,PLAN);plan=json.loads(qb);vb=read(a.vm,VM)
  need(ref["status"]=="PASS_ACTUAL_FIXED_TORCH_ALL24_INTERMEDIATE_OPERATIONS"and ref["completed_cases"]==24 and len(plan["cases"])==24,"whole actual fixed intermediate reference")
  sp=importlib.util.spec_from_file_location("original_VM",a.vm);V=importlib.util.module_from_spec(sp);sp.loader.exec_module(V)
  roots=["half_mul_to_f32","owned_amsgrad_maximum","adam_lowp_half_maximum_result_v7","adam_lowp_inline_round_v1","adam_lowp_inline_update_v1"];pending=list(roots);funcs={};closure=[]
  while pending:
   name=pending.pop()
   if name in funcs:continue
   need(name in definitions and len(definitions[name])==1,"exact unambiguous complete scalar closure "+name)
   source=definitions[name][0];parsed=V.parse(source["body"]);targets=[]
   for block in parsed["blocks"].values():
    for inst in block["code"]:
     if inst[0]=="op"and inst[2]=="call":targets.append(inst[4]["function"])
   funcs[name]=source["body"];pending.extend(targets);closure.append(dict(name=name,unit=source["unit"],complete_body=pin(source["body"].encode()),direct_calls=targets))
  ambiguous={name:[dict(unit=x["unit"],complete_body=pin(x["body"].encode()))for x in candidates]for name,candidates in definitions.items()if len(candidates)>1}
  need(not(set(ambiguous)&set(funcs)),"no ambiguous definition enters exact scalar closure")
  machine=V.VM(funcs,maximum_steps=20_000_000)
  for spec,expected in zip(plan["cases"],ref["cases"]):
   need(spec==expected["spec"],"complete predeclared case identity");got=[];begin=machine.steps
   for lane,(left,right,denom)in enumerate(zip(spec["left"],spec["right"],spec["denominator"])):
    dt=spec["dtype"];inner=spec["size"];report["source_VM_executed"]=True
    if spec["operation"]=="maximum":
     l=machine.run("half_mul_to_f32",[left,dt]);r=machine.run("half_mul_to_f32",[right,dt]);old=machine.run("owned_amsgrad_maximum",[l,r]);wide=machine.run("adam_lowp_half_maximum_result_v7",[old,l,r,dt,lane,inner]);v=machine.run("adam_lowp_inline_round_v1",[wide,dt,lane,inner])
    else:
     need(spec["operation"]=="addcdiv_invalid"and spec["value"]==-0.3125,"exact ordinary fixed multiplier")
     v=machine.run("adam_lowp_inline_update_v1",[left,right,denom,0x3fd4000000000000,0x3ff0000000000000,dt,lane,inner])
    got.append(v)
   want=expected["result"]["logical_bits"];differences=[dict(index=i,actual=x,expected=y)for i,(x,y)in enumerate(zip(got,want))if x!=y]
   row=dict(case=spec["case"],spec=spec,actual=got,expected=want,differences=differences,VM_steps=machine.steps-begin,status="PASS"if not differences else"FAIL");report["cases"].append(row);put(a.output/("case-%02d.json"%spec["case"]),enc(row))
  need(not machine.stores,"pure scalar no memory writes");used={n:funcs[n]for n in sorted(machine.calls)};proof=enc(dict(original_VM=pin(vb),complete_scalar_closure=closure,excluded_unreachable_ambiguous_definitions=ambiguous,complete_used_function_bodies=used,complete_returns=machine.returns,call_counts=dict(machine.calls),block_counts=[dict(function=f,block=b,count=n)for(f,b),n in sorted(machine.blocks.items())],VM_steps=machine.steps));compressed=zlib.compress(proof,6);d=zlib.decompressobj();back=d.decompress(compressed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and back==proof,"complete VM proof zlib inverse");put(a.output/"COMPLETE_VM_PROOF.json.zlib",compressed)
  for x in bound:need(physical(Path(x["path"]))==x["physical"]and pin(Path(x["path"]).read_bytes())==x["content"],"whole actual source/reference/VM unchanged")
  report.update(inputs=bound,all64_units=unitrows,defined_functions=sum(len(x)for x in definitions.values()),unambiguous_scalar_closure_functions=len(funcs),excluded_unreachable_ambiguous_names=len(ambiguous),used_functions=len(used),VM_steps=machine.steps,proof=dict(compressed=pin(compressed),decoded=pin(proof)),complete_inputs_after_equal=True)
  report["status"]="PASS_ORIGINAL_VM_ALL24_FIXED_OPERATIONS"if all(x["status"]=="PASS"for x in report["cases"])else"FAIL_ORIGINAL_VM_FIXED_OPERATIONS"
 except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),HIA_stack=getattr(e,"hia_stack",None))
 report.update(completed_cases=len(report["cases"]),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=90,alarm=120,outer=150,AS=2147483648,nice=19,VM_steps=20_000_000))
 if report["status"].startswith("PASS_")and(report["CPU_seconds"]>90 or report["wall_seconds"]>120):report["semantic_status"]=report["status"];report["status"]="FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND"
 put(a.output/"REPORT.json",enc(report));print(json.dumps({k:report.get(k)for k in("status","completed_cases","VM_steps","used_functions","CPU_seconds","wall_seconds","failure")}),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
