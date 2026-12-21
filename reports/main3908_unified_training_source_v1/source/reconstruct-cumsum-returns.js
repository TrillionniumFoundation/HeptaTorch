"use strict";
function createUnifiedCumsumReturnRecipe(U,T) {
 function need(v,m){if(!v)throw Error(m);}
 function same(a,b){return a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;}
 function reconstruct(parentAggregate,aggregatePin,patchRaw,patchPin,proofRaw,proofPin,direction){
  need(same(U.identity(parentAggregate),aggregatePin)&&same(U.identity(patchRaw),patchPin)&&same(U.identity(proofRaw),proofPin),"complete recipe original inputs");
  need(direction==="forward"||direction==="reverse","explicit return direction");
  const P=JSON.parse(patchRaw),proof=JSON.parse(proofRaw),parsed=T.parse(parentAggregate,false),functions={};
  need(parsed.rows.length===3956&&parsed.rows.every(r=>!r.external),"complete original3956 aggregate");
  for(const r of parsed.rows)functions[r.name]=parentAggregate.slice(r.offset,r.end);
  need(JSON.stringify(Object.keys(functions))===JSON.stringify(proof.complete_input_function_order),"complete original function insertion order");
  for(const r of P.replacements){need(functions[r.name]===r.unified_before,"complete replacement input "+r.name);if(direction==="forward")functions[r.name]=r.merged_after;}
  for(const a of P.additions){need(!Object.hasOwn(functions,a.name),"added helper initially absent "+a.name);if(direction==="forward")functions[a.name]=a.complete_body;}
  need(JSON.stringify(Object.keys(functions))===JSON.stringify(direction==="forward"?proof.complete_output_function_order:proof.complete_input_function_order),"complete output insertion order");
  return JSON.stringify({functions,proof:direction==="forward"?proof.complete_forward_proof:proof.complete_reverse_proof})+"\n";
 }
 return {reconstruct};
}
