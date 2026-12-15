"""Exact current2019 unary paths for the complete original shared cohort.

This proves source relationships and read-only dispatch for the declared typed
operations. Two loop-extent changes are explicit and require the fresh complete
native gates; no historical image PASS or universal behavior claim is imported.
"""
import hashlib,importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
BASELINE="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
BASE_PIN="e1b55e4bf3d2e134b5cd57c18076e82e8eb880cf4974729edc6a8d4db5a2d14b"
SUM="650cd15ff37432c8ee317e89a5bcda22b9e3073fdbf1794a352833e76345da35"
ROUTER="75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9"
def need(ok,label):
 if not ok:raise ValueError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(path,pin,name,bind):
 raw=bind(path,pin);spec=importlib.util.spec_from_file_location(name,path)
 module=importlib.util.module_from_spec(spec)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
 need(bind(path,pin)==raw,"loaded source remains unchanged")
 return module
def restore(source,bind):
 bind(Path(__file__).resolve())
 base=load(ROOT/"tests/common2019_dtype_fixture_adapter_v1/source_binding.py",BASE_PIN,"unary_shared_whole_current_proof",bind)
 baseline,whole=base.restore(source,bind)
 need(sha(source)==SOURCE and sha(baseline)==BASELINE,"complete current and historical image source pins")
 m=load(ROOT/"tests/common2019_sum_f32_v1/source_binding.py",SUM,"unary_complete_source_parser",bind)
 hpath=ROOT/"tests/common2019_same_f64_5088_v1/command_routes.py"
 h=load(hpath,ROUTER,"unary_readonly_route_parser",bind)
 original_parser=bind(hpath,ROUTER)
 marker=b"            elif op == 'int.add.wrap':\n"
 addition=b"""            elif op == 'bit.and':
                need(len(operands) == 2 and not extra and all(type(v) is int and 0 <= v <= U64_MAX for v in operands), 'read-only exact u64 bit mask')
                value = operands[0] & operands[1]
"""
 need(original_parser.count(marker)==1,"one exact read-only parser extension location")
 parser=original_parser.replace(marker,addition+marker,1)
 need(parser.count(addition)==1 and parser.replace(addition,b"",1)==original_parser,
      "whole parser inverse exact; only exact unsigned64 bit mask is added")
 exec(compile(parser,str(hpath),"exec",dont_inherit=True,optimize=0),h.__dict__)
 need(bind(hpath,ROUTER)==original_parser,"the frozen original route parser is not modified")
 _,a=m.functions(source,2019);_,b=m.functions(baseline,800)
 kernels={}
 after=b'  inner7:u64 = call(s7,y7,x7,y7,zero7) {"function":"half_mul_inner_extent"}\n'
 before=b'  inner7:u64 = call(s7,y7,x7,x7,zero7) {"function":"half_mul_inner_extent"}\n'
 for name,old_count,new_count in(("half_neg_tensor",45,46),("typed_relu_tensor",45,46),("wide_neg_tensor",43,44)):
  old,oe=base.closure(b,name,m);new,ne=base.closure(a,name,m)
  expected={"valid"} if name=="wide_neg_tensor"else {"valid",name}
  need(len(old)==old_count and len(new)==new_count and oe==ne==set()
       and old<=new and new-set(b)=={"rankn_previous_valid"}
       and {n for n in new&set(b)if a[n]!=b[n]}==expected,
       "complete original/current unary dependency closure: "+name)
  need(all(a[n]==b[n]for n in old-expected),"every unchanged original unary helper body")
  if name!="wide_neg_tensor":
   need(a[name].count(after)==1 and b[name].count(before)==1
        and a[name].replace(after,before,1)==b[name],
        "entire unary kernel differs only in declared loop-extent operand: "+name)
  else:need(a[name]==b[name],"whole original wide-negation kernel retained")
  kernels[name]=dict(original_dependencies=old_count,current_dependencies=new_count,
   unchanged_bodies={n:sha(a[n])for n in sorted(old-expected)},
   changed=sorted(expected),added=["rankn_previous_valid"],original_sha256=sha(b[name]),current_sha256=sha(a[name]),
   whole_kernel_inverse_exact=True,
   loop_extent_second_input_is_current_output=(name!="wide_neg_tensor"),
   changed_extent_not_assumed_universally_equivalent=True)
 for name in("half_neg_value","typed_relu_value"):
  need(a[name]==b[name],"complete original numeric bit transform")
 target="half_sign_previous_unary"
 _,new=h.blocks(a[target]);_,old=h.blocks(b["unary"])
 need(set(old)<=set(new),"all original unary blocks retained")
 changed_edge=(b"  branch failed failure() hr_select(s,operation,input)\n",
               b"  branch failed failure() route(s,operation,input)\n")
 for label in old:
  body=new[label]["raw"]
  if label=="start":
   need(body.count(changed_edge[0])==1,"one exact unary added-prefix edge")
   body=body.replace(*changed_edge,1)
  need(body==old[label]["raw"],"entire original unary block: "+label)
 restored=a[target]
 for label in set(new)-set(old):
  need(restored.count(new[label]["raw"])==1,"one whole new unary block")
  restored=restored.replace(new[label]["raw"],b"",1)
 restored=restored.replace(*changed_edge,1)
 need(m.rename(restored,target,"unary")==b["unary"],"complete retained old unary source inverse")
 routes=[]
 for operation in(5,6):
  for dtype in(2,4,5,6):
   request=("request",);state=("state",);record=("record",);node=("node",)
   args=(request,state,record,operation,node);name="native_parameterized_elu_unary";parameter=[]
   while name!="unary":
    need(name in a and name not in [r["name"]for r in parameter]and len(parameter)<64,"finite parameterized route")
    callee,operands,path=h.trace(a[name],args,lambda t,x:(False,None))
    need(operands==(args if callee!="unary"else(state,operation,node)),"every original parameter is preserved")
    parameter.append(dict(name=name,sha256=sha(a[name]),target=callee,path=path));name=callee;args=operands
   need(len(parameter)==14,"all14 actual parameterized wrappers")
   args=(state,operation,node);calls=[]
   def readonly(callee,operands):
    if callee=="valid":
     need(operands==(state,node),"unchanged original validity read");return True,1
    if callee=="tensor_dtype":
     need(operands==(state,node),"unchanged original dtype read");return True,dtype
    return False,None
   terminal="typed_relu_tensor"if operation==5 else("wide_neg_tensor"if dtype in(2,4)else"half_neg_tensor")
   while name!=terminal:
    need(name in a and name not in [r["name"]for r in calls]and len(calls)<64,"finite current unary route")
    callee,operands,path=h.trace(a[name],args,readonly)
    need(operands==args,"all three original unary arguments unchanged")
    calls.append(dict(name=name,sha256=sha(a[name]),target=callee,path=path));name=callee
   need(target in[r["name"]for r in calls]and len(calls)in(22,23),"complete current unary prefix includes retained original blocks")
   prior=[];name="unary"
   while name!=terminal:
    need(name in b and name not in[r["name"]for r in prior]and len(prior)<8,"finite original unary route")
    callee,operands,path=h.trace(b[name],args,readonly)
    need(operands==args,"original unary arguments")
    prior.append(dict(name=name,sha256=sha(b[name]),target=callee,path=path));name=callee
   routes.append(dict(operation=operation,dtype=dtype,parameterized=parameter,current_unary=calls,
                      original_unary=prior,terminal=terminal,terminal_arguments_exact=True))
 # The shared proof's math domain excludes opcode3. Bind the actual full unary
 # command block separately; its one added parameterized callee is expanded by
 # the fourteen real source routes above, without changing the old block.
 retained=m.rename(a["softmin_protocol_previous_command"],"softmin_protocol_previous_command","command")
 _,current_command=h.blocks(retained);_,old_command=h.blocks(b["command"])
 command_after=b'  v494:u64 = call(v467,v469,v470,v474,v475) {"function":"native_parameterized_elu_unary"}\n'
 command_before=b'  v494:u64 = call(v469,v474,v475) {"function":"unary"}\n'
 raw=current_command["b27"]["raw"]
 need(raw.count(command_after)==1 and raw.replace(command_after,command_before,1)==old_command["b27"]["raw"],
      "entire original unary packet block; explicit request/state/record/op/input gateway")
 return baseline,dict(schema="heptatorch.half-unary.current2019.complete-source-relation.v1",
  complete_shared_source_relation=whole,source_sha256=SOURCE,historical_source_sha256=BASELINE,
  kernel_closures=kernels,unchanged_numeric_words={n:sha(a[n])for n in("half_neg_value","typed_relu_value")},
  retained_original_unary=dict(function=target,sha256=sha(a[target]),original_sha256=sha(b["unary"]),
   original_blocks=sorted(old),new_blocks=sorted(set(new)-set(old)),whole_inverse_exact=True),
  current_typed_routes=routes,all8_real_main_operation_dtype_routes_checked=True,
  original_unary_command_block_whole_inverse_exact=True,actual_unary_command_sha256=sha(raw),
  all47_current_opcode3_prefixes=whole["actual_opcode3_prefix"],
  readonly_parser=dict(original_sha256=ROUTER,adapted_sha256=sha(parser),whole_inverse_exact=True,
   only_added_operation="bit.and",operation_requires_two_known_u64s=True,frozen_parser_modified=False),
  required_main_unary_dtypes=[2,4,5,6],required_main_unary_operations=[5,6],
  no_claim_of_F32_unary_numeric_kernel_equivalence=True,
  all_other_original_controls_and_allocation_transactions_require_actual_execution=True,
  both_extent_operand_changes_require_complete_fresh_native_numerics=True,
  historical_source_is_inverse_input_only=True,historical_PASS_transferred=False,
  source_proof_is_not_universal_behavior_equivalence=True,native_executed=False)
