async function runBoundedPublisherIndependentNONNative(sourceRaw,identityCode,originalRaw,U,G,capture){
"use strict";
if(typeof capture!=="function")throw Error("complete per-case capture callback required");
const A=new Function(sourceRaw+";return {publishRootBounded26,checkCompleteTreeDelta26,ORIGINAL_SOURCE};")(),checks=[],results=[];
function need(v,m){if(!v){const e=Error("NON_NATIVE bounded-publisher peer: "+m);e.complete_checks=checks.slice();e.completed_cases=results.slice();throw e;}checks.push(m);}
const clone=x=>JSON.parse(JSON.stringify(x)),id=p=>({bytes:p.bytes,sha256:p.sha256});
need(A.ORIGINAL_SOURCE===originalRaw,"entire original2794-byte helper unchanged");
need(U.identity(originalRaw).bytes===2794,"fixed original helper byte extent");
const scenarios=[
{name:"normal-add-and-modify",ok:true,trees:1,commits:1,refs:1},
{name:"130-files-two-batches",ok:true,trees:2,commits:1,refs:1,large:true},
{name:"wrong-beforeimage",ok:false,trees:0,commits:0,refs:0},
{name:"missing-beforeimage-pin",ok:false,trees:0,commits:0,refs:0},
{name:"missing-existing-beforeimage",ok:false,trees:0,commits:0,refs:0},
{name:"extra-sibling-modification",ok:false,trees:1,commits:0,refs:0},
{name:"extra-sibling-deletion",ok:false,trees:1,commits:0,refs:0},
{name:"extra-unrequested-addition",ok:false,trees:1,commits:0,refs:0},
{name:"missing-afterimage",ok:false,trees:1,commits:0,refs:0},
{name:"wrong-commit-parent",ok:false,trees:1,commits:1,refs:0},
{name:"wrong-commit-tree",ok:false,trees:1,commits:1,refs:0},
{name:"multiple-commit-parents",ok:false,trees:1,commits:1,refs:0},
{name:"before-ref-conflict",ok:false,trees:0,commits:0,refs:0},
{name:"CAS-ref-conflict",ok:false,trees:1,commits:1,refs:1},
{name:"after-ref-conflict",ok:false,trees:1,commits:1,refs:1},
{name:"UNKNOWN-tree",ok:false,trees:1,commits:0,refs:0},
{name:"UNKNOWN-commit",ok:false,trees:1,commits:1,refs:0},
{name:"UNKNOWN-ref",ok:false,trees:1,commits:1,refs:1},
{name:"null-tool-throw",ok:false,trees:1,commits:0,refs:0},
{name:"truncated-parent-node",ok:false,trees:0,commits:0,refs:0},
{name:"truncated-created-node",ok:false,trees:1,commits:0,refs:0},
{name:"missing-identityCode",ok:false,trees:0,commits:0,refs:0},
{name:"wrong-parent-tree",ok:false,trees:0,commits:0,refs:0},
{name:"duplicate-invocation-after-success",ok:true,trees:1,commits:1,refs:1,repeat:true},
{name:"duplicate-invocation-after-UNKNOWN",ok:false,trees:1,commits:0,refs:0,repeat:true,unknownTree:true}
];
for(const scenario of scenarios){
 const name=scenario.name,blobs=new Map(),trees=new Map(),flats=new Map(),commits=new Map(),calls=[],writes=[],stateMap=new Map(),rootURL="https://api.github.com/repos/TrillionniumFoundation/HeptaTorch",branch="hia/continuation-20261215";
 let refReads=0,refUpdateReturned=false,postRefReturned=false,treeWrites=0,commitWrites=0,refWrites=0;
 function model(v,m){if(!v)throw Error("NON_NATIVE fixture model: "+m);}
 function blob(raw){const p={blob_sha:G(raw),...U.identity(raw)};blobs.set(p.blob_sha,{raw,...p});return p;}
 const originalA=blob("NON_NATIVE original src/a.py\n"),afterA=blob("NON_NATIVE replacement src/a.py\n"),keep=blob("NON_NATIVE retained src/keep.py\n"),stable=blob("NON_NATIVE retained deep branch\n"),rootReadme=blob("NON_NATIVE root README\n"),newFile=blob("NON_NATIVE new report\n"),evil=blob("NON_NATIVE unexpected sibling\n");
 function treeFromFlat(flat){
  function rec(prefix){
   const names=new Set();for(const path of flat.keys())if(path.startsWith(prefix)){const rest=path.slice(prefix.length);if(rest)names.add(rest.split("/")[0]);}
   const entries=[];
   for(const n of [...names].sort()){
    const full=prefix+n;
    if(flat.has(full)){const f=flat.get(full),b=blobs.get(f.blob_sha);model(b,"known synthetic blob");entries.push({path:n,mode:f.mode||"100644",type:"blob",sha:f.blob_sha,size:b.bytes});}
    else{const child=rec(full+"/");entries.push({path:n,mode:"040000",type:"tree",sha:child});}
   }
   const sha=G("EXPLICIT_NON_NATIVE_TREE_OBJECT\n"+JSON.stringify(entries)+"\n");
   trees.set(sha,{sha,truncated:false,tree:entries,explicit_NON_NATIVE:true});
   return sha;
  }
  const root=rec("");flats.set(root,new Map(flat));return root;
 }
 const beforeFlat=new Map([["README.md",rootReadme],["src/a.py",originalA],["src/keep.py",keep],["stable/deep/file.dat",stable]]);
 if(name==="missing-existing-beforeimage")beforeFlat.delete("src/a.py");
 const parentTree=treeFromFlat(beforeFlat),parent=G("EXPLICIT_NON_NATIVE_PARENT_COMMIT\n"+parentTree),otherHead=G("EXPLICIT_NON_NATIVE_OTHER_HEAD\n"+name),ns="NON_NATIVE_BOUNDED_"+name;
 commits.set(parent,{sha:parent,tree:{sha:parentTree},parents:[],message:"NON_NATIVE parent"});
 let refHead=parent;
 let rows=[{path:"src/a.py",mode:"100644",...afterA,before:originalA},{path:"reports/new.json",mode:"100644",...newFile}];
 if(scenario.large)rows=Array.from({length:130},(_,i)=>({path:"reports/batch/file-"+String(i).padStart(3,"0")+".json",mode:"100644",...blob("NON_NATIVE full new file "+i+"\n")}));
 if(name==="wrong-beforeimage")rows[0].before=evil;
 if(name==="missing-beforeimage-pin")delete rows[0].before;
 if(name==="truncated-parent-node")trees.get(parentTree).truncated=true;
 const P={parent,parent_tree:name==="wrong-parent-tree"?otherHead:parentTree,branch,capture_namespace:ns,files:rows,message:"NON_NATIVE bounded publisher "+name};
 stateMap.set("dev_head",parent);stateMap.set("dev_tree",P.parent_tree);if(name!=="missing-identityCode")stateMap.set("identityCode",identityCode);
 const state={get:k=>stateMap.get(k),set(k,v){
  stateMap.set(k,v);
  writes.push({ordinal:writes.length,key:k,value_identity:U.identity(JSON.stringify(v)),fake_tool_calls:calls.length,ref_reads:refReads,post_ref_body_returned:postRefReturned,complete_value:k==="dev_head"||k==="dev_tree"||k===ns+":bounded-publication"?clone(v):null});
 }};
 function response(data){return{structuredContent:{content:JSON.stringify(data)},explicit_NON_NATIVE:true};}
 function errorResponse(stage){return{isError:true,structuredContent:{error_code:"UNKNOWN",error_data:{stage,explicit_NON_NATIVE:true}},explicit_NON_NATIVE:true};}
 function invoke(tool,fn){return async args=>{
  const row={ordinal:calls.length,tool,complete_request:clone(args),returned:false,thrown:false};calls.push(row);
  try{const value=await fn(args);row.returned=true;row.complete_response=clone(value);return value;}
  catch(e){row.thrown=true;row.complete_original_throw=e===null?{type:"null",value:null}:e===undefined?{type:"undefined"}:{type:typeof e,name:e.name??null,message:e.message??String(e),stack:e.stack??null};throw e;}
 };}
 const fakeTools={
 mcp__codex_apps__github_fetch:invoke("fetch",async args=>{
  model(typeof args.url==="string"&&!args.url.includes("?"),"bounded nonrecursive fake GET only");
  if(args.url===rootURL+"/git/ref/heads/"+branch){
   refReads++;
   let head=refHead;
   if(name==="before-ref-conflict"&&refReads===1)head=otherHead;
   if(name==="after-ref-conflict"&&refReads===2)head=otherHead;
   if(refReads===2)postRefReturned=true;
   return response({ref:"refs/heads/"+branch,object:{type:"commit",sha:head}});
  }
  if(args.url.startsWith(rootURL+"/git/commits/")){const sha=args.url.slice((rootURL+"/git/commits/").length);model(commits.has(sha),"known fake commit GET");return response(commits.get(sha));}
  if(args.url.startsWith(rootURL+"/git/trees/")){const sha=args.url.slice((rootURL+"/git/trees/").length);model(trees.has(sha),"known fake nonrecursive tree GET");return response(trees.get(sha));}
  throw Error("NON_NATIVE fixture model: unexpected GET");
 }),
 mcp__codex_apps__github_create_tree:invoke("create_tree",async args=>{
  treeWrites++;model(args.repository_full_name==="TrillionniumFoundation/HeptaTorch"&&flats.has(args.base_tree_sha),"base tree exists in fake Git");
  model(args.tree_elements.length>0&&args.tree_elements.length<=128&&U.utf8(JSON.stringify(args)).length<=65536,"original128/64KiB batch bounds");
  const flat=new Map(flats.get(args.base_tree_sha));
  for(const x of args.tree_elements){model(x.type==="blob"&&x.mode==="100644"&&blobs.has(x.sha),"complete known fake requested blob");flat.set(x.path,{...blobs.get(x.sha),mode:x.mode});}
  if(name==="extra-sibling-modification")flat.set("src/keep.py",evil);
  if(name==="extra-sibling-deletion")flat.delete("src/keep.py");
  if(name==="extra-unrequested-addition")flat.set("src/unrequested.py",evil);
  if(name==="missing-afterimage")flat.delete(rows.at(-1).path);
  const sha=treeFromFlat(flat);if(name==="truncated-created-node")trees.get(sha).truncated=true;
  if(name==="null-tool-throw")throw null;
  if(name==="UNKNOWN-tree"||scenario.unknownTree)return errorResponse("tree");
  return{structuredContent:{sha},explicit_NON_NATIVE:true};
 }),
 mcp__codex_apps__github_create_commit:invoke("create_commit",async args=>{
  commitWrites++;model(args.repository_full_name==="TrillionniumFoundation/HeptaTorch"&&args.parent_sha===parent&&trees.has(args.tree_sha),"exact fake commit request");
  const data={tree:{sha:args.tree_sha},parents:[{sha:parent}],message:args.message};
  if(name==="wrong-commit-parent")data.parents=[{sha:otherHead}];
  if(name==="wrong-commit-tree")data.tree={sha:parentTree};
  if(name==="multiple-commit-parents")data.parents.push({sha:otherHead});
  const sha=G("EXPLICIT_NON_NATIVE_COMMIT_OBJECT\n"+JSON.stringify(data)+"\n");commits.set(sha,{sha,...data});
  if(name==="UNKNOWN-commit")return errorResponse("commit");
  return{structuredContent:{sha},explicit_NON_NATIVE:true};
 }),
 mcp__codex_apps__github_update_ref:invoke("update_ref",async args=>{
  refWrites++;model(args.repository_full_name==="TrillionniumFoundation/HeptaTorch"&&args.branch_name===branch&&args.expected_sha===parent&&args.force===false&&commits.has(args.sha),"exact nonforce expected-parent fake CAS request");
  if(name==="CAS-ref-conflict")refHead=otherHead;
  if(refHead!==args.expected_sha)return{isError:true,structuredContent:{error_code:"CONFLICT",current_sha:refHead},explicit_NON_NATIVE:true};
  refHead=args.sha;
  if(name==="UNKNOWN-ref")return errorResponse("ref");
  refUpdateReturned=true;return{structuredContent:{success:true},explicit_NON_NATIVE:true};
 })
 };
 let returned=false,result=null,didThrow=false,thrown,duplicate=null;
 try{result=await A.publishRootBounded26(P,fakeTools,state,U,G);returned=true;}catch(e){didThrow=true;thrown=e;}
 const toolCountBeforeSecond=calls.length;
 if(scenario.repeat){
  let secondThrew=false,secondError;
  try{await A.publishRootBounded26(P,fakeTools,state,U,G);}catch(e){secondThrew=true;secondError=e;}
  duplicate={explicit_NON_NATIVE:true,threw:secondThrew,error_type:secondError===null?"null":typeof secondError,error_message:secondError?.message??String(secondError),additional_fake_tool_calls:calls.length-toolCountBeforeSecond};
 }
 const error=didThrow?(thrown===null?{type:"null",value:null}:thrown===undefined?{type:"undefined"}:{type:typeof thrown,name:thrown.name??null,message:thrown.message??String(thrown),stack:thrown.stack??null}):null;
 const guard=stateMap.get(ns+":bounded-publication"),headWrites=writes.filter(x=>x.key==="dev_head"||x.key==="dev_tree"),stableTree=trees.get(parentTree).tree.find(e=>e.path==="stable")?.sha;
 const caseValue={name,explicit_NON_NATIVE:true,complete_input:P,returned,thrown:didThrow,complete_original_error:error,complete_publication_return:result,complete_guard:guard,complete_fake_API_calls:calls,complete_state_write_observations:writes,complete_root_head_after:stateMap.get("dev_head"),complete_root_tree_after:stateMap.get("dev_tree"),fake_remote_ref_after:refHead,tree_mutation_calls:treeWrites,commit_mutation_calls:commitWrites,ref_mutation_calls:refWrites,ref_read_calls:refReads,complete_duplicate_observation:duplicate,unaffected_subtree_sha:stableTree,unaffected_subtree_fetched:calls.some(c=>c.tool==="fetch"&&c.complete_request.url===rootURL+"/git/trees/"+stableTree),actual_external_tools:0,actual_ref_mutations:0};
 await capture("case/"+name,JSON.stringify(caseValue,null,2)+"\n");results.push(caseValue);
 need(returned===scenario.ok&&didThrow===!scenario.ok,"expected complete outcome "+name);
 need(treeWrites===scenario.trees&&commitWrites===scenario.commits&&refWrites===scenario.refs,"exact mutation counts without retries "+name);
 need(calls.every(c=>c.returned!==c.thrown),"every fake tool preserves one return or original throw "+name);
 need(!calls.some(c=>c.tool==="fetch"&&c.complete_request.url.includes("recursive")),"no flat recursive listing "+name);
 if(scenario.ok){
  need(result.status==="PASS_PUBLISHED_AND_COMPLETE_TREE_VERIFIED"&&result.complete_tree_review.requested_files===rows.length&&result.complete_tree_review.all_unrequested_branches_identical===true,"complete exact tree proof "+name);
  need(result.complete_original_helper_return.ref_verified===true&&result.complete_original_helper_return.tree_batches.length===scenario.trees&&refReads===2&&refUpdateReturned,"original helper full commit/ref sequence "+name);
  need(headWrites.length===2&&headWrites.every(w=>w.post_ref_body_returned&&w.ref_reads===2),"Root state advanced only after complete post-ref read "+name);
  need(stateMap.get("dev_head")===result.commit&&stateMap.get("dev_tree")===result.tree&&guard.status===result.status,"complete final Root state binding "+name);
  need(caseValue.unaffected_subtree_fetched===false,"unchanged subtree bound by same exact SHA rather than flat read "+name);
  if(scenario.large)need(JSON.stringify(result.complete_original_helper_return.tree_batches.map(b=>b.rows))==="[128,2]","130 rows use exact original128+2 batching");
 }else{
  need(stateMap.get("dev_head")===parent&&stateMap.get("dev_tree")===P.parent_tree&&headWrites.length===0,"failed/unknown case never advances Root head "+name);
  need(guard!==undefined&&guard.automatic_retry_permitted===false,"failure guard prohibits automatic reinvocation "+name);
  if(name.startsWith("UNKNOWN-")||scenario.unknownTree)need(guard.status==="STOPPED_INSPECT_ORIGINAL_OUTCOME_DO_NOT_RETRY"&&calls.some(c=>c.complete_response?.structuredContent?.error_code==="UNKNOWN"),"complete unknown response retained and stopped "+name);
  if(name==="null-tool-throw")need(thrown===null&&guard.complete_original_error.original_throw_type==="null"&&guard.complete_original_error.original_value===null,"original null throw identity preserved");
 }
 if(scenario.repeat)need(duplicate.threw&&duplicate.additional_fake_tool_calls===0&&duplicate.error_message.includes("no prior publication invocation"),"same namespace duplicate rejected before any API "+name);
}
const projection=results.map(r=>({name:r.name,explicit_NON_NATIVE:r.explicit_NON_NATIVE,returned:r.returned,thrown:r.thrown,error_type:r.complete_original_error?.type??null,error_message:r.complete_original_error?.message??null,guard_status:r.complete_guard.status,root_head:r.complete_root_head_after,root_tree:r.complete_root_tree_after,fake_remote_ref:r.fake_remote_ref_after,tree_mutation_calls:r.tree_mutation_calls,commit_mutation_calls:r.commit_mutation_calls,ref_mutation_calls:r.ref_mutation_calls,ref_read_calls:r.ref_read_calls,duplicate:r.complete_duplicate_observation,requested_files:r.complete_publication_return?.complete_tree_review?.requested_files??null,root_state_advanced_after_ref:r.complete_publication_return?.Root_head_advanced_after_full_ref_readback??false,unaffected_subtree_fetched:r.unaffected_subtree_fetched}));
return{schema:"heptatorch.Root.bounded-publisher-independent-NON_NATIVE-controls.v1",status:"PASS_EXPLICIT_NON_NATIVE_API_CONTROLS_ONLY",checks:checks.length,complete_checks:checks,case_count:results.length,complete_cases:results,complete_comparison_projection:projection,comparison_scope:"Compare deterministic behavior projection; preserve each full original Error stack without claiming cross-invocation stack byte identity.",actual_external_tool_calls:0,actual_ref_mutations:0,actual_publication_qualified:false};
}
