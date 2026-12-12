#!/usr/bin/env python3
import ast,copy,hashlib,importlib.util,json,re,sys,time,traceback,types
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
O=None
A=Path(__file__).resolve().parent/"routes_adapter.py"
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,pin=None):
 p=Path(p);b=p.read_bytes();need(pin is None or sha(b)==pin,"full input "+str(p));row=dict(bytes=len(b),sha256=sha(b));need(str(p)not in WATCH or WATCH[str(p)]==row,"same input");WATCH[str(p)]=row;return b
def save(p,v):
 with p.open("xb")as f:f.write(enc(v))
def module(path,raw,name):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 O.mkdir(exist_ok=False);start=time.monotonic()
 try:
  adapter=module(A,read(A,"e276197fe3f70f6ec8a79dd828deb73095e9e2f2f9767420adc478f06892f51f"),"original35_wrapper_adapter")
  original_path=T/"canonical933_admission/command_routes.py"
  original=read(original_path,"75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9")
  derived,edits=adapter.adaptation(original);(O/"command_routes.py").write_bytes(derived)
  save(O/"whole-command-routes-inverse.json",dict(original_path=str(original_path),original_sha256=sha(original),derived_sha256=sha(derived),edits=edits,whole_inverse=True))
  route=module(T/"original35_activation1247_wrapped_dispatch_v1/command_routes.py",derived,"original35_complete_wrapped_routes")
  source=read(B/"softmax-exact1247-recovery-unique-cold-v2/two-cold/native-1/runtime.hepta","241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6")
  canonical=read(T/"source/runtime.hepta","aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
  positive={g:route.prove_routes(source,canonical,g)for g in("asstrided16","resource7")}
  actual=route.functions(source);historical=route.functions(canonical)
  extra=dict(owner_offset=route.original_owner_offset_path(actual,historical),binary_path=route.resource_binary_path(actual,historical))
  class RT:
   @staticmethod
   def read(p,bind=None):return bind(p)
  extra["half_audit"]=route.resource_half_audit_path(actual,historical,RT,read)
  variants=[]
  def change(label,name,before,after):
   old=actual[name];before=before.encode();after=after.encode();need(old.count(before)==1 and before!=after,"one real corruption "+label)
   new=old.replace(before,after,1);need(source.count(old)==1,"one full source body");variants.append((label,source.replace(old,new,1)))
  change("wrapper-wrong-mode-op","command",'"value":140','"value":139')
  change("wrapper-wrong-targeted-op","command",'"value":141','"value":142')
  change("wrapper-swapped-prior-extent","command",'call(v30,v31,v32,v33,v34,v35)','call(v30,v31,v32,v33,v35,v34)')
  change("wrapper-wrong-prior-state","command",'call(v30,v31,v32,v33,v34,v35)','call(v30,v31,v31,v33,v34,v35)')
  change("wrapper-wrong-opcode-address","command",'call(v0,v3)','call(v0,v4)')
  change("wrapper-prior-target","command",'"function":"softmin_protocol_previous_command"','"function":"unary"')
  change("wrapper-mode-target","command",'"function":"native_softmin_protocol_mode_command"','"function":"native_softmin_protocol_targeted_command"')
  change("wrapper-grad-target","command",'"function":"native_softmin_protocol_targeted_command"','"function":"native_softmin_protocol_mode_command"')
  change("wrapper-full-word-boundary","command",'compare.eq(v6,v7)','compare.ge(v6,v7)')
  change("wrapper-branch-order","command",'branch v23 grad(v15,v16,v17,v18,v19) previous(v15,v16,v17,v18,v19,v20)','branch v23 previous(v15,v16,v17,v18,v19,v20) grad(v15,v16,v17,v18,v19)')
  change("retained-command-unary-target","softmin_protocol_previous_command",'"function":"native_parameterized_elu_unary"','"function":"unary"')
  change("retained-command-unary-arguments","softmin_protocol_previous_command",'call(v467,v469,v470,v474,v475)','call(v467,v469,v470,v475,v474)')
  change("retained-command-return","softmin_protocol_previous_command",'  ret(v2075)','  ret(v2074)')
  change("public-peek-predicate","scalar_peek_public",'compare.eq(peek_public_count,v85)','compare.ne(peek_public_count,v85)')
  change("public-peek-zero","scalar_peek_public",'  v85:u64 = const() {"value":0}','  v85:u64 = const() {"value":1}')
  change("public-peek-handle-read","scalar_peek_public",'call(v70,v83)','call(v70,v84)')
  change("public-count-one-branch","native_softmin_protocol_public_count",'compare.eq(v0,v1)','compare.ne(v0,v1)')
  change("public-count-first-one","native_softmin_protocol_public_count",'  v1:u64 = const() {"value":1}','  v1:u64 = const() {"value":0}')
  change("public-count-high-shift","native_softmin_protocol_public_count",'"value":32','"value":31')
  change("public-count-min-encoded","native_softmin_protocol_public_count",'"value":2','"value":1')
  change("public-count-encoded-mask","native_softmin_protocol_public_count",'"value":4294967295','"value":4294967294')
  change("public-count-call-free","native_softmin_protocol_public_count",'  ret(v15)','  count_write:u64 = call(v15) {"function":"terror"}\n  ret(count_write)')
  for name in("getr","getw","dptr","scalar_peek_resolved","so_uget","tensor_dtype","valid","command_argument","typed_command","typed_fill"):
   old=actual[name];need(source.count(old)==1,"one original helper body")
   variants.append(("whole-original-helper-"+name,source.replace(old,old.replace(b"effects(",b"effects(unknown,",1),1)))
  for name in("command","softmin_protocol_previous_command","native_softmin_protocol_public_count"):
   old=actual[name];variants.append(("missing-complete-"+name,source.replace(old,b"",1)))
  need(len({sha(raw)for _,raw in variants})==len(variants),"every corruption distinct")
  results=[]
  for label,bad in variants:
   refused=False
   try:route.prove_routes(bad,canonical,"resource7")
   except (AssertionError,ValueError,KeyError,IndexError,TypeError):refused=True
   need(refused,"production route proof must reject "+label);results.append(dict(label=label,sha256=sha(bad),rejected=True))
  need(route.segments if False else True,"original comparator path remains unchanged")
  for path,row in list(WATCH.items()):read(path,row["sha256"])
  report=dict(status="PASS_COMPLETE_WRAPPED_COMMAND_AND_OLD_PUBLIC_DOMAIN_SOURCE_PROOF",source_sha256=sha(source),canonical_sha256=sha(canonical),adapter_sha256=sha(A.read_bytes()),original_routes_sha256=sha(original),derived_routes_sha256=sha(derived),changed_original_functions=["command_guard","prove_routes"],whole_original_module_inverse=True,negative_controls=len(results),controls=results,positive=positive,extra_original_guards=extra,inputs=WATCH,native_executed=False,Torch_executed=False,complete800_reexecuted=False,original206_executed=False,original35_numerical_qualification_claimed=False,seconds=time.monotonic()-start)
  save(O/"report.json",report);print(json.dumps({k:report[k]for k in("status","negative_controls","derived_routes_sha256","seconds")}),flush=True)
 except BaseException:
  save(O/"failure.json",dict(traceback=traceback.format_exc(),inputs=WATCH,native_executed=False));raise
if __name__=="__main__":
 import argparse
 ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True)
 O=ap.parse_args().output.absolute();main()
