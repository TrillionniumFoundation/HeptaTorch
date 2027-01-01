#!/usr/bin/env python3
"""Pure scalar original-VM checks for one private Adam Half result selector; no Owner, wire, native or Torch."""
import argparse,hashlib,importlib.util,json,os,resource,signal,time
from pathlib import Path
VM_PIN=(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c")
BODY_PIN=(2640,"f0730b8ba41267915f1d4cfa0892677f2677951655ad595d61c247607b9f34b4")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"complete create-only scalar evidence")
 need(p.read_bytes()==b,"whole scalar evidence readback")
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--vm",type=Path,required=True);ap.add_argument("--body",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time()
 vb=a.vm.read_bytes();hb=a.body.read_bytes();need((len(vb),pin(vb)["sha256"])==VM_PIN and(len(hb),pin(hb)["sha256"])==BODY_PIN,"whole fixed original VM and exact candidate body")
 spec=importlib.util.spec_from_file_location("original_scalar_VM",a.vm);V=importlib.util.module_from_spec(spec);spec.loader.exec_module(V)
 body=hb.decode();name="adam_lowp_half_result_v6";parsed=V.parse(body);need(parsed["name"]==name and len(parsed["params"])==6,"exact private six-argument body")
 need(not any(i[0]=="op" and (i[2]=="call"or i[2].startswith("buffer."))for b in parsed["blocks"].values()for i in b["code"]),"scalar selector has no callee or memory access")
 cases=[]
 def case(label,values,expected):cases.append(dict(label=label,arguments=values,expected=expected))
 finite=0x3f800000;canonical=0x7fc00000;other=0xffc06000
 for sign in (0,1):
  for payload in range(1,1024):
   half=(sign<<15)|0x7c00|payload
   wide=(sign<<31)|0x7f800000|(payload<<13)|0x400000
   case("all_half_NaN_first",[canonical,wide,finite,finite,1,5],wide)
   case("all_half_NaN_second",[canonical,finite,wide,finite,2,5],wide)
   case("all_half_NaN_third",[canonical,finite,finite,wide,3,5],wide)
   case("first_priority",[canonical,wide,other,other,3,5],wide)
   case("arity1_ignores_other_operands",[finite,finite,wide,wide,1,5],finite)
   case("BF16_original_result",[canonical,wide,other,other,3,6],canonical)
 for result in(0,0x80000000,1,0x7f7fffff,0x00800000,0x7f800000,0xff800000,finite):
  for arity in(1,2,3):
   case("all_non_NaN_original_results",[result,finite,finite,finite,arity,5],result)
   case("invalid_without_NaN_operand",[canonical,finite,finite,finite,arity,5],0xffc00000)
   case("BF16_non_NaN_original_result",[result,other,canonical,other,arity,6],result)
 for value in(0x7f800001,0xff800001,0x7fbfffff,0xffbfffff):
  for arity in(1,2,3):case("quiet_signaling_F32_operand",[canonical,value,finite,finite,arity,5],value|0x400000)
 vm=V.VM({name:body});observed=[]
 for i,c in enumerate(cases):
  actual=vm.run(name,c["arguments"]);need(actual==c["expected"],"exact scalar boundary case "+str(i));observed.append(dict(index=i,**c,actual=actual))
 need(not vm.stores and all(k==name for k in vm.calls),"no Owner/store/hidden callee during scalar check")
 changes=[
 ("wrong_dtype", 'const() {"value":5}', 'const() {"value":6}'),
 ("lost_quiet_bit",'const() {"value":4194304}','const() {"value":0}'),
 ("lost_sign",'const() {"value":4294967295}','const() {"value":2147483647}'),
 ("wrong_invalid_sign",'const() {"value":4290772992}','const() {"value":2143289344}'),
 ("skip_second",'const() {"value":2}','const() {"value":4}'),
 ("skip_third",'const() {"value":3}','const() {"value":4}'),
 ("change_first_NaN_boundary",'compare.gt(first_mag,first_inf)','compare.lt(first_mag,first_inf)'),
 ]
 refusal=[]
 probes=[0,1,2,3,4,5,6*1023,6*1023+1,6*1023+2,6*2046+1]+list(range(len(cases)-12,len(cases)))
 for label,old,new in changes:
  need(body.count(old)==1,"unique pure-source mutant "+label);mutant=body.replace(old,new,1);mv=V.VM({name:mutant});failed=None
  for index in probes:
   c=cases[index];got=mv.run(name,c["arguments"])
   if got!=c["expected"]:failed=dict(index=index,arguments=c["arguments"],actual=got,expected=c["expected"]);break
  need(failed is not None,"pure source mutation must be rejected "+label);refusal.append(dict(label=label,old=old,new=new,mutant=pin(mutant.encode()),first_difference=failed))
 need(a.vm.read_bytes()==vb and a.body.read_bytes()==hb,"complete fixed source after equal")
 rows=enc(observed);put(a.output/"COMPLETE_SCALAR_OBSERVATIONS.json",rows)
 report=dict(schema="heptatorch.adam-lowprecision.private-half-result.original-VM.v6",status="PASS_PURE_SCALAR_ORIGINAL_VM_BOUNDARIES",cases=len(cases),NaN_half_encodings=2046,source_mutations=len(refusal),source_mutation_refusals=refusal,VM_steps=vm.steps,VM=pin(vb),body=pin(hb),complete_observations=pin(rows),native_executed=False,Torch_executed=False,Owner_or_wire_used=False,arithmetic_hardware_semantics_proven=False,qualification="private scalar rule only; whole new native cohorts remain required",CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=10,alarm=15,outer=20,AS=268435456,nice=19))
 need(report["CPU_seconds"]<=10 and report["wall_seconds"]<=15,"original scalar actual resource gate");put(a.output/"REPORT.json",enc(report));print(json.dumps({k:report[k]for k in("status","cases","source_mutations","VM_steps","CPU_seconds","wall_seconds")}),flush=True)
if __name__=="__main__":main()
