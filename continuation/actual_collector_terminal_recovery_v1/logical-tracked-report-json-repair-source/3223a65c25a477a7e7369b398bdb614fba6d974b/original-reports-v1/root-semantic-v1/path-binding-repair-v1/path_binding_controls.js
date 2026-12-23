"use strict";
async function runOriginal123PathBindingControls(H, verifierRaw, inputs, knownCommit, knownEntries, bodyByBlob) {
 const bind=Function(verifierRaw+";return bindOriginal123SourceCheckout")();
 const clone=x=>JSON.parse(JSON.stringify(x));
 const specifications=[
  {name:"original-nonexistent-logical-source-input-path-refused-before-any-read",kind:"old_path",error:"fixed original source path logical_input",counts:[0,0,0]},
  {name:"changed-original-source-tree-refused-before-any-read",kind:"declared_tree",error:"fixed original checkout tree",counts:[0,0,0]},
  {name:"wrong-blob-at-correct-original-tree-path-refused",kind:"tree_entry",error:"whole immutable source tree entry logical_input",counts:[0,1,1]},
  {name:"changed-complete-source-body-refused-after-exact-tree-binding",kind:"body",error:"whole checkout-bound source body logical_input",counts:[1,1,1]}
 ];
 const rows=[];
 for(const s of specifications){
  const I=clone(inputs),calls={body_reads:0,commit_reads:0,tree_path_reads:0};
  if(s.kind==="old_path")I.logical_input.path=I.logical_input.path.replace(/fixture-input\.json$/,"source-input.json");
  if(s.kind==="declared_tree")I.source_checkout.tree="0".repeat(40);
  const IO={read:async pin=>{calls.body_reads++;if(!Object.hasOwn(bodyByBlob,pin.blob_sha))throw Error("unexpected source-body request");return bodyByBlob[pin.blob_sha]+(s.kind==="body"?"\n":"");}};
  const Git={getJSON:async endpoint=>{calls.commit_reads++;if(endpoint!=="/git/commits/"+inputs.source_checkout.commit)throw Error("unexpected commit endpoint");return clone(knownCommit);},
   readPath:async(tree,path)=>{calls.tree_path_reads++;if(tree!==inputs.source_checkout.tree)throw Error("unexpected source tree");const row=knownEntries.find(r=>r.pin.path===path);if(!row)throw Error("unexpected source path");const entry=clone(row.tree_entry);if(s.kind==="tree_entry")entry.sha="0".repeat(40);return entry;}};
  let failure=null;try{await bind(H,IO,Git,I);}catch(error){failure=error;}
  if(!failure||failure.message!=="original123 checkout binding: "+s.error)throw Error("expected exact refusal missing: "+s.name);
  if(JSON.stringify([calls.body_reads,calls.commit_reads,calls.tree_path_reads])!==JSON.stringify(s.counts))throw Error("wrong refusal boundary: "+s.name);
  rows.push({name:s.name,status:"PASS",complete_error:failure.message,fixture_calls:calls,production_network_calls:0});
 }
 return {schema:"heptatorch.original123.source-checkout-path-repair.hosted-controls.v1",status:"PASS_FOUR_EXACT_PATH_TREE_AND_BODY_REFUSALS",controls:rows,control_count:rows.length,hosted_JavaScript_executed:true,local_immutable_source_fixtures_only:true,actual_CPython:false,actual_native:false,artifact_GETs:0,storage_GETs:0,log_GETs:0,CI_triggers:0,ref_mutations:0};
}
