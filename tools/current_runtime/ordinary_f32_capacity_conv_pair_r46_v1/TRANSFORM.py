"""Whole-body sharing of two explicitly F32-gated Conv entry bodies.
The original ABI, the original validation prefixes, and both complete variants
of tensor creation / forward execution are retained. No generic validator is changed.
"""
import copy,hashlib,json,re
from collections import OrderedDict
CORE="conv2d_tracking_core_r46_v1"
FIRST="conv_first_geometry"
HELPER="capacity_f32_conv2d_forward_body_r46_v1"
EXPECTED_CORE={"bytes":17842,"sha256":"4391f11227332b0d2f029758ba11d6dc561aa83260d254fc9e1e50f8934fcfb4"}
EXPECTED_FIRST={"bytes":19992,"sha256":"b53a0509ba41f9c81faf034fe36f87f0c957c44b19e5d1f756bb6d577e59d109"}
EXPECTED_FIRST_CFG={"bytes":16959,"sha256":"56089c5208394689ecbd95352616de9b27453a2cf0612592982e48fe51d71037"}
PREFIX=("b0","b1","b2","b3")
DIFFERENT=("b40","b44","b48")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def block_text(b):return b["header"]+"".join(b["lines"])
def params_text(params):return ",".join(n+":"+t for n,t in params)
def whole_text(head,blocks):return (head+"".join(block_text(b)for b in blocks.values())+"end\n").encode()
def all_names(block):
 out=[n for n,t in block["params"]]
 for line in block["lines"][:-1]:
  m=re.match(r"  (\w+):\w+ =",line);assert m
  out.append(m[1])
 return out
def renamed_op(line,mapping,cfg):
 n,t,op,args,ann=cfg.operation(line)
 rendered="  "+mapping.get(n,n)+":"+t+" = "+op+"("+",".join(mapping.get(a,a)for a in args)+")"+(" "+ann if ann is not None else"")+"\n"
 if not mapping:assert rendered==line
 return rendered
def transport_tree(tree,mode,mapping):
 if "return"in tree:return {"return":mapping.get(tree["return"],tree["return"])}
 if "edge"in tree:return {"edge":tree["edge"],"args":[mapping.get(a,a)for a in tree["args"]]+[mode]}
 return {"condition":mapping.get(tree["condition"],tree["condition"]),"true":transport_tree(tree["true"],mode,mapping),"false":transport_tree(tree["false"],mode,mapping)}
def detransport_tree(tree,mode,inverse):
 if "return"in tree:return {"return":inverse.get(tree["return"],tree["return"])}
 if "edge"in tree:
  assert tree["args"]and tree["args"][-1]==mode
  return {"edge":tree["edge"],"args":[inverse.get(a,a)for a in tree["args"][:-1]]}
 return {"condition":inverse.get(tree["condition"],tree["condition"]),"true":detransport_tree(tree["true"],mode,inverse),"false":detransport_tree(tree["false"],mode,inverse)}

def transport(block,label,mode,mapping,cfg):
 params=[(mapping.get(n,n),t)for n,t in block["params"]]+[(mode,"u64")]
 lines=[renamed_op(l,mapping,cfg)for l in block["lines"][:-1]]
 lines.append(cfg.terminator(transport_tree(cfg.term(block["lines"][-1]),mode,mapping)))
 return dict(header="block "+label+"("+params_text(params)+")\n",params=params,lines=lines)
def detransport(block,original_label,mode,mapping,cfg):
 assert block["params"][-1]==(mode,"u64")
 inverse={v:k for k,v in mapping.items()};assert len(inverse)==len(mapping)
 params=[(inverse.get(n,n),t)for n,t in block["params"][:-1]]
 lines=[renamed_op(l,inverse,cfg)for l in block["lines"][:-1]]
 lines.append(cfg.terminator(detransport_tree(cfg.term(block["lines"][-1]),mode,inverse)))
 return dict(header="block "+original_label+"("+params_text(params)+")\n",params=params,lines=lines)
