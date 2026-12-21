function composeCumsumF64BinarySuccessor(originalRaw,fix,U,G){
 const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const need=(v,m)=>{if(!v)throw Error(m);};
 const previous=JSON.parse(originalRaw),next=JSON.parse(originalRaw);
 need(previous.schema==="heptatorch.unified3960.tracked-f64-cumsum.function-component.v2"&&previous.edit_count===47,"exact original nine-body47-edit SOURCE component");
 const r=next.replacements.find(x=>x.name===fix.name),old=previous.replacements.find(x=>x.name===fix.name);
 need(r&&r.complete_after===fix.complete_before&&JSON.stringify(r.after_identity)===JSON.stringify(fix.before_identity),"whole current chain before");
 r.complete_after=fix.complete_after;r.after_identity=fix.after_identity;r.edits.push(...fix.edits);
 next.body_map[fix.name]=fix.complete_after;next.edit_count=48;
 next.schema="heptatorch.unified3960.tracked-f64-cumsum.function-component.v3";
 next.predecessor_component=identity(originalRaw);
 next.binary_parent_saved_chain_fix={function:fix.name,complete_before:fix.before_identity,complete_after:fix.after_identity,additional_literal_edits:1,complete_original_dual_Saved_validator_preserved:true,original_nonbinary_branches_unchanged:true};
 const rows=[];
 for(const name of Object.keys(next.body_map)){
  need(name===fix.name||next.body_map[name]===previous.body_map[name],"other eight whole functions unchanged "+name);
  rows.push({name,before:identity(previous.body_map[name]),after:identity(next.body_map[name]),changed:name===fix.name});
 }
 need(rows.length===9&&rows.filter(x=>x.changed).length===1,"exactly one of nine component bodies changed");
 const restored=JSON.parse(JSON.stringify(next)),back=restored.replacements.find(x=>x.name===fix.name);
 back.complete_after=old.complete_after;back.after_identity=old.after_identity;back.edits=old.edits;
 restored.body_map[fix.name]=old.complete_after;restored.edit_count=47;restored.schema=previous.schema;
 delete restored.predecessor_component;delete restored.binary_parent_saved_chain_fix;
 need(JSON.stringify(restored,null,2)+"\n"===originalRaw,"entire prior component literal serialization recovered");
 const currentRaw=JSON.stringify(next,null,2)+"\n";
 return {schema:"heptatorch.cumsum-binary-chain.complete-component-successor.v1",status:"PASS_SOURCE_ONLY_COMPLETE_COMPONENT_DERIVATION",
 complete_before:originalRaw,complete_after:currentRaw,before:identity(originalRaw),after:identity(currentRaw),
 complete_function_rows:rows,whole_component_inverse:true,additional_body_edits:1,total_original_body_edits:48,
 old_model_and_graph_qualifications_inherited:false,actual_native:false,actual_Torch:false,actual_CPython:false};
}
