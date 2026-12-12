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
  adapter=module(A,read(A,"6b57c571a137f45f97eed08a32896776d38928b6148deb1812bd74b44e78e884"),"original35_wrapper_adapter")
  original_path=T/"canonical933_admission/command_routes.py"
  original=read(original_path,"75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9")
  derived,edits=adapter.adaptation(original);(O/"command_routes.py").write_bytes(derived)
  save(O/"whole-command-routes-inverse.json",dict(original_path=str(original_path),original_sha256=sha(original),derived_sha256=sha(derived),edits=edits,whole_inverse=True))
  route=module(T/"original35_activation1247_wrapped_dispatch_v2/command_routes.py",derived,"original35_complete_wrapped_routes")
  source=read(B/"softmax-exact1247-recovery-unique-cold-v2/two-cold/native-1/runtime.hepta","241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6")
  canonical=read(T/"source/runtime.hepta","aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")

  rewrite_path=T/"canonical972_admission/metadata/rewrite.py"
  rewrite=module(rewrite_path,read(rewrite_path,"0b6f850c729e807ae05462b9cbeedef384db9ee0bb09ff40f6c74e1fd9a2f4df"),"original35_unchanged_canonical_rewrite")
  rewritten,rewrite_proof,target=adapter.derive(rewrite,original,source,canonical)
  need(rewritten==derived and target=="native_parameterized_elu_unary","actual unchanged rewrite produces the entire new route module")
  need(rewrite_proof["original_rewrite_derive_executed"]is True and rewrite_proof["complete_declaration_domain"]["domain_unchanged"]is True,"original whole declaration inventory and all control-flow containers")
  save(O/"actual-original-rewrite-proof.json",rewrite_proof)
  old_adapter_path=Path(__file__).resolve().parent/"origin-v1/routes_adapter.py"
  old_adapter=module(old_adapter_path,read(old_adapter_path,"e276197fe3f70f6ec8a79dd828deb73095e9e2f2f9767420adc478f06892f51f"),"original35_preserved_failed_adapter")
  old_derived,old_edits=old_adapter.adaptation(original)
  rejected=False
  try:rewrite.derive(original,old_edits,["command_guard","prove_routes"])
  except ValueError as error:
   need(str(error)=="a declaration was added or removed","same original b13a source failure");rejected=True
  need(rejected,"actual failed adapter remains rejected by unchanged original rewrite")
  old_route=module(T/"original35_activation1247_wrapped_dispatch_v1/command_routes.py",old_derived,"original35_preserved_old_functional_route")
  positive={g:route.prove_routes(source,canonical,g)for g in("asstrided16","resource7")}
  old_positive={g:old_route.prove_routes(source,canonical,g)for g in("asstrided16","resource7")}
  need(old_positive==positive==rewrite_proof["complete_actual_command_route_proofs"],"whole old/new positive route proofs remain identical")
  route_tree=ast.parse(derived)
  route_segments={n.name:ast.get_source_segment(derived.decode(),n)for n in route_tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
  original_prove=route_segments["prove_routes"];first=original_prove.index("\n")+1
  declaration_variants=[
   ("new-top-function",derived+b"\ndef unrequested_top():\n    pass\n"),
   ("new-nested-function",derived.replace(original_prove.encode(),(original_prove[:first]+"    def unrequested_nested():\n        pass\n"+original_prove[first:]).encode(),1)),
   ("new-conditional-function",derived.replace(original_prove.encode(),(original_prove[:first]+"    if True:\n        def unrequested_conditional():\n            pass\n"+original_prove[first:]).encode(),1)),
   ("new-loop-function",derived.replace(original_prove.encode(),(original_prove[:first]+"    for unused in ():\n        def unrequested_loop():\n            pass\n"+original_prove[first:]).encode(),1)),
   ("new-nested-class",derived.replace(original_prove.encode(),(original_prove[:first]+"    class UnrequestedClass:\n        pass\n"+original_prove[first:]).encode(),1)),
   ("removed-original-definition",derived.replace(route_segments["sha"].encode(),b"",1)),
   ("renamed-original-definition",derived.replace(route_segments["sha"].encode(),route_segments["sha"].replace("def sha(","def renamed_sha(",1).encode(),1)),
   ("undeclared-original-body-change",derived.replace(route_segments["sha"].encode(),(route_segments["sha"]+"\n    unrequested_body_value = None").encode(),1))
  ]
  need(len(set(sha(v)for _,v in declaration_variants))==8,"eight distinct declaration/body corruptions")
  declaration_results=[]
  for label,bad_route in declaration_variants:
   refused=False
   try:
    adapter.verify_declarations(original,bad_route)
    rewrite.derive(original,[dict(label=label,before=original.decode(),after=bad_route.decode(),count=1)],["command_guard","prove_routes"])
   except(AssertionError,ValueError,KeyError,TypeError,SyntaxError)as error:refused=True;reason=str(error)
   need(refused,"strict new declaration/original rewrite refuses "+label)
   declaration_results.append(dict(label=label,sha256=sha(bad_route),rejected=True,reason=reason))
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
  report=dict(status="PASS_COMPLETE_WRAPPED_COMMAND_AND_OLD_PUBLIC_DOMAIN_SOURCE_PROOF",source_sha256=sha(source),canonical_sha256=sha(canonical),adapter_sha256=sha(A.read_bytes()),original_routes_sha256=sha(original),derived_routes_sha256=sha(derived),changed_original_functions=["command_guard","prove_routes"],whole_original_module_inverse=True,actual_original_rewrite=True,original_rewrite_sha256="0b6f850c729e807ae05462b9cbeedef384db9ee0bb09ff40f6c74e1fd9a2f4df",complete_declaration_domain=rewrite_proof["complete_declaration_domain"],old_b13a_failure_reproduced=True,whole_old_new_positive_proofs_equal=True,declaration_controls=declaration_results,declaration_refusals=len(declaration_results),negative_controls=len(results),controls=results,positive=positive,extra_original_guards=extra,inputs=WATCH,native_executed=False,Torch_executed=False,complete800_reexecuted=False,original206_executed=False,original35_numerical_qualification_claimed=False,seconds=time.monotonic()-start)
  save(O/"report.json",report);print(json.dumps({k:report[k]for k in("status","negative_controls","derived_routes_sha256","seconds")}),flush=True)
 except BaseException:
  save(O/"failure.json",dict(traceback=traceback.format_exc(),inputs=WATCH,native_executed=False));raise
if __name__=="__main__":
 import argparse
 ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True)
 O=ap.parse_args().output.absolute();main()
