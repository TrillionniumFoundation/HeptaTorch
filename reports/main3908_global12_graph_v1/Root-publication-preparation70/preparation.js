async function prepareGlobal12GraphPublication70(P,graph,io,materialize,tools,state,U,G){
"use strict";
const need=(ok,label)=>{if(!ok)throw Error("Global12 exact publication preparation: "+label);};
const hex40=s=>typeof s==="string"&&/^[0-9a-f]{40}$/.test(s);
const pin=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
need(P&&P.schema==="heptatorch.Global12.Root70.publication-preparation-input.v1","explicit preparation input");
need(typeof P.execution_id==="string"&&/^global12-graph-[a-z0-9][a-z0-9._-]{0,47}$/.test(P.execution_id),"one explicit new scope");
need(["capture","postproof","final-tail"].includes(P.kind),"one permitted bounded graph phase");
need(hex40(P.parent)&&hex40(P.parent_tree)&&typeof P.namespace==="string"&&P.namespace.length>0&&typeof P.publisher_namespace==="string"&&P.publisher_namespace.length>0,"fixed complete Root publication coordinates");
need(graph&&typeof graph.closure==="function"&&typeof graph.persist==="function"&&io&&typeof io.publish==="function"&&typeof io.read==="function"&&typeof io.audit==="function","original complete graph and IO interfaces");
need(typeof materialize==="function"&&state&&typeof state.get==="function"&&typeof state.set==="function","original exact directory materializer and synchronous Root state");
need(state.get(P.namespace+":entered")===undefined,"no automatic retry of a previous preparation");
const prefix="reports/main3908_global12_graph_v1/actual/"+P.execution_id,allowed=["capture","postproof","final-tail"].slice(0,["capture","postproof","final-tail"].indexOf(P.kind)+1);
const closure=graph.closure(P.root);
need(Array.isArray(closure)&&closure.length>0&&new Set(closure.map(r=>r.pin.blob_sha)).size===closure.length,"complete unique original graph closure");
const known=new Map();
for(const row of closure){
 const id={blob_sha:G(row.raw,U),...U.identity(row.raw)};
 need(typeof row.raw==="string"&&Number.isSafeInteger(row.pin.bytes)&&row.pin.bytes<=675000&&same(id,pin(row.pin)),"complete bounded physical graph identity");
 known.set(row.pin.blob_sha,pin(row.pin));
}
state.set(P.namespace+":entered",{input:P,complete_closure_pins:[...known.values()],original_stage_calls:0,ref_calls:0,automatic_retry:false});
let durable=null,tree=null;
try{
 durable=await graph.persist(P.root,prefix+"/"+P.kind,
  async(path,raw,expected)=>{const fixed=known.get(expected.blob_sha);need(fixed&&same(pin(expected),fixed)&&path===prefix+"/"+P.kind+"/objects/"+fixed.blob_sha+".json"&&same({blob_sha:G(raw,U),...U.identity(raw)},fixed),"exact original new graph path and body");return await io.publish(path,raw,expected);},
  async(expected,label)=>{need(known.has(expected.blob_sha)&&same(pin(expected),known.get(expected.blob_sha)),"only complete original graph body readback");return await io.read(expected,label);}
 );
 state.set(P.namespace+":complete-graph-storage",durable);
 need(durable.all_complete_objects_remote_readback===true&&durable.complete_logical_readback_reconstruction?.complete_logical_reconstruction===true&&durable.complete_object_count===closure.length&&same(durable.complete_objects,closure.map(r=>pin(r.pin))),"complete logical reconstruction with exact full closure");
 need(Array.isArray(durable.rows)&&durable.rows.length>0&&new Set(durable.rows.map(r=>r.path)).size===durable.rows.length,"explicit nonempty unique original pending publication roster");
 for(const row of durable.rows)need(same(pin(row),known.get(row.blob_sha))&&allowed.some(kind=>row.path===prefix+"/"+kind+"/objects/"+row.blob_sha+".json"),"pending rows retain exact previously stored phase paths");
 tree=await materialize({namespace:P.namespace+":exact-trees",parent:P.parent,parent_tree:P.parent_tree,branch:"hia/continuation-20261215",files:durable.rows},tools,state,U,G);
 state.set(P.namespace+":complete-tree-preparation",tree);
 need(tree.status==="PASS_EXACT_KNOWN_DIRECTORIES_MATERIALIZED_AND_WHOLE_READ_BACK"&&tree.parent===P.parent&&tree.parent_tree===P.parent_tree&&tree.branch==="hia/continuation-20261215"&&same(tree.complete_roster,durable.rows)&&tree.commit_calls===0&&tree.ref_calls===0&&hex40(tree.tree),"exact prepared directories without publication or original-stage calls");
 need(Array.isArray(tree.complete_nodes)&&tree.complete_nodes.length>0,"complete immutable tree GET responses required");
 for(const row of tree.complete_nodes){
  need(hex40(row.sha)&&row.data?.sha===row.sha&&row.data.truncated===false&&Array.isArray(row.data.tree)&&typeof row.raw==="string"&&same({blob_sha:G(row.raw,U),...U.identity(row.raw)},pin(row.pin)),"complete original immutable tree response");
  const key=P.publisher_namespace+":nodes:node:"+row.sha,prior=state.get(key);
  need(prior===undefined||prior.raw===row.raw,"never replace a different prior node response");
  state.set(key,{raw:row.raw,data:row.data,pin:row.pin,request:row.request,response:row.response,source_read_origin:{kind:"whole immutable GET already performed by exact directory materializer",namespace:P.namespace+":exact-trees",original_request:row.request}});
 }
 const result={schema:"heptatorch.Global12.Root70.complete-publication-preparation.v1",status:"PASS_COMPLETE_GRAPH_AND_EXACT_DIRECTORIES_PREPARED_PUBLISHER_STILL_REQUIRED",input:P,complete_original_closure_pins:closure.map(r=>pin(r.pin)),complete_graph_storage:durable,complete_original_storage_IO:io.audit(),complete_directory_materialization:tree,publisher_cache_namespace:P.publisher_namespace,original_publisher_unchanged:true,publisher_actual_tree_and_nonforce_CAS_still_required:true,original_stage_calls:0,actual_payload_reads:0,commit_calls:0,ref_calls:0,qualification_granted:false,automatic_retry:false};
 state.set(P.namespace+":complete-result",result);return result;
}catch(error){
 const diagnostics={type:error===null?"null":typeof error,name:error?.name??null,message:error?.message??null,stack:error?.stack??null};
 state.set(P.namespace+":stopped",{schema:"heptatorch.Global12.Root70.stopped-publication-preparation.v1",input:P,diagnostics,full_arbitrary_thrown_value_capture_claimed:false,complete_graph_storage:durable,complete_directory_materialization:tree,complete_original_storage_IO:io.audit(),original_stage_calls:0,commit_calls:0,ref_calls:0,automatic_retry:false});
 throw error;
}
}
