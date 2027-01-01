"use strict";
function checkWidthMutants(input,generated,unit,checkerSource,parserSource){
 const verify=eval(checkerSource+"\nverifyWidth"),parse=eval(parserSource+"\nparse"),render=eval(parserSource+"\nrender"),rows=[];
 function need(v,m){if(!v)throw Error(m);}
 const block=(f,n)=>{const b=f.blocks.find(b=>b.name===n);need(b,"named original block");return b;};
 function one(id,role,name,edit,pattern){
  const before=generated[role][name];need(typeof before==="string","whole selected original function");
  const f=parse(before);edit(f);const after=render(f);need(after!==before,"effective complete source mutation");
  const g={...generated,[role]:{...generated[role],[name]:after}};let error=null;const start=Date.now();
  try{verify(input,g,unit);}catch(e){error=String(e.message);}
  need(error!==null&&new RegExp(pattern).test(error),"expected full checker refusal "+id+": "+error);
  rows.push({id,role,name,full_before:before,full_after:after,expected_refusal:pattern,actual_refusal:error,wall_ms:Date.now()-start});
 }
 const p="r56_sgd_rankn_shared_cached_",caller="r56_sgd_rankn_pointwise_layout_v4";
 one("F64_caller_width_swapped","callers",caller,f=>block(f,"layout64").ops[0].attrs.value="4","complete caller event");
 one("F32_caller_width_from_user_parameter","callers",caller,f=>block(f,"layout32").ops.at(-1).args[6]="rank_f","constant width|width specialization|complete caller");
 one("width_dropped_on_loop_edge","functions",p+"permutation_v4",f=>block(f,"exchange").term.args[13]="ex_previous","immutable width edge|fixed width|full ordered|complete exact");
 one("exchange_address_multiplier_changed","functions",p+"permutation_v4",f=>block(f,"exchange").ops[0].attrs.value="4","full ordered");
 one("exchange_address_uses_cursor_value","functions",p+"permutation_v4",f=>block(f,"exchange").ops[1].args[0]="ex_position","full ordered");
 one("exchange_putw_order_reversed","functions",p+"permutation_v4",f=>{
  const b=block(f,"exchange");[b.ops[3],b.ops[4]]=[b.ops[4],b.ops[3]];
 },"full ordered");
 one("exchange_write_removed","functions",p+"permutation_v4",f=>block(f,"exchange").ops.splice(3,1),"full ordered");
 one("new_incoming_exchange_edge","functions",p+"permutation_v4",f=>{
  const cp=block(f,"compare_pair"),t=block(f,"break_gate");t.term={kind:"jump",target:"exchange",args:cp.term.yes.args.slice()};
 },"block.local SSA|edge defined");
 one("signed_stride_mask_rounded","functions",p+"operand_compare_v4",f=>{
  block(f,"signed_order").ops[0].attrs.value="9223372036854776000";
 },"full ordered|complete exact");
 one("size_one_broadcast_rule_inverted","functions",p+"byte_stride_v4",f=>{
  block(f,"input_axis").ops.find(o=>o.out==="singleton").opcode="compare.ne";
 },"full ordered|complete exact");
 one("zero_stride_ambiguity_changed","functions",p+"operand_compare_v4",f=>{
  block(f,"start").ops.find(o=>o.out==="ambiguous").opcode="bool.and";
 },"full ordered|complete exact");
 one("equal_stride_stable_tie_changed","functions",p+"operand_compare_v4",f=>{
  block(f,"tie").ops.find(o=>o.out==="larger_size").opcode="compare.ge";
 },"full ordered|complete exact");
 one("first_metadata_read_moved","functions",p+"permutation_v4",f=>{
  const b=block(f,"snapshot");[b.ops[1],b.ops[2]]=[b.ops[2],b.ops[1]];
 },"full ordered");
 one("allocator_error_gate_inverted","functions",p+"reorder_v4",f=>{
  block(f,"start").ops.find(o=>o.out==="allocated").opcode="compare.ne";
 },"full ordered|complete exact");
 one("hold_release_replaced","functions",p+"reorder_v4",f=>{
  block(f,"release").ops[0].attrs.function="rankn_drop";
 },"exact callee typed ABI|full ordered");
 one("new_hidden_metadata_read","functions",p+"byte_stride_v4",f=>{
  block(f,"start").ops.unshift({out:"hidden_read",type:"u64",opcode:"call",args:["s","node_shape"],attrs:{function:"getw"}});
 },"full ordered");
 one("unbound_host_width_provider","functions",p+"byte_stride_v4",f=>{
  block(f,"stride").ops.find(o=>o.opcode==="call").attrs.function="host_stride";
 },"exact callee typed ABI");
 one("original_16_parameter_cap_exceeded","functions",p+"permutation_v4",f=>{
  block(f,"exchange").params.push({name:"seventeenth_parameter",type:"u64"});
 },"complete ordered block parameter|original block parameter");
 need(rows.length===18,"all prescribed full-source mutations");
 return {schema:"heptatorch.sgd.shared_width.full_actual_mutants.v1",status:"PASS_ALL18_SAME_COMPLETE_WIDTH_CHECKER_REFUSALS",records:rows,scope:{source_only:true,VM_executed:false,native_executed:false,whole_Owner_qualified:false}};
}
