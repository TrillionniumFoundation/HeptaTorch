async function publishExactMaterializedTree106(P,tools,state,U,G,readTreeFactory,checkDelta){
"use strict";
const repo="TrillionniumFoundation/HeptaTorch",base="https://api.github.com/repos/"+repo,ns=P.namespace,events=[];
const need=(v,m)=>{if(!v)throw Error("exact materialized publication: "+m);},sha=x=>typeof x==="string"&&/^[0-9a-f]{40}$/.test(x);
need(P.branch==="hia/continuation-20261215"&&sha(P.parent)&&sha(P.parent_tree)&&sha(P.tree),"fixed exact publication tuple");
need(P.materialization.status==="PASS_EXACT_KNOWN_DIRECTORIES_MATERIALIZED_AND_WHOLE_READ_BACK"&&P.materialization.tree===P.tree&&P.materialization.parent===P.parent&&P.materialization.parent_tree===P.parent_tree,"whole successful materialization");
need(JSON.stringify(P.materialization.complete_roster)===JSON.stringify(P.files),"entire published file roster equals materialized roster");
need(typeof P.message==="string"&&P.message.length>0&&Array.isArray(P.files)&&P.files.length>0,"exact message and files");
need(state.get(ns+":started")===undefined,"no replay of publication invocation");
state.set(ns+":started",{parent:P.parent,parent_tree:P.parent_tree,tree:P.tree,branch:P.branch,files:P.files,message:P.message,tree_CREATE_calls:0,automatic_retry:false});
async function call(name,args){
 const e={ordinal:events.length,tool:name,complete_request:args,return_present:false,throw_present:false};events.push(e);state.set(ns+":complete-calls",events);
 try{const r=await tools[name](args);e.return_present=true;e.complete_response=r;state.set(ns+":complete-calls",events);return r;}catch(error){e.throw_present=true;e.original_error={name:error?.name,message:error?.message,stack:error?.stack};state.set(ns+":complete-calls",events);throw error;}
}
function parse(r,label){need(!r?.isError&&typeof r?.structuredContent?.content==="string","whole "+label);return JSON.parse(r.structuredContent.content);}
const wrapped={mcp__codex_apps__github_fetch:a=>call("mcp__codex_apps__github_fetch",a)},readTree=readTreeFactory(wrapped,state,U,G,ns+":nodes");
let commit=null,delta=null;
try{
 const parent=parse(await call("mcp__codex_apps__github_fetch",{url:base+"/git/commits/"+P.parent}),"parent commit");
 need(parent.sha===P.parent&&parent.tree?.sha===P.parent_tree,"whole parent commit owns original tree");
 const ref=parse(await call("mcp__codex_apps__github_fetch",{url:base+"/git/ref/heads/"+P.branch}),"initial branch");
 need(ref.ref==="refs/heads/"+P.branch&&ref.object?.type==="commit"&&ref.object.sha===P.parent,"exact expected initial branch");
 delta=await checkDelta({parent_tree:P.parent_tree,current_tree:P.tree,files:P.files,require_all_paths_new:false},readTree);
 need(delta.status==="PASS_EXACT_REQUESTED_TREE_DELTA","complete all-path beforeimage and afterimage review");
 state.set(ns+":complete-precommit-tree-review",delta);
 const created=await call("mcp__codex_apps__github_create_commit",{repository_full_name:repo,parent_sha:P.parent,tree_sha:P.tree,message:P.message});
 need(!created?.isError&&sha(created?.structuredContent?.sha),"known single commit creation; unknown stops");
 commit=created.structuredContent.sha;
 const complete=parse(await call("mcp__codex_apps__github_fetch",{url:base+"/git/commits/"+commit}),"created commit");
 need(complete.sha===commit&&complete.tree?.sha===P.tree&&complete.parents?.length===1&&complete.parents[0].sha===P.parent&&complete.message===P.message,"whole created commit parent/tree/message");
 state.set(ns+":complete-created-commit",complete);
 const moved=await call("mcp__codex_apps__github_update_ref",{repository_full_name:repo,branch_name:P.branch,expected_sha:P.parent,force:false,sha:commit});
 need(!moved?.isError&&moved?.structuredContent?.success===true,"known normal compare-and-swap ref result; unknown stops");
 const post=parse(await call("mcp__codex_apps__github_fetch",{url:base+"/git/ref/heads/"+P.branch}),"post-publication branch");
 need(post.ref==="refs/heads/"+P.branch&&post.object?.type==="commit"&&post.object.sha===commit,"whole exact final branch");
 const proof={schema:"heptatorch.root106.exact-materialized-tree-publication.v1",status:"PASS_PUBLISHED_AND_COMPLETE_TREE_VERIFIED",parent:P.parent,parent_tree:P.parent_tree,commit,tree:P.tree,branch:P.branch,message:P.message,complete_roster:P.files,complete_tree_review:delta,complete_created_commit:complete,complete_tool_calls:events,tree_CREATE_calls:0,commit_CREATE_calls:1,ref_CAS_calls:1,force:false,all_unrequested_subtrees_preserved:true,Root_head_advanced_only_after_full_ref_readback:true,automatic_retry:false};
 state.set(ns+":complete-publication-proof",proof);state.set("dev_head",commit);state.set("dev_tree",P.tree);return proof;
}catch(error){state.set(ns+":complete-failure",{status:"STOPPED_NO_AUTOMATIC_RETRY",parent:P.parent,parent_tree:P.parent_tree,tree:P.tree,commit,delta,complete_tool_calls:events,error:{name:error?.name,message:error?.message,stack:error?.stack},Root_head_not_advanced:true});throw error;}
}