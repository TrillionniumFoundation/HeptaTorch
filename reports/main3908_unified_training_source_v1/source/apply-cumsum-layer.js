"use strict";
function createUnifiedCumsumLayer(U,T,Merge) {
 const same=(a,b)=>a&&b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 function need(x,m){if(!x)throw Error(m);}
 function derive(D,R,records,typed,patchRaw,patchPin,capture) {
  need(typeof capture==="function","complete original return capture is required");
  const P=JSON.parse(patchRaw),by=Object.fromEntries(records.map(x=>[x.name,x]));
  need(D.aggregate_order.length===3956&&Object.keys(D.model).length===3956,"exact previous complete model");
  need(R.complete_changes.length===21&&R.complete_new_functions.length===16,"exact previous 37-function component");
  const changed=Object.fromEntries(R.complete_changes.map(x=>[x.name,x])),added=Object.fromEntries(R.complete_new_functions.map(x=>[x.name,x]));
  const original={};
  for(const name of D.aggregate_order){const r=D.model[name];let raw;
   if(r.body_source==="component")raw=changed[name]?changed[name].after:added[name].body;
   else if(r.body_source==="typed")raw=typed.slice(r.offset,r.end);
   else raw=by[r.source_unit].raw.slice(r.offset,r.end);
   need(same(U.identity(raw),r.identity),"complete previous body "+name);original[name]=raw;
  }
  const bound=Merge.bindPatch(patchRaw,patchPin),forward=bound.apply(original);
  const forwardRaw=JSON.stringify(forward)+"\n";capture("complete_forward_return",forwardRaw);
  const reverse=bound.reverse(forward.functions),reverseRaw=JSON.stringify(reverse)+"\n";capture("complete_reverse_return",reverseRaw);
  need(JSON.stringify(reverse.functions)===JSON.stringify(original),"complete map inverse including order");
  const NextR={...R,complete_changes:R.complete_changes.slice(),complete_new_functions:R.complete_new_functions.slice()};
  const M={...D.model},delta=[];
  for(const r of P.replacements){
   need(original[r.name]===r.unified_before,"exact merged parent "+r.name);
   const parsed=T.parse("hia-asm.v1 hepta.hia.program.v8 one\n"+r.merged_after,false);
   need(parsed.rows.length===1&&parsed.rows[0].name===r.name&&JSON.stringify(parsed.rows[0].ABI)===JSON.stringify(M[r.name].ABI),"complete replacement ABI "+r.name);
   const row={...parsed.rows[0],source_unit:M[r.name].source_unit,body_source:"component"};M[r.name]=row;
   NextR.complete_changes.push({name:r.name,original_unit:row.source_unit,before:r.unified_before,after:r.merged_after,before_identity:r.before_identity,after_identity:r.after_identity,complete_steps:[r.complete_exact_edit],whole_inverse:true,origin_patch:patchPin});
   delta.push({name:r.name,kind:"replacement",complete_before:r.unified_before,complete_after:r.merged_after,before_identity:r.before_identity,after_identity:r.after_identity,complete_model_row:row,exact_edit:r.complete_exact_edit});
  }
  for(const r of P.additions){
   need(!Object.hasOwn(M,r.name),"new complete helper absent "+r.name);
   const parsed=T.parse("hia-asm.v1 hepta.hia.program.v8 one\n"+r.complete_body,false);
   need(parsed.rows.length===1&&parsed.rows[0].name===r.name,"new complete helper header "+r.name);
   const row={...parsed.rows[0],source_unit:null,body_source:"component"};M[r.name]=row;
   NextR.complete_new_functions.push({name:r.name,body:r.complete_body,identity:r.identity,origin:{kind:"whole-cumsum-helper",patch:patchPin,source:r.source_pin}});
   delta.push({name:r.name,kind:"addition",complete_after:r.complete_body,after_identity:r.identity,complete_model_row:row});
  }
  const order=D.aggregate_order.concat(P.additions.map(x=>x.name));
  need(Object.keys(M).length===3960&&order.length===3960&&NextR.complete_changes.length===24&&NextR.complete_new_functions.length===20,"complete final semantic populations");
  for(const p of P.protected_functions)need(forward.functions[p.name]===original[p.name]&&same(U.identity(forward.functions[p.name]),p.identity),"protected whole afterimage "+p.name);
  const checks=["complete 3956-body input identities","full bound seven-function forward application","complete forward original return captured before inverse/equality","complete reverse original return captured before equality","all input bytes and insertion order restored","all 38 protected bodies unchanged","all old unrelated whole bodies unchanged","three complete replacement ABIs preserved","four new complete helpers","3960 final core definitions; 24 changes and 20 additions"];
  const proof={schema:"heptatorch.unified-training.cumsum-layer.v1",status:"PASS_COMPLETE_FUNCTION_COMPOSITION_SOURCE_ONLY",patch:patchPin,complete_forward_return_identity:U.identity(forwardRaw),complete_reverse_return_identity:U.identity(reverseRaw),complete_forward_proof:forward.proof,complete_reverse_proof:reverse.proof,complete_seven_function_delta:delta,complete_input_function_order:D.aggregate_order,complete_output_function_order:order,complete_checks:checks,all_complete_map_returns_reconstructable:true,actual_native:false,actual_Torch:false,full_graph_qualified:false};
  const NextD={...D,model:M,aggregate_order:order,checks:D.checks.concat(checks),check_count:D.check_count+checks.length};
  return {D:NextD,R:NextR,proof};
 }
 return {derive};
}