def wrapper(before,name,mode,cfg):
 head,entry,blocks=cfg.parse(before,name);assert entry=="b0"
 assert list(blocks)[:5]==["b0","b1","b2","b3","b4"]
 keep=OrderedDict((n,copy.deepcopy(blocks[n]))for n in PREFIX)
 gate=blocks["b4"];args=[n for n,t in gate["params"]]
 assert len(args)==8 and all(not n.startswith("cap_shared_")for b in blocks.values()for n in all_names(b))
 keep["b4"]=dict(header=gate["header"],params=gate["params"],lines=[
  '  cap_shared_choice:u64 = const() {"value":'+str(mode)+'}\n',
  '  cap_shared_result:u64 = call('+",".join(args+["cap_shared_choice"])+') {"function":"'+HELPER+'"}\n',
  "  ret(cap_shared_result)\n"])
 cfg.typed(keep);cfg.dominators(keep,entry)
 return whole_text(head,keep)
def fixed_first_to_core(body):
 assert body.count(("fn "+FIRST+"(").encode())==1
 return body.replace(("fn "+FIRST+"(").encode(),("fn "+CORE+"(").encode(),1).replace(b"seed_b",b"conv_force_b")
def fixed_core_to_first(body):
 assert body.count(("fn "+CORE+"(").encode())==1
 return body.replace(("fn "+CORE+"(").encode(),("fn "+FIRST+"(").encode(),1).replace(b"conv_force_b",b"seed_b")

