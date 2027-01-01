"use strict";
function runMutants(input,generated,unit,checkerSource,generatorSource){
 const verify=eval(checkerSource+"\nverify"),parse=eval(generatorSource+"\nparse"),render=eval(generatorSource+"\nrender");
 const records=[],functions=generated.new_functions,begin=Date.now();
 function need(v,m){if(!v)throw Error(m);}
 function mutate(id,name,edit,expected){
  const before=functions[name];need(before,"mutated original function exists");
  const f=parse(before);edit(f);const after=render(f);need(before!==after,"effective mutation");
  const trial={...generated,new_functions:{...functions,[name]:after}};
  let error=null;const started=Date.now();
  try{verify(input,trial,unit);}catch(e){error=String(e.message);}
  need(error&&new RegExp(expected).test(error),"necessary expected rejection "+id+": "+error);
  records.push({id,function:name,before,after,expected_rejection:expected,actual_rejection:error,wall_ms:Date.now()-started});
 }
 const block=(f,n)=>{const b=f.blocks.find(b=>b.name===n);need(b,"mutation block "+n);return b;};
 mutate("wrapper_changes_version","r43_sgd_command_v3",f=>f.blocks[0].ops[0].attrs.value="4","actual wrapper fixed mode");
 mutate("header_entry_parameter_mismatch","r43_sgd_command_v3",f=>f.params[0].name="wrong_header_input","exact header and entry");
 mutate("global_SSA_name_reuse","r56_sgd_shared_call_0_v1",f=>{
  const b=block(f,"other");b.ops[0].out="selected_result";b.term.args=["selected_result"];
 },"globally unique SSA");
 mutate("mode_dispatch_boolean_inverted","r56_sgd_shared_call_0_v1",f=>block(f,"entry").ops[1].opcode="compare.ne","full ordered operations");
 mutate("u64_decimal_rounding_regression","r56_sgd_shared_step_v1",f=>{
  const o=f.blocks.flatMap(b=>b.ops).find(o=>o.opcode==="const"&&o.attrs.value==="9223372036854775808");
  need(o,"exact high bit constant");o.attrs.value="9223372036854776000";
 },"full ordered operations|full successor");
 mutate("error_classification_changed","r56_sgd_shared_command_v1",f=>{
  const o=f.blocks.flatMap(b=>b.ops).find(o=>o.opcode==="const"&&o.attrs.value==="611302");need(o,"error code literal");o.attrs.value="611301";
 },"full ordered operations|full successor");
 mutate("read_address_changed","r56_sgd_shared_command_v1",f=>{
  const b=block(f,"fields"),o=b.ops.find(o=>o.opcode==="call"&&o.attrs.function==="getr");need(o,"getr");o.args[1]="fields_p3";
 },"full ordered operations");
 mutate("original_read_deleted","r56_sgd_shared_command_v1",f=>{
  const b=block(f,"fields"),i=b.ops.findIndex(o=>o.opcode==="call"&&o.attrs.function==="getr");need(i>=0,"getr");b.ops.splice(i,1);
 },"block.local SSA definition");
 mutate("call_argument_order_changed","r56_sgd_shared_step_v1",f=>{
  const o=f.blocks.flatMap(b=>b.ops).find(o=>o.opcode==="call"&&o.attrs.function==="r56_sgd_shared_call_1_v1");need(o,"make call");[o.args[1],o.args[2]]=[o.args[2],o.args[1]];
 },"full ordered operations");
 mutate("mode_replaced_by_user_parameter","r56_sgd_shared_step_v1",f=>{
  const b=block(f,"start"),t=b.term;need(t.kind==="jump"||t.kind==="branch","entry edge");
  if(t.kind==="jump")t.args[t.args.length-1]="start_p1";else t.yes.args[t.yes.args.length-1]="start_p1";
 },"immutable mode passed");
 mutate("helper_returns_argument","r56_sgd_shared_call_0_v1",f=>block(f,"selected").term.args=["selected_a1"],"returns exact original callee result");
 mutate("helper_extra_write","r56_sgd_shared_call_0_v1",f=>{
  const b=block(f,"selected");b.ops.push({out:"extra_write_result",type:"u64",opcode:"call",args:["selected_a0","selected_a1","selected_a2"],attrs:{function:"putw"}});
 },"exactly one original callee");
 mutate("v2_hidden_extra_read","r56_sgd_shared_command_v1",f=>{
  const b=block(f,"start");b.ops.unshift({out:"injected_record_read",type:"u64",opcode:"call",args:["start_p0","start_p3"],attrs:{function:"getr"}});
 },"full ordered operations");
 mutate("missing_original_successor","r56_sgd_shared_command_v1",f=>{const i=f.blocks.findIndex(b=>b.name==="semantic_commit");need(i>=0,"semantic commit");f.blocks.splice(i,1);},"declared edge target");
 mutate("unbound_host_replacement","r56_sgd_shared_command_v1",f=>{
  const o=f.blocks.flatMap(b=>b.ops).find(o=>o.opcode==="call"&&o.attrs.function==="getr");need(o,"getr");o.attrs.function="unbound_host_getr";
 },"exact callee typed ABI");
 mutate("original_parameter_cap_exceeded","r56_sgd_shared_call_0_v1",f=>{
  while(f.params.length<17){const p={name:"extra_parameter_"+f.params.length,type:"u64"};f.params.push({...p});f.blocks[0].params.push({...p});}
 },"original per.function caps|exact callee typed ABI");
 need(records.length===16,"all sixteen prescribed complete-source controls");
 return {schema:"heptatorch.sgd.complete_shared_mode_actual_mutant_controls.v1",status:"PASS_ALL_16_SOURCE_MUTANTS_REJECTED",wall_ms:Date.now()-begin,records,scope:{same_complete_verify_entry:true,no_native_or_VM_execution:true,no_original_source_mutation:true}};
}
