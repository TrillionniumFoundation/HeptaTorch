function buildOrdinary57MergedLeafCandidate(parent, draftRaw, identity, parserCode) {
 const need=(ok,message)=>{if(!ok)throw Error("ordinary57 merged-leaf source: "+message);};
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),count=(s,x)=>s.split(x).length-1;
 const parentPin={bytes:11274792,sha256:"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"};
 const draftPin={bytes:82084,sha256:"1b5d93ff1eb221f46c86949853bcb43bd32aa611aae15b3830a1d4da65315ae0"};
 const parserPin={bytes:8296,sha256:"e4102cbbb70a990ac9c29010553f6b72c66ba99802e8d2e6652fad78e2b9670f"};
 need(eq(identity(parent),parentPin),"entire exact current3434 parent");
 need(eq(identity(draftRaw),draftPin),"complete immutable candidate body and original-source bundle");
 need(eq(identity(parserCode),parserPin),"unchanged complete original source parser");
 const draft=JSON.parse(draftRaw),P=eval("("+parserCode+")")(identity),old=P.strictSource(parent);
 need(old.functions===3434,"all 3434 original functions");
 const name="backward_command",before=draft.complete_original_backward_command,after=draft.complete_candidate_backward_command;
 need(old.definitions[name]===before&&eq(identity(before),draft.original_function_identity),"complete original ordinary57 wrapper");
 need(eq(identity(after),draft.candidate_function_identity),"complete new ordinary57 wrapper");
 const edit=draft.edit;
 need(count(before,edit.before)===1&&count(after,edit.after)===1&&before.indexOf(edit.before)===edit.function_offset,"one exact selector target edit");
 need(before.replace(edit.before,edit.after)===after&&after.replace(edit.after,edit.before)===before,"full body global forward and inverse");
 need(before.slice(0,edit.function_offset)+edit.after+before.slice(edit.function_offset+edit.before.length)===after,"full body positional forward");
 need(after.slice(0,edit.function_offset)+edit.before+after.slice(edit.function_offset+edit.after.length)===before,"full body positional inverse");
 const offset=parent.indexOf(before);
 need(offset===616764&&count(parent,before)===1,"whole original function location and uniqueness");
 const source=parent.slice(0,offset)+after+parent.slice(offset+before.length);
 need(parent.replace(before,after)===source&&count(source,after)===1,"whole source global forward");
 need(source.replace(after,before)===parent,"whole source global inverse");
 need(source.slice(0,offset)+before+source.slice(offset+after.length)===parent,"whole source positional inverse");
 const current=P.strictSource(source);
 need(current.functions===3434&&eq(current.order,old.order),"complete unchanged function count and physical order");
 const changed=old.order.filter(n=>old.definitions[n]!==current.definitions[n]);
 need(eq(changed,[name]),"only the complete ordinary57 wrapper changes");
 const unchanged=old.order.filter(n=>n!==name).map(n=>{
  need(old.definitions[n]===current.definitions[n],"whole unchanged body "+n);
  need(eq(old.signatures[n],current.signatures[n]),"whole unchanged ABI "+n);
  return{name:n,...identity(old.definitions[n])};
 });
 need(eq(old.signatures[name],current.signatures[name]),"wrapper ABI unchanged");
 need(eq(current.signatures.ranknf32dag_extended,current.signatures.ranknf32dag_graph),"selected callees have identical complete ABI");
 for(const[n,row]of Object.entries(draft.complete_current_support_functions))need(old.definitions[n]===row.body&&eq(identity(row.body),{bytes:row.bytes,sha256:row.sha256})&&current.definitions[n]===row.body,"unchanged complete scoped source "+n);
 need(current.definitions.ranknf32dag_extended===old.definitions.ranknf32dag_extended,"parallel extended and freed57 aperture unchanged");
 const function_structure=P.originalFunctionChecks(name,after);
 const call_graph=P.callGraph(old.definitions,current.definitions);
 const report={
  schema:"heptatorch.ordinary57-f32-merged-leaf-version.complete-composition.v1",
  status:"PASS_COMPLETE_HOSTED_SOURCE_COMPOSITION_ONLY",parent:parentPin,source:identity(source),
  function_count:3434,changed_original_functions:changed,unchanged_original_functions:unchanged.length,
  complete_unchanged_function_pins:unchanged,
  exact_edit:{function:name,function_offset:offset,selector_offset:edit.function_offset,whole_selector_offset:offset+edit.function_offset,before:edit.before,after:edit.after,complete_before:before,complete_after:after},
  inverse:{whole_source_global:true,whole_source_positional:true,whole_function_global:true,whole_function_positional:true},
  entire_source_order_preserved:true,all_original_ABIs_preserved:true,changed_function_structure:function_structure,
  whole_call_graph:call_graph,
  routing_boundary:{ordinary_leaf_rejected_by_graph_op25:true,non_F32_rejected_by_graph_dtype576_zero:true,existing_single_double_F32_graphs_now_use_existing_dependency_counted_DAG:true,legacy_low_rank_not_blanket_selected:"All current ranknf32dag_node_local/basic/parent/Saved/shape/incoming gates must pass; legacy inline layouts with nonzero workspace remain rejected.",extended_function_unchanged:true,retain_and_seed_gates_unchanged:true,all_budget_literals_unchanged:true,Version_counter_reset_added:false},
  qualification:{source_composed:true,HIA_VM_executed:false,native_executed:false,Torch_executed:false,public_qualification:"HOLD"}
 };
 return{source,report};
}