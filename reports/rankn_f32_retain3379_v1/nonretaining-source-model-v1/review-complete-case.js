function reviewCurrent3390NonretainingCase(input,identity){
"use strict";
const need=(x,m)=>{if(!x)throw Error("nonretaining complete case review: "+m);};
const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
const same=(a,b,m)=>need(JSON.stringify(canon(a))===JSON.stringify(canon(b)),m);
same(identity(input.decoderCode),{bytes:17782,sha256:"2b41ec93c4006d730cea7b700794ef89be6bebb5bdca1bbed771d8a0589a578d"},"entire fixed decoder");
same(identity(input.raw),{bytes:input.reportLocator.bytes,sha256:input.reportLocator.sha256},"whole exact report");
const decoder=new Function("return ("+input.decoderCode+");")()(identity,bytes=>identity(bytes).sha256),c=decoder.strictJSON(input.raw),d=input.expectedCensus;
same(c.case,input.expectedCase,"entire original case");same(c.expected_finite_reference,input.expectedReference,"entire independent reference");
same(c.source,{bytes:11114946,sha256:"f4539917249bb2449ceeda894c4b279ffd68af88a96025bac85f30e4a72022d0"},"whole fixed3390 source");
need(c.status===d.status&&c.mode==="candidate"&&c.forward_completed===true,"actual source case scope");
need(c.public_source_histories.length===d.commands&&c.complete_original_entry_attempts.length===d.attempts&&Object.keys(c.complete_states).length===d.states,"complete finite census");
same(c.nonleaf_retention_default_query,{status:"0",value:"0",whole_Owner_unchanged:true,enabled:false,setter93_called:false},"exact default94 query");
need(!c.public_source_histories.some(h=>h.request_words.some(w=>w[0]==="93")),"no retention setter93");
need(c.cycles.length===2&&c.cycles[0].retain_graph===1&&c.cycles[1].retain_graph===0&&c.cycles.every(x=>x.backward_status==="0"),"both original backwards");
let leafComparisons=0;
for(const cycle of c.cycles)for(const[name,tensor]of Object.entries(cycle.leaf_gradients)){
 const ref=c.expected_finite_reference.leaf_gradients[name];
 need(ref&&tensor.logical_hex===ref.logical_hex,"every leaf gradient bit");same(tensor.shape,ref.shape,"every gradient shape");leafComparisons++;
}
need(c.cycles[1].freed_graph_status==="7"&&c.cycles[1].freed_graph_complete_Owner_unchanged===true,"original freed-graph atomic refusal");
need(c.complete_final_empty_Owner.live_nodes.length===0&&c.scope.actual_native===false&&c.scope.actual_Torch===false
 &&c.scope.active_nonleaf_retention_enabled_in_this_case===false,"final public live nodes and exact scope");
const audit=decoder.audit(input.raw,{id:c.case.name,bytes:input.reportLocator.bytes,sha256:input.reportLocator.sha256,
 commands:d.commands,attempts:d.attempts,states:d.states,tensors:c.complete_tensor_observations.length});
return {schema:"heptatorch.current3390.nonretaining.complete-root-case-review.v1",
 status:"PASS_COMPLETE_ORIGINAL_CASE_REFERENCE_STATE_FRAME_AND_TENSOR_BINDINGS",
 case_index:d.case_index,case_name:c.case.name,whole_report:input.reportLocator,
 complete_fixture_and_independent_reference_unchanged:true,complete_leaf_gradient_bit_comparisons:leafComparisons,
 original_default94_read_only:true,setter93_never_used:true,both_original_backwards_successful:true,
 original_freed_backward7_atomic_refusal:true,final_live_nodes:[],complete_data_audit:audit,
 source_HIA_reexecuted_by_data_reviewer:false,native_executed:false,Torch_executed:false,public_qualification:"HOLD"};
}