def apply(core_before,first_before,cfg):
 assert pin(core_before)==EXPECTED_CORE and pin(first_before)==EXPECTED_FIRST
 first_normalized,first_cfg_proof=cfg.apply(first_before,dict(name=FIRST,gate="b4",tensor_parameters=["v1","v2"]))
 assert pin(first_normalized)==EXPECTED_FIRST_CFG
 first_canonical=fixed_first_to_core(first_normalized)
 assert fixed_core_to_first(first_canonical)==first_normalized
 head,entry,A=cfg.parse(core_before,CORE);head2,entry2,B=cfg.parse(first_canonical,CORE)
 assert head==head2 and entry==entry2=="b0"and list(A)==list(B)
 assert tuple(n for n in A if A[n]!=B[n])==DIFFERENT
 for n in PREFIX:assert A[n]==B[n]
 assert len(A)==len(B)==33
 assert all(not v.startswith("cap_")for blocks in(A,B)for b in blocks.values()for v in all_names(b))
 region=[n for n in A if n not in("b0","b1","b2")]
 order=["b4"]+[n for n in region if n!="b4"]
 G=OrderedDict();mode_names={};variant_mappings={};variants={}
 for n in order:
  mode="cap_mode_"+n;mode_names[n]=mode
  if n not in DIFFERENT:
   assert A[n]==B[n];G[n]=transport(A[n],n,mode,{},cfg)
   continue
  gate_params=A[n]["params"]+[(mode,"u64")];args=[x for x,t in gate_params]
  assert [t for x,t in A[n]["params"]]==[t for x,t in B[n]["params"]]
  zero="cap_zero_"+n;select="cap_is_core_"+n
  true_label="cap_core_"+n;false_label="cap_first_"+n
  G[n]=dict(header="block "+n+"("+params_text(gate_params)+")\n",params=gate_params,lines=[
   '  '+zero+':u64 = const() {"value":0}\n',
   "  "+select+":bool = compare.eq("+mode+","+zero+")\n",
   "  branch "+select+" "+true_label+"("+",".join(args)+") "+false_label+"("+",".join(args)+")\n"])
  for choice,label,source in((0,true_label,A[n]),(1,false_label,B[n])):
   mapping={v:label+"_"+v for v in all_names(source)};vmode="cap_mode_"+label
   G[label]=transport(source,label,vmode,mapping,cfg)
   assert [t for x,t in G[label]["params"]]==[t for x,t in gate_params]
   variant_mappings[label]=mapping
   variants[label]=dict(original_block=n,mode=choice,mode_parameter=vmode,parameter_types=[t for x,t in gate_params],all_SSA_renames=mapping)
 helper_head="fn "+HELPER+"("+params_text(G["b4"]["params"])+") -> (u64) effects(read,write,trap) entry(b4)\n"
 helper=whole_text(helper_head,G);hh,he,parsed=cfg.parse(helper,HELPER)
 assert parsed==G and he=="b4"
 cfg.typed(G);helper_dom=cfg.dominators(G,"b4")
 assert len(G)==36 and max(len(b["params"])for b in G.values())<=14
 core_after=wrapper(core_before,CORE,0,cfg);first_after=wrapper(first_before,FIRST,1,cfg)
 afters={CORE:core_after,FIRST:first_after}

 projections={}
 for choice,name,expected_canonical in((0,CORE,core_before),(1,FIRST,first_canonical)):
  target=A if choice==0 else B;projected=OrderedDict();block_proofs={}
  for n in region:
   if n in DIFFERENT:
    gate=G[n];mode=mode_names[n];zero="cap_zero_"+n;select="cap_is_core_"+n
    expected_ops=['  '+zero+':u64 = const() {"value":0}\n',"  "+select+":bool = compare.eq("+mode+","+zero+")\n"]
    assert gate["lines"][:-1]==expected_ops
    tr=cfg.term(gate["lines"][-1]);assert tr["condition"]==select
    chosen=tr["true"]if choice==0 else tr["false"]
    label=("cap_core_"if choice==0 else"cap_first_")+n
    assert chosen["edge"]==label and chosen["args"]==[v for v,t in gate["params"]]
    assert [t for v,t in gate["params"]]==[t for v,t in G[label]["params"]]
    projected[n]=detransport(G[label],n,variants[label]["mode_parameter"],variant_mappings[label],cfg)
    branch_proof=dict(mode=choice,zero_constant=0,selected_comparison=choice==0,pure_gate_block=block_text(gate),selected_variant=label,complete_variant=block_text(G[label]),positional_transfer_exact=True)
   else:
    projected[n]=detransport(G[n],n,mode_names[n],{},cfg)
    branch_proof=dict(common_block=n)
   assert projected[n]==target[n],(choice,n)
   block_proofs[n]=dict(projection=branch_proof,complete_original_block=block_text(target[n]),exact_recovered_block=block_text(projected[n]))
  chosen_wrapper=afters[name]if choice==0 else fixed_first_to_core(afters[name])
  wh,we,W=cfg.parse(chosen_wrapper,CORE);assert wh==head and we=="b0"and list(W)==list(PREFIX)+["b4"]
  for n in PREFIX:assert W[n]==target[n],(choice,n,"original_prefix")
  wg=W["b4"];assert wg["header"]==target["b4"]["header"]and wg["params"]==target["b4"]["params"]
  op0=cfg.operation(wg["lines"][0]);op1=cfg.operation(wg["lines"][1])
  assert op0==("cap_shared_choice","u64","const",[],json.dumps({"value":choice},separators=(",",":")))
  assert op1==("cap_shared_result","u64","call",[v for v,t in wg["params"]]+["cap_shared_choice"],json.dumps({"function":HELPER},separators=(",",":")))
  assert wg["lines"][2]=="  ret(cap_shared_result)\n"
  assert [t for v,t in wg["params"]]+["u64"]==[t for v,t in G["b4"]["params"]]
  virtual=OrderedDict()
  for n in target:virtual[n]=W[n]if n in PREFIX else projected[n]
  recovered=whole_text(head,virtual);assert recovered==expected_canonical
  recovered_named=recovered if choice==0 else fixed_core_to_first(recovered)
  assert recovered_named==(core_before if choice==0 else first_normalized)
  projections[name]=dict(fixed_mode=choice,wrapper=pin(afters[name]),recovered_normalized=pin(recovered_named),complete_recovered_normalized=recovered_named.decode(),original_prefix_exact=True,all_old_block_operations_and_edge_arguments_recovered_exactly=True,blocks=block_proofs)
 prefix_inverse={name:{"before":before.decode(),"after":afters[name].decode()}for name,before in((CORE,core_before),(FIRST,first_before))}
 calls_before=set(re.findall(rb'\{"function":"([^"]+)"\}',core_before+first_before))
 calls_after=set(re.findall(rb'\{"function":"([^"]+)"\}',core_after+first_after+helper))
 assert calls_after==calls_before|{HELPER.encode()}
 assert helper.count(('{"function":"'+HELPER+'"}').encode())==0
 assert (core_after+first_after).count(('{"function":"'+HELPER+'"}').encode())==2
 proof=dict(independent_literal_zero_prefixes={CORE:prove_literal_zero_prefix(core_before,CORE,cfg),FIRST:prove_literal_zero_prefix(first_before,FIRST,cfg)},schema="heptatorch.two-F32-conv-whole-sharing.r46.v1",target_owner="scan3920v1_19",changed_functions=[CORE,FIRST],new_helper=HELPER,original_inputs={CORE:pin(core_before),FIRST:pin(first_before)},explicit_phase_order=["frozen ten-function transparent CFG source-v2","complete first-body CFG projection under its own original valid_f32 gates","two original-prefix wrappers and a single mode-specialized whole common body"],first_cfg_proof=first_cfg_proof,first_normalized=pin(first_normalized),common_normalized_blocks=[n for n in A if A[n]==B[n]],complete_divergences={n:{"core":block_text(A[n]),"bias_first":block_text(B[n])}for n in DIFFERENT},fixed_mode_projections=projections,helper=pin(helper),complete_helper=helper.decode(),helper_blocks=len(G),helper_max_block_parameters=max(len(b["params"])for b in G.values()),helper_dominators=helper_dom,whole_changed_function_inverse=prefix_inverse,all_wrapper_original_ABI_headers_and_prefixes_exact=True,helper_only_callers_two_wrappers_fixed_modes_0_and_1=True,added_branch_operations_only_literal_zero_u64_compare_and_branch=True,all_existing_dynamic_calls_reads_writes_checked_operations_FP_errors_preserved_in_order=True,all_original_field_shape_and_validation_predicates_retained=True,no_generic_F64_highrank_geometry_body_modified=True,no_new_external_callee_name_except_same_owner_private_helper=True,no_runtime_behavior_or_machine_capacity_qualification=True)
 return afters,{HELPER:helper},proof

