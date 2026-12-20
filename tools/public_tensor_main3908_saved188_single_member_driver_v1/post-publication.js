function createTensor188PostPublicationProof(S,J){
"use strict";
const need=(v,m)=>{if(!v)throw Error("Tensor188 original publication proof: "+m);};
function parse(event){need(event&&event.tool==="mcp__codex_apps__github_fetch"&&event.return_present===true&&event.throw_present===false&&event.complete_response?.isError===false,"complete original successful Git read");const s=event.complete_response.structuredContent;need(s&&typeof s.content==="string"&&s.structuredContent?.content===s.content,"both complete original response text fields");const p=J(s.content);need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected&&p.stats.all_unsafe_numeric_lexemes_preserved,"lossless whole official response");return p.value;}
function derive(proof,checkpoint,index){
 need(proof&&proof.schema==="heptatorch.Root.bounded-publication.v2"&&proof.status==="PASS_PUBLISHED_AND_COMPLETE_TREE_VERIFIED"&&proof.Root_head_advanced_after_full_ref_readback===true&&proof.all_unrelated_tree_branches_preserved===true&&proof.complete_tree_review.status==="PASS_EXACT_REQUESTED_TREE_DELTA","entire successful original publisher proof");
 need(checkpoint.path.endsWith("/checkpoint.json")&&index.path===checkpoint.path.replace(/checkpoint.json$/,"complete-index.json"),"same complete member directory");
 for(const row of [checkpoint,index])need(proof.complete_roster.some(x=>S.eq(x,row)),"whole expected path/identity is in complete original roster");
 const directory=checkpoint.path.slice(0,-"/checkpoint.json".length),nodes=new Map(proof.complete_tree_review.complete_compared_nodes.map(x=>[x.sha,x.complete_direct_entries]));
 let sha=proof.tree;
 for(const name of directory.split("/")){const entries=nodes.get(sha);need(entries,"complete bound ancestor node");const hits=entries.filter(x=>x.path===name);need(hits.length===1&&hits[0].type==="tree","one original directory ancestor");sha=hits[0].sha;}
 const events=proof.complete_tool_calls,base="https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/";
 need(Array.isArray(events)&&events.every((e,i)=>e.ordinal===i),"entire ordered original publisher tool journal");
 function select(url,predicate){const matches=events.filter(e=>e.tool==="mcp__codex_apps__github_fetch"&&e.complete_request?.url===url&&e.return_present===true&&e.throw_present===false&&e.complete_response?.isError===false).filter(e=>predicate(parse(e)));need(matches.length===1,"one complete exact original official observation "+url);return matches[0];}
 const tree=select(base+"trees/"+sha,v=>v.sha===sha&&v.truncated===false&&Array.isArray(v.tree)&&[checkpoint,index].every(r=>v.tree.some(x=>x.path===r.path.split("/").pop()&&x.mode==="100644"&&x.type==="blob"&&x.sha===r.blob_sha&&x.size===r.bytes)));
 const commit=select(base+"commits/"+proof.commit,v=>v.sha===proof.commit&&v.tree?.sha===proof.tree&&v.parents?.length===1&&v.parents[0].sha===proof.parent);
 const post=select(base+"ref/heads/"+proof.branch,v=>v.ref==="refs/heads/"+proof.branch&&v.object?.type==="commit"&&v.object.sha===proof.commit);
 need(tree.ordinal<commit.ordinal&&commit.ordinal<post.ordinal,"original directory/commit/post-ref order");
 return{schema:"heptatorch.public.tensor3908.member-post-publication-path-receipt.v1",status:"PASS_FROM_COMPLETE_ORIGINAL_ROOT_PUBLICATION_RESULT",source:"Root complete bounded publisher result retained after the original commit, exact tree delta and post-ref readback",commit:proof.commit,tree:proof.tree,parent:proof.parent,parent_tree:proof.parent_tree,branch:proof.branch,original_publisher_status:proof.status,checkpoint,complete_index:index,all_original_published_files:proof.complete_roster,complete_original_selected_official_tool_events:[{kind:"complete-official-member-directory-response",event:tree},{kind:"complete-official-commit-response",event:commit},{kind:"complete-official-post-ref-response",event:post}],complete_original_tree_delta_status:proof.complete_tree_review.status,original_root_head_advanced_after_full_ref_readback:true,original_all_unrelated_tree_branches_preserved:true,derived_after_publication:true,new_actual_member_invocations:0,original_tool_calls_repeated:0,original_g16_244_outcome:"UNKNOWN"};
}
return Object.freeze({derive});
}
