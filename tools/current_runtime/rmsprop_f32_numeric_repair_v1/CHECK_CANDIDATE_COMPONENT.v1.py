#!/usr/bin/env python3
"""New source-only RMSprop denominator candidate: exact existing HIA provider, captured legal case19."""
import argparse,hashlib,importlib.util,json,os,re,resource,signal,struct,time,traceback
from pathlib import Path
PINS={
"source":(15889836,"1ccddf5458bc5e40f2f454dbb6a42a40eccfcb3ab13ccaea7e90f43853a26873"),
"reference":(1829080,"c388a0e1334c4b11c5e9820535297ca320f20c4e2ac0c6440057c0a925949bc9"),
"torch":(22909,"6100b8cf24fe14cc1418a2e2d47f875211e7c87277830a476ffb1c65010216f9"),
"original":(20281,"44f2ca94475fd8a49e0170c2bc4d1f063397f5e86b68d208a51d56863f5a3205"),
"vm":(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
"relation":(2452,"fdac071dbd8386b9998c7e8bc2511dfb54ab31f1c72449404615819c4bbf6263")}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete write")
 need(p.read_bytes()==b,"full output readback")
def read(p,w):
 st=p.stat();b=p.read_bytes();end=p.stat()
 need((st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns)==(end.st_dev,end.st_ino,end.st_size,end.st_mtime_ns,end.st_ctime_ns),"same input physical identity")
 need((len(b),hashlib.sha256(b).hexdigest())==w,"full fixed input")
 return b
def word(x):return struct.unpack("<I",struct.pack("<f",x))[0]
def wide(x):return struct.unpack("<Q",struct.pack("<d",x))[0]
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in (*PINS,"output"):ap.add_argument("--"+n,type=Path,required=True)
 a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(120);os.nice(max(0,19-os.nice(0)))
 start=time.monotonic();cpu=time.process_time();report={"schema":"heptatorch.rmsprop.case19.existing-HIA-sqrt-candidate.v1","status":"FAIL","ordinary_captured_values_only":True,"native_executed":False,"Torch_executed":False,"Owner_tests":False,"observations":[]}
 try:
  raw={n:read(getattr(a,n),p)for n,p in PINS.items()}
  relation=json.loads(raw["relation"]);old_body=relation["before"];new_body=relation["after"]
  need(old_body.replace('{"function":"sqrtf"}','{"function":"adam_f32_sqrt_exha_r46_v1"}')==new_body,"only exact pure call replacement")
  need(new_body.replace('{"function":"adam_f32_sqrt_exha_r46_v1"}','{"function":"sqrtf"}')==old_body,"complete exact inverse")
  source=raw["source"].decode();need(source.count(old_body)==1,"whole old body exists once")
  candidate=source.replace(old_body,new_body)
  need(candidate.replace(new_body,old_body)==source,"whole aggregate inverse")
  original_bodies={m.group(1):m.group(0)for m in re.finditer(r"^fn (\w+)\([^\n]*\).*?^end\n",source,re.M|re.S)}
  bodies=dict(original_bodies);need(bodies["rmsprop_math_denominator"]==old_body,"full fixed aggregate body");bodies["rmsprop_math_denominator"]=new_body
  need(len(bodies)==4543 and sum(bodies[n]!=original_bodies[n]for n in bodies)==1,"all4543 bodies exactly one changed")
  closure={};todo=["rmsprop_math_gradient","rmsprop_math_square_avg","rmsprop_math_grad_avg","rmsprop_math_denominator","rmsprop_math_momentum","rmsprop_math_parameter","rmsprop_math_alpha_weight","adam_f32_sqrt_exha_r46_v1"]
  while todo:
   n=todo.pop()
   if n in closure:continue
   need(n in bodies,"complete unchanged provider");closure[n]=bodies[n];todo.extend(re.findall(r'"function":"([^"]+)"',bodies[n]))
  spec=importlib.util.spec_from_file_location("_fixed_VM",a.vm);V=importlib.util.module_from_spec(spec);exec(compile(raw["vm"],str(a.vm),"exec"),V.__dict__)
  for body in closure.values():V.parse(body)
  put(a.output/"COMPLETE_CANDIDATE_HIA_CLOSURE.json",enc(closure))
  put(a.output/"COMPLETE_SOURCE_RELATION.json",raw["relation"])
  source_relation={"original":pin(raw["source"]),"candidate":pin(candidate.encode()),"functions":4543,"only_changed_body":"rmsprop_math_denominator","whole_forward_reverse":True,"all_other4542_bodies_equal":True,"same_public_ABI":True,"unit_name":"integration3941_partition_r40_v1.hepta"}
  put(a.output/"WHOLE_SOURCE_BINDING.json",enc(source_relation))
  del source,candidate,original_bodies,bodies
  ref=json.loads(raw["reference"])["cases"][19];old=json.loads(raw["original"]);torch={x["operation"]:x["tensor"]for x in json.loads(raw["torch"])}
  before=ref["stages"][5]["observed"];states={x["key"]:x["tensor"]["logical_bits"]for x in before["state"][0]}
  group=before["param_groups"][0];params=before["parameters"][0]["parameter"]["logical_bits"];grads=before["parameters"][0]["gradient"]["logical_bits"]
  need(len(params)==len(grads)==34 and ref["name"]=="broadcast-gradient-rows17","all34 exact captured components")
  vm=V.VM(closure,maximum_steps=20000000)
  alpha=word(group["alpha"]);weight=vm.run("rmsprop_math_alpha_weight",[wide(group["alpha"])])
  eps=word(group["eps"]);wd=word(group["weight_decay"]);momentum=word(group["momentum"]);lr=word(group["lr"])
  for i,(p,g)in enumerate(zip(params,grads)):
   gradient=vm.run("rmsprop_math_gradient",[p,g,wd,int(group["maximize"]),int(group["weight_decay"]!=0)])
   variance=vm.run("rmsprop_math_square_avg",[states["square_avg"][i],gradient,alpha,weight])
   average=vm.run("rmsprop_math_grad_avg",[states["grad_avg"][i],gradient,weight,int(i<32)])
   denominator=vm.run("rmsprop_math_denominator",[variance,average,eps,int(group["centered"])])
   buffer=vm.run("rmsprop_math_momentum",[states["momentum_buffer"][i],gradient,denominator,momentum])
   parameter=vm.run("rmsprop_math_parameter",[p,gradient,denominator,buffer,lr,1])
   values={"gradient":gradient,"variance":variance,"average":average,"denominator":denominator,"buffer":buffer,"parameter":parameter}
   expected={k:torch[n]["logical_bits"][i]for k,n in
    (("gradient","02-weight-decay"),("variance","04-square-update"),("average","05-gradient-average"),("denominator","08-denominator"),("buffer","12-original-addcdiv"),("parameter","13-parameter-update"))}
   row={"index":i,"candidate":values,"fixed_Torch":expected,"all_six_exact":values==expected,"old_buffer":old["observations"][i]["original_buffer"]}
   report["observations"].append(row)
   need(values==expected,"all actual Torch intermediate bits "+str(i))
  put(a.output/"COMPLETE_VM_RETURNS.json",enc(vm.returns))
  put(a.output/"COMPLETE_VM_BLOCKS.json",enc([{"function":f,"block":b,"count":n}for(f,b),n in sorted(vm.blocks.items())]))
  for n,p in PINS.items():need(read(getattr(a,n),p)==raw[n],"all complete fixed inputs final readback")
  report.update(status="PASS_ALL34_SIX_INTERMEDIATES_EXACT_FIXED_TORCH",functions=len(closure),whole_source_binding=source_relation,VM_steps=vm.steps,calls=dict(vm.calls),original_VM_unchanged=True,all34_and204_bits_equal=True,native_application_qualification=False,whole_domain_qualification=False)
 except BaseException as ex:
  report["failure"]={"type":type(ex).__name__,"message":str(ex),"traceback":traceback.format_exc()}
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits={"CPU":90,"wall":120,"outer":150,"AS":268435456,"VM_steps":20000000})
 if report["CPU_seconds"]>90 or report["wall_seconds"]>120:report["status"]="FAIL_RESOURCE"
 put(a.output/"REPORT.json",enc(report));print(json.dumps({k:report.get(k)for k in("status","functions","VM_steps","CPU_seconds","wall_seconds","failure")}),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
