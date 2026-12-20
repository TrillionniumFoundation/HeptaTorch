async function reviewBoundedPublisherIndependentSource(I,U,G,capture){
"use strict";
const checks=[],sha=x=>typeof x==="string"&&/^[0-9a-f]{40}$/.test(x),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function need(x,m){if(!x){const e=Error("Bounded publisher independent SOURCE: "+m);e.complete_checks=checks.slice();throw e;}checks.push(m);}
function exact(raw,pin,label){const p=U.identity(raw);need(typeof raw==="string"&&p.bytes===pin.bytes&&p.sha256===pin.sha256&&G(raw)===pin.blob_sha,"complete source/raw identity "+label);}
need(I&&I.schema==="heptatorch.Root.bounded-publisher-peer-fixed-material.v1"&&typeof capture==="function","fixed complete input and pre-comparison capture");
for(const row of I.complete_sources)exact(row.raw,row.pin,row.label);
const sources=new Map(I.complete_sources.map(r=>[r.label,r]));need(sources.size===I.complete_sources.length,"unique source labels");
const source=label=>{need(sources.has(label),"required source "+label);return sources.get(label).raw;};
const publisher=source("publisher"),original=source("original_helper"),tree=source("tree_helper"),rootReady=JSON.parse(source("root_ready"));
const A=new Function(publisher+";return {checkCompleteTreeDelta26,lookupGitTreePath26,createCompleteGitNodeReader26,publishRootBounded26,ORIGINAL_SOURCE};")();
const B=new Function(tree+";return {checkCompleteTreeDelta26,lookupGitTreePath26,createCompleteGitNodeReader26};")();
need(A.ORIGINAL_SOURCE===original&&U.identity(original).bytes===2794,"entire historical publisher body preserved exactly");
need(publisher.startsWith(tree)&&publisher.slice(tree.length).startsWith("\nconst ORIGINAL_SOURCE="),"entire6170-byte tree helper remains identical prefix");
for(const name of Object.keys(B))need(String(A[name])===String(B[name]),"complete embedded original function equality "+name);
need(rootReady.status==="SOURCE_FROZEN_INDEPENDENT_CONTROLS_PENDING"&&rootReady.SOURCE_controls_executed===false&&rootReady.actual_publication_calls===0,"author pending SOURCE history retained");
need(rootReady.original_post_ref_response_recovered===false&&rootReady.new_readonly_proof===true,"new saved-node proof never relabels missing original post-ref response");
need(rootReady.real_verified_cold_publication==="468cce1edf13fe70ecd07cc40187f7d46d2bcaac"&&rootReady.real_parent==="a853f816ebaea07fd8140d5e0cda7f036d9d413c","fixed real Cold publication provenance");
for(const [field,label]of[["source","publisher"],["whole_tree_reviewer","tree_helper"],["complete_original_publisher","original_helper"],["whole_blob_reader","whole_reader"]])need(same(rootReady[field],sources.get(label).pin),"author complete source pin "+field);
need(rootReady.files.length===8,"all8 author source/proof bodies kept");
for(const row of rootReady.files){const found=I.complete_sources.filter(s=>s.pin.blob_sha===row.blob_sha);need(found.length===1&&found[0].pin.bytes===row.bytes&&found[0].pin.sha256===row.sha256,"every author file complete bound "+row.path);}
const clauses=[
["single guard checked before claim",'need(state.get(guard)===undefined,"no prior publication invocation");'],
["explicit no retry initial claim",'status:"CLAIMED_BEFORE_WRITES"'],
["parent actual commit owns base",'parent.sha===P.parent&&parent.tree?.sha===P.parent_tree'],
["complete before blob mode and extent",'actual.mode==="100644"&&actual.sha===row.before.blob_sha&&actual.size===row.before.bytes'],
["unbound existing target cannot change",'"unbound existing target unchanged "+row.path'],
["tree next base sequential",'args.base_tree_sha===expectedTree'],
["entire tree verified before create commit",'delta=await checkCompleteTreeDelta26('],
["full new commit response reread",'url:base+"/git/commits/"+candidateCommit'],
["created commit exact one parent and message",'complete.parents?.length===1&&complete.parents[0].sha===P.parent&&complete.message===P.message'],
["nonforce CAS original parent",'args.expected_sha===P.parent&&args.force===false&&args.sha===candidateCommit'],
["both ref reads exact branch identity",'value.ref==="refs/heads/"+P.branch&&value.object?.type==="commit"'],
["postref requires whole helper verification",'result.ref_verified===true&&postRefVerified&&refReadCount===2'],
["deferred local head write",'if(k==="dev_head"){deferredHead=v;return;}'],
["deferred local tree write",'if(k==="dev_tree"){deferredTree=v;return;}'],
["preserve null/undefined thrown value",'original_throw_type:e===null?"null":typeof e'],
["capture complete original tool response",'event.complete_response=value'],
["capture complete original tool exception",'event.complete_original_throw=snapshotError(e)'],
["unknown outcome stop without retry",'status:"STOPPED_INSPECT_ORIGINAL_OUTCOME_DO_NOT_RETRY"'],
["only complete nonrecursive nodes",'data.truncated===false&&Array.isArray(data.tree)'],
["all unrequested entries exact identity",'need(equal(a,b),"unrequested tree entry changed "+path)'],
["whole requested set reached",'seen.size===wanted.size&&[...wanted.keys()].every(p=>seen.has(p))'],
["unchanged subtree identity scope",'recursive_flat_listing_claimed:false'],
["original128 bounded batch",'at+=128'],
["original65536 byte request cap",'request_bytes>65536']
];
const wholeSearch=publisher+"\n"+original;
for(const [label,literal]of clauses)need(wholeSearch.includes(literal),"complete reviewed source clause "+label);
const pub=String(A.publishRootBounded26);
need(pub.indexOf('state.set(guard,{status:"CLAIMED_BEFORE_WRITES"')<pub.indexOf("const parent=parse(await"),"claim before first source-tool read");
need(pub.indexOf("delta=await checkCompleteTreeDelta26(")<pub.indexOf('call("mcp__codex_apps__github_create_commit",args)'),"all affected ancestors reviewed before commit mutation");
need(pub.indexOf('"complete post-ref proof before advancing Root state"')<pub.indexOf('state.set("dev_head",candidateCommit)'),"full post-ref proof before local head update");
need(pub.indexOf('state.set(ns+":complete-publication-proof",proof)')<pub.indexOf('state.set("dev_head",candidateCommit)'),"complete publication proof saved before advancing local state");
need(original.includes('const U=new Function(load("identityCode"))();')&&source("identity")===I.identity_code,"historical state identityCode dependency explicitly preserved and seeded");
need(!tree.includes("?recursive")&&!tree.includes("recursive=true"),"node reader never requests a recursive flat tree");
const manifest=JSON.parse(source("cold_manifest"));let raw="";
need(manifest.logical_aggregate_created===false&&manifest.parts.length===2,"original Cold proof uses exact two saved parts, no aggregate GET");
for(let i=0;i<manifest.parts.length;i++){const row=manifest.parts[i],part=source("cold_part_"+i);need(row.ordinal===i&&row.byte_offset===U.identity(raw).bytes&&row.character_offset===raw.length&&row.character_end===raw.length+part.length,"contiguous complete Cold proof part "+i);exact(part,row,"Cold part "+i);raw+=part;}
exact(raw,manifest.whole,"complete reconstructed Cold proof");
need(same(manifest.whole,rootReady.complete_real_readonly_proof),"Root Ready complete Cold proof binding");
const proof=JSON.parse(raw);need(proof.requested_files===43&&proof.changed_files===43&&proof.compared_complete_nodes===14&&proof.complete_unchanged_entries_or_subtrees.length===1529,"real whole43/14/1529 population");
need(proof.parent_tree==="636c1031982878a94d198dbcfe8bb340cc5bac11"&&proof.current_tree==="5b6d3de1a01175a73aa71d19a9a3015fefc9e3ae","real Cold exact parent/current tree identities");
need(proof.recursive_flat_listing_claimed===false&&proof.mutations===0&&proof.all_unrequested_branches_identical===true,"saved proof only bounded readonly delta");
const nodes=new Map();
for(const n of proof.complete_compared_nodes){need(sha(n.sha)&&!nodes.has(n.sha)&&Array.isArray(n.complete_direct_entries),"unique complete saved node "+n.sha);const entries=new Map();for(const e of n.complete_direct_entries){need(typeof e.path==="string"&&!e.path.includes("/")&&!entries.has(e.path)&&sha(e.sha)&&["blob","tree","commit"].includes(e.type),"whole direct entry "+n.sha+"/"+e.path);entries.set(e.path,e);}nodes.set(n.sha,entries);}
const wanted=new Map(proof.complete_requested_files.map(x=>[x.path,x])),seen=new Set(),retained=[],changes=[],used=new Set();
need(wanted.size===43,"43 unique requested real paths");
function entries(shaValue){if(shaValue===null)return new Map();need(nodes.has(shaValue),"every affected ancestor comes from complete saved node "+shaValue);used.add(shaValue);return nodes.get(shaValue);}
function walk(aSHA,bSHA,prefix){
 const a=entries(aSHA),b=entries(bSHA),names=new Set([...a.keys(),...b.keys()]);
 for(const n of names){
  const path=prefix?prefix+"/"+n:n,old=a.get(n),now=b.get(n),expected=wanted.get(path);
  if(expected){need(!old&&now?.type==="blob"&&now.mode==="100644"&&now.sha===expected.blob_sha&&now.size===expected.bytes,"exact requested new full file "+path);seen.add(path);changes.push({path,before:null,after:now,changed:true});}
  else if([...wanted.keys()].some(k=>k.startsWith(path+"/"))){need(now?.type==="tree"&&(!old||old.type==="tree"),"complete affected directory "+path);walk(old?.sha??null,now.sha,path);}
  else{need(!!old&&!!now&&same(old,now),"entire unchanged direct entry or subtree "+path);retained.push({path,type:old.type,mode:old.mode,sha:old.sha,...(old.size===undefined?{}:{size:old.size})});}
 }
}
walk(proof.parent_tree,proof.current_tree,"");
need(seen.size===43&&used.size===14&&same(changes,proof.complete_requested_paths)&&same(retained,proof.complete_unchanged_entries_or_subtrees),"independent full traversal equals all stored paths and1529 retained identities");
const rereadCalls=[];
const replay=await A.checkCompleteTreeDelta26({parent_tree:proof.parent_tree,current_tree:proof.current_tree,files:proof.complete_requested_files,require_all_paths_new:true},async s=>{rereadCalls.push(s);const m=nodes.get(s);need(!!m,"saved-only helper node "+s);return{sha:s,truncated:false,tree:[...m.values()]};});
const replayRaw=JSON.stringify(replay,null,2)+"\n";await capture("complete-saved-Cold-tree-replay",replayRaw);
need(replayRaw===raw&&rereadCalls.length===14&&new Set(rereadCalls).size===14,"complete928046-byte Root proof exactly replays from14 saved whole nodes");
const cm=JSON.parse(source("controls_manifest"));let cr="";
need(cm.logical_aggregate_created===false&&cm.parts.length===2,"complete NON_NATIVE controls retained in two exact parts");
for(let i=0;i<cm.parts.length;i++){const p=cm.parts[i],s=source("controls_part_"+i);need(p.ordinal===i&&p.byte_offset===U.identity(cr).bytes&&p.character_offset===cr.length&&p.character_end===cr.length+s.length,"contiguous NON_NATIVE output part "+i);exact(s,p,"NON_NATIVE output part "+i);cr+=s;}exact(cr,cm.whole,"whole NON_NATIVE controls");
const controls=JSON.parse(cr),projection=JSON.parse(source("control_projection"));
need(controls.status==="PASS_EXPLICIT_NON_NATIVE_API_CONTROLS_ONLY"&&controls.checks===169&&controls.complete_checks.length===169&&controls.case_count===25&&controls.complete_cases.length===25,"169 complete checks/25 explicit NON_NATIVE cases");
need(controls.actual_external_tool_calls===0&&controls.actual_ref_mutations===0&&controls.actual_publication_qualified===false,"NON_NATIVE controls do not claim actual publication");
need(same(projection.complete_comparison_projection,controls.complete_comparison_projection)&&same(projection.complete_checks,controls.complete_checks),"deterministic projection does not discard full original capture");
const cases=[];
for(const c of controls.complete_cases){
 need(c.explicit_NON_NATIVE===true&&c.actual_external_tools===0&&c.actual_ref_mutations===0,"explicit synthetic scope "+c.name);
 need(c.returned!==c.thrown&&Array.isArray(c.complete_fake_API_calls)&&Array.isArray(c.complete_state_write_observations),"complete original return-or-throw capture "+c.name);
 for(const event of c.complete_fake_API_calls){need(event.returned!==event.thrown&&["fetch","create_tree","create_commit","update_ref"].includes(event.tool),"complete one tool response-or-throw "+c.name+"/"+event.ordinal);if(event.tool==="update_ref")need(event.complete_request.expected_sha===c.complete_input.parent&&event.complete_request.force===false,"nonforce expected-parent request "+c.name);if(event.tool==="fetch")need(!event.complete_request.url.includes("?"),"complete nonrecursive fake read "+c.name);}
 const writes=c.complete_state_write_observations.filter(x=>x.key==="dev_head"||x.key==="dev_tree");
 if(c.returned){need(writes.length===2&&writes.every(w=>w.post_ref_body_returned&&w.ref_reads===2),"successful Root state requires final ref read "+c.name);need(c.complete_publication_return.complete_roster.length===c.complete_input.files.length,"full successful file roster "+c.name);}
 else need(writes.length===0&&c.complete_root_head_after===c.complete_input.parent&&c.complete_root_tree_after===c.complete_input.parent_tree,"failure never advances Root head "+c.name);
 if(c.name==="null-tool-throw")need(c.complete_original_error.type==="null"&&c.complete_guard.complete_original_error.original_value===null,"full original null throw retained");
 if(c.complete_duplicate_observation)need(c.complete_duplicate_observation.threw&&c.complete_duplicate_observation.additional_fake_tool_calls===0,"duplicate invokes no API "+c.name);
 cases.push({name:c.name,identity:U.identity(JSON.stringify(c,null,2)+"\n"),returned:c.returned,guard_status:c.complete_guard.status,tree_calls:c.tree_mutation_calls,commit_calls:c.commit_mutation_calls,ref_calls:c.ref_mutation_calls});
}
need(controls.complete_cases.find(c=>c.name==="missing-identityCode").tree_mutation_calls===0,"missing original identity dependency refuses before first tree write");
const out={schema:"heptatorch.Root.bounded-publisher-independent-source-review.v1",status:"PASS_LIMITED_COMPLETE_SOURCE_AND_SAVED_TREE_PLUS_NON_NATIVE_API_REVIEW",checks:checks.length,complete_checks:checks,complete_source_bindings:I.complete_sources.map(r=>({label:r.label,...r.pin})),original_helper_unchanged:true,complete_original_helper_bytes:2794,complete_tree_helper_unchanged:true,production_changed:false,confirmed_production_blockers:[],saved_Cold_proof:{publication:rootReady.real_verified_cold_publication,parent_publication:rootReady.real_parent,...manifest.whole,requested_files:43,compared_nodes:14,unchanged_entries_or_subtrees:1529,complete_node_read_order:rereadCalls,original_post_ref_response_recovered:false,new_readonly_proof:true,recursive_flat_listing_claimed:false},complete_NON_NATIVE_case_review:cases,NON_NATIVE_controls:{complete_output:cm.whole,case_count:25,checks:169,projection_identity:U.identity(source("control_projection")),original_Error_stacks_kept:true,cross_invocation_stack_byte_equality_claimed:false},operational_preconditions:{state_get_set_synchronous:true,identityCode_exact_original_source_required:sources.get("identity").pin,caller_supplies_preverified_complete_blob_rows:true,unexpected_source_or_mutation_outcome_requires_readonly_recovery:true},limitations:["No actual Git publication or remote ref mutation was executed.","The prior Cold proof is replayed only from saved complete affected nodes; unchanged subtrees are bound by exact Git identities, not recursively flattened.","A missing identityCode rejects before any tree mutation; successful caller state must seed the original verified2494-byte code.","State-storage callbacks are synchronous trusted host primitives. These controls cover the requested tool failure/UNKNOWN boundary, not arbitrary failure of the host storage primitive.","The old real publication's lost original post-ref response remains unrecovered."],actual_remote_tree_reads:0,actual_ref_mutations:0,actual_native_calls:0};
await capture("complete-source-review",JSON.stringify(out,null,2)+"\n");return out;
}