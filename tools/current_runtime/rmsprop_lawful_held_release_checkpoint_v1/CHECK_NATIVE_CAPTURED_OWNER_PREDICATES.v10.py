#!/usr/bin/env python3
"""Read-only original-VM predicate diagnosis on the actual pre-error internal Owner."""
import argparse,hashlib,importlib.util,json,os,re,resource,signal,struct,sys,time,traceback,types,zlib
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/source/rmsprop-release-v1")
BASIS=ROOT/"CHECK_NATIVE_CAPTURED_OWNER_RELEASE.v9.py"
BASIS_PIN={"bytes":10660,"sha256":"654784b8a7c39aeb77e37a558eb7ae9652f277eb8c5711d15c4d59cf7af3b1ff"}
REPORT_PIN={"bytes":158767,"sha256":"eeb6bc197e88d9abd7496d9498571e4d8f9f99dd5c4644dbab894e73a0b89726"}
def need(v,m):
 if not v:raise AssertionError(m)
def main():
 a=argparse.ArgumentParser();a.add_argument("--output",type=Path,required=True);args=a.parse_args();args.output.mkdir(parents=True,exist_ok=False)
 need(resource.getrlimit(resource.RLIMIT_CPU)==(90,90)and resource.getrlimit(resource.RLIMIT_AS)==(2147483648,2147483648)and os.getpriority(os.PRIO_PROCESS,0)==19,"original90/120/2GiB nice19")
 signal.alarm(120);start,cpu=time.monotonic(),time.process_time()
 raw=BASIS.read_bytes();need(len(raw)==BASIS_PIN["bytes"]and hashlib.sha256(raw).hexdigest()==BASIS_PIN["sha256"],"whole fixed v9 observation controller")
 C=types.ModuleType("original_v9_helpers");C.__file__=str(BASIS);exec(compile(raw,str(BASIS),"exec",dont_inherit=True,optimize=0),C.__dict__)
 r=dict(schema="heptatorch.rmsprop.actual-preerror-node11-predicates.v10",status="FAIL",native_executed=False,Torch_executed=False,original_VM_unchanged=True,host_callee_cuts=False,actual_owner_modified=False,external_Owner_qualification=False,input_bindings_before=[],files=[],predicate_results=[],descriptor_rows=[],full_SOURCE_admission=None,aggregate_cgroup_qualification=False)
 try:
  rb,row=C.read(ROOT/"diagnostic-v9/REPORT.json",(REPORT_PIN["bytes"],REPORT_PIN["sha256"]));r["input_bindings_before"].append(row);prior=json.loads(rb)
  need(prior["status"]=="PASS_SOURCE_RELEASE_ERROR_AND_ORIGINAL_OWNER_ERROR_ENCODER"and prior["whole_native_error_response_equal"]is True,"actual complete v9 original entry/error-encoder result")
  e=prior["terror_events"][0];need(e["error"]==9 and e["active_tensor_row_release_node"]==11 and e["state_error_before"]==0,"exact first failure boundary")
  w=e["actual_internal_owner_before_error"];packed,row=C.read(ROOT/"diagnostic-v9"/w["path"],(w["bytes"],w["sha256"]));r["input_bindings_before"].append(row)
  d=zlib.decompressobj(31);body=d.decompress(packed,436881)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and C.pin(body)==w["decoded"],"whole original internally generated Owner gzip")
  r["actual_preerror_owner"]=w;r["observed_failure_boundary"]=e;r["files"].append(C.put(args.output,"ACTUAL_INTERNAL_OWNER.gz",packed))
  runtime,row=C.read(C.RUNTIME,C.PINS[C.RUNTIME]);r["input_bindings_before"].append(row)
  vm_raw,row=C.read(C.VM,C.PINS[C.VM]);r["input_bindings_before"].append(row)
  texts={m[1].decode():m[0].decode()for m in re.finditer(rb"^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n",runtime,re.M)};need(len(texts)==4543,"whole original4543")
  V=types.ModuleType("original_VM");V.__file__=str(C.VM);exec(compile(vm_raw,str(C.VM),"exec",dont_inherit=True,optimize=0),V.__dict__);sys.addaudithook(C.forbid)
  r["files"].append(C.put(args.output,"ORIGINAL_SOURCE_VM.py",vm_raw));r["files"].append(C.put(args.output,"ORIGINAL_V9_OBSERVER.py",raw))
  parsed_names=set()
  def run_pred(name,node):
   state=bytearray(body);m=V.VM(texts,maximum_steps=20000000);v=m.run(name,[state,node]);after=bytes(state)
   trace=dict(steps=m.steps,calls=dict(m.calls),blocks=[[f,b,n]for(f,b),n in sorted(m.blocks.items())],returns=m.returns,stores=m.stores)
   rec=dict(function=name,node=node,value=v,state_unchanged=after==body,state_error_after=struct.unpack_from("<Q",state)[0],steps=m.steps,body=C.pin(texts[name].encode()))
   rec["complete_trace"]=C.save(args.output,"predicates/"+name+".trace",C.enc(trace));r["files"].append(rec["complete_trace"])
   if after!=body:rec["actual_state_after"]=C.save(args.output,"predicates/"+name+".owner-after",after);r["files"].append(rec["actual_state_after"])
   for n,x in m.parsed.items():need(x==V.parse(texts[n]),"actual original parser");parsed_names.add(n)
   r["predicate_results"].append(rec);return v
  names=["ranknmmad3128_gc_selected","ranknmmad3128_any","owned_rankn_adam_basic","owned_rankn_adam_plain","owned_rankn_adam_any","ranknf64suffix_held","r41_selfmul_valid","stridedchain2414_incoming_valid","ranknmmad3128_plain","ranknmmad3128_held_plain_input","owned_rankn_adam_counts"]
  for n in names:
   if n=="owned_rankn_adam_counts":
    st=bytearray(body);vm=V.VM(texts,maximum_steps=20000000);p=vm.run("dptr",[st,11]);run_pred(n,p)
   else:run_pred(n,11)
  state=bytearray(body);m=V.VM(texts,maximum_steps=20000000);end=m.run("getw",[state,8]);need(0<end<=4096,"bounded actual descriptor population")
  for node in range(1,end):
   p=m.run("dptr",[state,node]);offsets=range(0,672,8)if node==11 else(0,24,32,40,48,56,64,72,80,88,192,200,208,224,240,280,288,296,304,312,320,328,360,384,392,400,576)
   vals={str(o):m.run("getw",[state,(p+o)&((1<<64)-1)])for o in offsets}
   r["descriptor_rows"].append(dict(node=node,logical_pointer=p,fields=vals))
  need(bytes(state)==body,"all original descriptor reads unchanged")
  r["files"].append(C.save(args.output,"COMPLETE_DESCRIPTOR_READ_TRACE",C.enc(dict(steps=m.steps,calls=dict(m.calls),blocks=[[f,b,n]for(f,b),n in sorted(m.blocks.items())],returns=m.returns,stores=m.stores))))
  parsed_names.update(m.parsed)
  r["files"].append(C.put(args.output,"COMPLETE_EXECUTED_SOURCE_BODIES.hepta","".join(texts[n]for n in sorted(parsed_names)).encode()))
  r["all_original_parsed_body_pins"]=[dict(function=n,body=C.pin(texts[n].encode()),parsed=C.pin(C.enc(V.parse(texts[n]))))for n in sorted(parsed_names)]
  r["status"]="PASS_ACTUAL_LEGAL_NODE11_ORIGINAL_PREDICATE_DIAGNOSIS"
 except BaseException as e:r["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  r["input_bindings_after"]=[]
  for old in r["input_bindings_before"]:
   _,new=C.read(Path(old["path"]),(old["content"]["bytes"],old["content"]["sha256"]));need(old==new,"all original inputs stable");r["input_bindings_after"].append(new)
  r["CPU_seconds"]=time.process_time()-cpu;r["wall_seconds"]=time.monotonic()-start;signal.alarm(0)
  if r["CPU_seconds"]>90 or r["wall_seconds"]>120:r["status"]="FAIL_ACTUAL_RESOURCE_BOUND"
  pin=C.put(args.output,"REPORT.json",C.enc(r));print(json.dumps(dict(status=r["status"],report=pin,CPU_seconds=r["CPU_seconds"],wall_seconds=r["wall_seconds"],predicates=[{k:x[k]for k in("function","node","value","state_unchanged")}for x in r["predicate_results"]],failure=r.get("failure")),sort_keys=True),flush=True)
 return int(not r["status"].startswith("PASS_"))
if __name__=="__main__":raise SystemExit(main())
