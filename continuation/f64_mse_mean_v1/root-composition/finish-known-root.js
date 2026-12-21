async function finishFromKnownRoot107(P,tools,state,U,G,treeIdentity){
"use strict";
const repo="TrillionniumFoundation/HeptaTorch",base="https://api.github.com/repos/"+repo,ns=P.namespace,events=[],nodes=new Map();
const need=(x,m)=>{if(!x)throw Error("known root completion: "+m);},sha=x=>typeof x==="string"&&/^[0-9a-f]{40}$/.test(x);
need(state.get(ns+":started")===undefined,"no invocation replay");
need(P.branch==="hia/continuation-20261215"&&sha(P.parent)&&sha(P.parent_tree),"exact fixed publication");
need(P.prior_failure.parent===P.parent&&P.prior_failure.parent_tree===P.parent_tree,"unchanged original parent");
need(P.known_root.data.truncated===false&&sha(P.known_root.data.sha)&&treeIdentity(P.known_root.data.tree)===P.known_root.data.sha,"whole independently read known intermediate");
state.set(ns+":started",{parent:P.parent,parent_tree:P.parent_tree,known_intermediate:P.known_root.data.sha,files:P.files,original_failed_CREATE_not_replayed:true});
function same(a,b){return !!a&&!!b&&a.path===b.path&&a.mode===b.mode&&a.type===b.type&&a.sha===b.sha&&(a.type!=="blob"||a.size===b.size);}
function addNode(raw,data,request,response,origin){
 need(data.truncated===false&&Array.isArray(data.tree)&&treeIdentity(data.tree)===data.sha,"whole canonical direct node");
 const node={sha:data.sha,raw,data,pin:{blob_sha:G(raw),...U.identity(raw)},request,response,source_read_origin:origin};
 nodes.set(data.sha,node);return node;
}
for(const e of P.prior_failure.complete_tool_calls){
 if(e.tool==="mcp__codex_apps__github_fetch"&&/\/git\/trees\/[0-9a-f]{40}$/.test(e.complete_request.url||"")&&e.return_present&&!e.complete_response?.isError){
  const raw=e.complete_response.structuredContent?.content;need(typeof raw==="string","whole retained immutable node");
  addNode(raw,JSON.parse(raw),e.complete_request,e.complete_response,"complete original successful materializer tree read");
 }
}
addNode(P.known_root.raw,P.known_root.data,P.known_root.request,P.known_root.response,"one independent read-only resolution; original CREATE failure unchanged");
const old=nodes.get(P.parent_tree);need(old,"complete original root beforeimage");
const desired=new Map(old.data.tree.map(e=>[e.path,{...e}])),order=[];
for(const p of P.prior_failure.complete_directory_proofs)if(p.path&&!p.path.includes("/")){
 need(nodes.has(p.after),"whole completed top-level subtree");desired.set(p.path,{path:p.path,mode:"040000",type:"tree",sha:p.after});order.push(p.path);
}
for(const r of P.files)if(!r.path.includes("/")){desired.set(r.path,{path:r.path,mode:r.mode||"100644",type:"blob",sha:r.blob_sha,size:r.bytes});order.push(r.path);}
need(new Set(order).size===order.length,"unique direct root update order");
let current=P.known_root.data.sha,map=new Map(P.known_root.data.tree.map(e=>[e.path,{...e}]));
need(map.size===desired.size,"unchanged complete root population");
for(const [name,e]of map)need(desired.has(name)&&(!order.includes(name)?same(e,desired.get(name)):true),"all unrequested root entries retained");
const forbidden=new Set(P.forbidden_tree_identities||[]),expectedFinal=treeIdentity([...desired.values()]),steps=[];
need(!forbidden.has(expectedFinal),"final exact tree not an unresolved forbidden target");
async function call(name,args){
 const e={ordinal:events.length,tool:name,complete_request:args,return_present:false,throw_present:false};events.push(e);state.set(ns+":complete-calls",events);
 try{const r=await tools[name](args);e.return_present=true;e.complete_response=r;state.set(ns+":complete-calls",events);return r;}
 catch(error){e.throw_present=true;e.error={name:error?.name,message:error?.message,stack:error?.stack};state.set(ns+":complete-calls",events);throw error;}
}
function parse(r,label){need(!r?.isError&&typeof r.structuredContent?.content==="string","complete "+label);return JSON.parse(r.structuredContent.content);}
try{
 const ref=parse(await call("mcp__codex_apps__github_fetch",{url:base+"/git/ref/heads/"+P.branch}),"current ref");
 need(ref.ref==="refs/heads/"+P.branch&&ref.object?.sha===P.parent&&ref.object?.type==="commit","unchanged expected branch before remaining immutable writes");
 for(const name of order){
  const target=desired.get(name);if(same(map.get(name),target))continue;
  const nextMap=new Map(map);nextMap.set(name,{...target});const expected=treeIdentity([...nextMap.values()]);
  need(!forbidden.has(expected)&&expected!==P.known_root.data.sha,"no CREATE of resolved or unresolved prior target");
  const element={path:target.path,mode:target.mode,type:target.type,sha:target.sha};
  const args={repository_full_name:repo,base_tree_sha:current,tree_elements:[element]};
  need(U.identity(JSON.stringify(args)).bytes<=65536,"original bounded one-entry request");
  state.set(ns+":pending-tree",{before:current,expected,complete_request:args,complete_expected_entries:[...nextMap.values()]});
  const created=await call("mcp__codex_apps__github_create_tree",args);
  need(!created?.isError&&created?.structuredContent?.sha===expected,"known exact remaining tree CREATE; unknown stops without retry");
  const readArgs={url:base+"/git/trees/"+expected},response=await call("mcp__codex_apps__github_fetch",readArgs),data=parse(response,"complete new root");
  need(data.sha===expected&&data.tree.length===nextMap.size&&data.tree.every(e=>same(e,nextMap.get(e.path))),"every whole root afterimage");
  addNode(response.structuredContent.content,data,readArgs,response,"complete root continuation readback");
  steps.push({before:current,after:expected,updates:[element],whole_readback:true});current=expected;map=nextMap;
  state.set(ns+":completed-steps",steps);state.set(ns+":last-known-root",nodes.get(current));
 }
 need(current===expectedFinal&&map.size===desired.size&&[...map.values()].every(e=>same(e,desired.get(e.path))),"entire exact final root");
 const result={schema:"heptatorch.root107.complete-tree-after-independent-read.v1",status:"PASS_EXACT_KNOWN_DIRECTORIES_MATERIALIZED_AND_WHOLE_READ_BACK",
 parent:P.parent,parent_tree:P.parent_tree,branch:P.branch,tree:current,complete_roster:P.files,complete_beforeimages:P.prior_failure.complete_beforeimages,
 complete_directory_proofs:[...P.prior_failure.complete_directory_proofs,{path:"",before:P.parent_tree,after:current,known_intermediate:P.known_root.data.sha,complete_steps:steps,unrequested_entries_preserved:true}],
 complete_nodes:[...nodes.values()],complete_tool_calls:events,
 original_failed_materialization:P.prior_failure,independent_read_only_resolution:P.known_root,
 original_CREATE_failure_preserved:true,original_failed_CREATE_replayed:false,known_intermediate_GET_replayed:false,
 original128_entry_and64KiB_request_bounds_preserved:true,commit_calls:0,ref_calls:0,qualification_granted:false,automatic_retry:false};
 state.set(ns+":complete-result",result);return result;
}catch(error){
 state.set(ns+":complete-failure",{status:"STOPPED_NO_RETRY",parent:P.parent,parent_tree:P.parent_tree,current_known_root:current,expected_final:expectedFinal,complete_steps:steps,complete_nodes:[...nodes.values()],complete_tool_calls:events,error:{name:error.name,message:error.message,stack:error.stack},original_CREATE_failure_preserved:true});throw error;
}
}
