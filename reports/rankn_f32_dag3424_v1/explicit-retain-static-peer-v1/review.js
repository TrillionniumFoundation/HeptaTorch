function review3424RetainStaticPaths(selected,sourcePins,parserCode,identity,coverage) {
 const need=(v,m)=>{if(!v)throw Error("3424 retain static review: "+m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const pr=new Function("return ("+parserCode+");")()(identity),map=new Map(),roster=[];
 for(const row of selected){need(!map.has(row.name)&&eq(identity(row.complete_body),row.identity)&&eq(row.identity,sourcePins[row.name]),"entire current3424 function "+row.name);map.set(row.name,row.complete_body);roster.push({name:row.name,identity:row.identity,original_structure:pr.originalFunctionChecks(row.name,row.complete_body)});}
 need(roster.length===40,"complete forty selected functions");
 const assertions=[];
 function has(name,needle,reason){need(map.get(name)?.includes(needle),reason);assertions.push({function:name,needle,reason});}
 const calls=[
 ["ranknretain_v1_target","ranknmmad3128_node"],["ranknmmad3128_node","ranknf32dag_graph"],["ranknmmad3128_selected","ranknf32dag_graph"],
 ["ranknretain_v1_public_node","ranknretain_v1_target"],["ranknretain_v1_public_node","public_node"],["retained_enable","softmin_output_previous_retained_enable"],
 ["retained_query","retained_enabled"],["ranknf32dag_apply","ranknretain_v1_capture"],["ranknretain_v1_capture","ranknretain_v1_copy_seed"],["ranknretain_v1_capture","ranknretain_v1_accumulate"],
 ["ranknretain_v1_copy_seed","ranknretain_v1_allocate"],["ranknretain_v1_allocate_admit","ranknretain_v1_target"],
 ["ranknretain_v1_sum_fresh","add64"],["ranknretain_v1_sum_fresh","scalar_add_preserving_bits"],
 ["ranknretain_v1_grad_get","ranknmmad3128_publish"],["ranknretain_v1_grad_get","native_softmin_protocol_public_acquire"],
 ["gradient_assign","ranknretain_v1_grad_clear"],["ranknretain_v1_grad_clear","ranknmmad3128_unbind"],["ranknretain_v1_grad_clear","graph_collect"],
 ["ranknmmad3128_gradient_release","node_release"],["node_release","gradient_gc_enqueue"]
 ];
 for(const [name,target]of calls)has(name,'{"function":"'+target+'"}',"complete current call route "+name+"→"+target);
 const protocol=map.get("gradient_object_command"),opcodeRows=[];
 for(const [opcode,label,target]of [[91,"b12","gradient_get_public"],[92,"shared_previous","gradient_assign"],[93,"b21","retained_enable"],[94,"b23","retained_query"]]){
  need(protocol.includes('{"value":'+opcode+'}'),"original public opcode "+opcode);
  const start=protocol.indexOf("block "+label+"("),end=protocol.indexOf("\nblock ",start+1),body=protocol.slice(start,end<0?protocol.indexOf("\nend",start):end);
  need(start>=0&&body.includes('{"function":"'+target+'"}'),"entire public opcode handler "+opcode);
  opcodeRows.push({opcode,block:label,target,complete_handler_block:body});
 }
 has("ranknretain_v1_copy_seed",'{"value":1065353216}',"F32 implicit one");
 has("ranknretain_v1_copy_seed",'{"value":4607182418800017408}',"F64 implicit one");
 has("ranknretain_v1_accumulate",'call(sum_s,sum_contribution,sum_previous,sum_contribution,sum_action)',"accumulate into new copy, old held input read");
 has("ranknretain_v1_sum_fresh","compare.eq(start_a,start_output)","new copy is designated destination");
 has("ranknf32dag_run","compare.eq(v16,v20)","pending counter must be zero before apply");
 has("ranknf32dag_run",'{"function":"release_backward_saved_body"}',"original retain0 Saved release");
 has("gradient_assign","branch retain_assign_clear retained_select(","nonleaf clear before legacy rank path");
 for(const family of Object.values(coverage)){need(family.retained_enable_calls.length===0&&family.copy_seed_calls.length===0&&family.accumulate_calls.length===0,"existing enabled path not executed");need(family.capture_edges.includes("ranknretain_v1_capture.flags>yes"),"existing disabled capture path");}
 return {schema:"heptatorch.current3424.retain-static-source-review.v1",status:"SOURCE_ROUTES_PRESENT_EXPLICIT_RETAIN_EXECUTION_OPEN",complete_source_roster:roster,complete_literal_route_assertions:assertions,complete_public_opcode_blocks:opcodeRows,existing_actual_disabled_coverage:coverage,production_source_changes:0,HIA_VM_executed:false,Python_executed:false,native_executed:false,Torch_executed:false};
}