def prove_literal_zero_prefix(body,name,cfg):
 head,entry,blocks=cfg.parse(body,name);assert entry=="b0"
 initial=blocks[entry]["params"];required=("v1","v2")
 assert all(n in dict(initial)and dict(initial)[n]=="u64"for n in required)
 rows=[]
 for first_ok in(False,True):
  for second_ok in(False,True):
   flags=dict(zip(required,(first_ok,second_ok)))
   env={n:("argument",n,t)for n,t in initial};node=entry;seen=[];calls=[];tests=[]
   while node!="b4":
    assert node in PREFIX and node not in seen
    seen.append(node);block=blocks[node]
    for line in block["lines"][:-1]:
     n,t,op,args,ann=cfg.operation(line);values=[env[a]for a in args]
     if op=="const":
      assert t=="u64"and not args and json.loads(ann)=={"value":0}
      env[n]=("literal_zero",)
     elif op=="call":
      assert json.loads(ann)=={"function":"valid_f32"}and t=="u64"and len(values)==2
      assert values[1][0]=="argument"and values[1][1]in flags
      arg=values[1][1];env[n]=("arbitrary_valid_result",arg,flags[arg])
      calls.append(dict(whole_instruction=line,actual_tensor_argument=arg,abstract_value="any nonzero u64"if flags[arg]else"zero"))
     else:
      assert op in("compare.eq","compare.ne")and t=="bool"and len(values)==2
      assert values[0][0]=="arbitrary_valid_result"and values[1]==("literal_zero",)
      equal=not values[0][2];env[n]=equal if op=="compare.eq"else not equal
      tests.append(dict(whole_instruction=line,literal_zero_comparison=True,success_abstract_value_not_a_numeric_sample=True))
    tr=cfg.term(block["lines"][-1])
    if "return"in tr:
     assert env[tr["return"]]==("literal_zero",);node=None;break
    if "condition"in tr:
     cond=env[tr["condition"]];assert type(cond)is bool
     tr=tr["true"]if cond else tr["false"]
    values=[env[a]for a in tr["args"]];node=tr["edge"]
    env=dict(zip((n for n,t in blocks[node]["params"]),values))
   assert (node=="b4")==(first_ok and second_ok)
   rows.append(dict(valid_return_classes=flags,original_prefix_path=seen,complete_calls_in_original_order=calls,complete_literal_zero_tests=tests,gate_reached=node=="b4"))
 return dict(entry=entry,gate="b4",required_actual_tensor_arguments=list(required),complete_original_prefix={n:block_text(blocks[n])for n in PREFIX},all_four_zero_nonzero_combinations=rows,all_success_values_abstract_nonzero=True,no_nonzero_representative_used=True)
