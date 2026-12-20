async function checkCompleteTreeDelta26(P,readTree){
"use strict";
const isSHA=x=>typeof x==="string"&&/^[0-9a-f]{40}$/.test(x);
function need(x,s){if(!x)throw new Error("Complete Git tree review: "+s);}
need(P&&isSHA(P.parent_tree)&&isSHA(P.current_tree)&&Array.isArray(P.files)&&P.files.length>0&&typeof readTree==="function","fixed roots, files and reader");
const wanted=new Map(),seen=new Set(),cache=new Map(),nodes=[],changes=[],retained=[];
for(const row of P.files){
need(row&&typeof row.path==="string"&&row.path.length>0&&!row.path.includes("\\")&&!/[\u0000-\u001f\u007f]/.test(row.path)&&row.path.split("/").every(p=>p!==""&&p!=="."&&p!==".."),"literal repository path");
need(!wanted.has(row.path)&&isSHA(row.blob_sha)&&Number.isSafeInteger(row.bytes)&&row.bytes>=0&&/^[0-9a-f]{64}$/.test(row.sha256),"unique complete file identity "+row.path);
need(row.mode===undefined||row.mode==="100644"||row.mode==="100755","regular requested mode "+row.path);
if(row.before!==undefined&&row.before!==null)need(isSHA(row.before.blob_sha)&&Number.isSafeInteger(row.before.bytes)&&row.before.bytes>=0&&/^[0-9a-f]{64}$/.test(row.before.sha256),"complete beforeimage "+row.path);
wanted.set(row.path,row);
}
for(const path of wanted.keys())for(const other of wanted.keys())need(path===other||!other.startsWith(path+"/"),"no file ancestor collision");
async function node(sha){
if(sha===null)return new Map();
if(cache.has(sha))return cache.get(sha);
need(isSHA(sha),"whole node identity");
const data=await readTree(sha);
need(data&&data.sha===sha&&data.truncated===false&&Array.isArray(data.tree),"complete nonrecursive node "+sha);
const map=new Map(),entries=[];
for(const e of data.tree){
need(e&&typeof e.path==="string"&&e.path.length>0&&!e.path.includes("/")&&!e.path.includes("\u0000")&&!map.has(e.path)&&isSHA(e.sha),"complete unique direct entry "+sha);
need(["blob","tree","commit"].includes(e.type)&&typeof e.mode==="string","entry type and mode "+e.path);
if(e.type==="tree")need(e.mode==="040000"||e.mode==="40000","directory mode "+e.path);
if(e.type==="blob")need(Number.isSafeInteger(e.size)&&e.size>=0,"whole blob extent "+e.path);
const x={path:e.path,mode:e.mode,type:e.type,sha:e.sha};if(e.size!==undefined)x.size=e.size;
map.set(e.path,x);entries.push(x);
}
cache.set(sha,map);nodes.push({sha,complete_direct_entries:entries});return map;
}
const equal=(a,b)=>!!a&&!!b&&a.type===b.type&&a.mode===b.mode&&a.sha===b.sha&&a.size===b.size;
async function walk(oldSHA,newSHA,prefix){
const old=await node(oldSHA),next=await node(newSHA),names=new Set([...old.keys(),...next.keys()]);
for(const name of names){
const path=prefix?prefix+"/"+name:name,a=old.get(name),b=next.get(name),row=wanted.get(path),descendants=[...wanted.keys()].filter(p=>p.startsWith(path+"/"));
if(row){
need(b&&b.type==="blob"&&b.mode===(row.mode||"100644")&&b.sha===row.blob_sha&&b.size===row.bytes,"complete requested afterimage "+path);
if(P.require_all_paths_new===true)need(a===undefined,"required new path absent in parent "+path);
if(row.before!==undefined&&row.before!==null)need(a&&a.type==="blob"&&a.sha===row.before.blob_sha&&a.size===row.before.bytes&&a.mode===(row.mode||"100644"),"exact existing beforeimage "+path);
else if(a!==undefined)need(equal(a,b),"unbound existing path cannot change "+path);
seen.add(path);changes.push({path,before:a||null,after:b,changed:!equal(a,b)});continue;
}
if(descendants.length>0){
need(b&&b.type==="tree"&&(!a||a.type==="tree"),"requested ancestor directory "+path);
await walk(a?a.sha:null,b.sha,path);continue;
}
need(equal(a,b),"unrequested tree entry changed "+path);
retained.push({path,type:a.type,mode:a.mode,sha:a.sha,...(a.size===undefined?{}:{size:a.size})});
}
}
await walk(P.parent_tree,P.current_tree,"");
need(seen.size===wanted.size&&[...wanted.keys()].every(p=>seen.has(p)),"every requested file reached");
return{schema:"heptatorch.Root.complete-tree-delta-review.v2",status:"PASS_EXACT_REQUESTED_TREE_DELTA",parent_tree:P.parent_tree,current_tree:P.current_tree,complete_requested_files:P.files,complete_requested_paths:changes,complete_compared_nodes:nodes,complete_unchanged_entries_or_subtrees:retained,requested_files:seen.size,changed_files:changes.filter(x=>x.changed).length,compared_complete_nodes:nodes.length,all_unrequested_branches_identical:true,unchanged_subtrees_bound_by_exact_Git_tree_identity:true,recursive_flat_listing_claimed:false,mutations:0};
}
async function lookupGitTreePath26(root,path,readTree){
if(typeof path!=="string"||path.split("/").some(x=>!x||x==="."||x===".."))throw new Error("Invalid exact lookup path");
let sha=root,entry=null;const parts=path.split("/");
for(let i=0;i<parts.length;i++){const tree=await readTree(sha);if(!tree||tree.sha!==sha||tree.truncated!==false||!Array.isArray(tree.tree))throw new Error("Incomplete lookup node");const found=tree.tree.filter(e=>e.path===parts[i]);if(found.length!==1)throw new Error("Exact path not found "+path);entry=found[0];if(i<parts.length-1){if(entry.type!=="tree")throw new Error("Non-directory ancestor");sha=entry.sha;}}
return entry;
}
function createCompleteGitNodeReader26(tools,state,U,G,namespace){
return async function readTree(sha){
if(!/^[0-9a-f]{40}$/.test(sha))throw new Error("Invalid Git node SHA");
const saved=state.get(namespace+":node:"+sha);if(saved)return saved.data;
if(state.get(namespace+":issued:"+sha))throw new Error("Prior incomplete node read requires explicit recovery "+sha);
state.set(namespace+":issued:"+sha,true);
const request={url:"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/trees/"+sha};
const response=await tools.mcp__codex_apps__github_fetch(request);
state.set(namespace+":complete-original:"+sha,{request,response});
const raw=response?.structuredContent?.content;
if(response?.isError||typeof raw!=="string")throw new Error("Complete nonrecursive Git node unavailable "+sha);
const data=JSON.parse(raw);if(data.sha!==sha||data.truncated!==false||!Array.isArray(data.tree))throw new Error("Incomplete nonrecursive Git node "+sha);
state.set(namespace+":node:"+sha,{raw,data,pin:{blob_sha:G(raw),...U.identity(raw)},request,response});
return data;
};
}

const ORIGINAL_SOURCE="async function gitPublish(ns,rows,message){\n const repo=load(\"repo\"),branch=load(\"branch\"),key=ns+\":publication\";\n if(load(key))throw Error(\"inspect previous publication \"+ns);\n if(!rows.length||new Set(rows.map(x=>x.path)).size!==rows.length||rows.some(x=>!x.path||!(/^[0-9a-f]{40}$/).test(x.blob_sha||x.blob)))throw Error(\"unique blob rows required\");\n const parent=load(\"dev_head\"),base_tree=load(\"dev_tree\"),s={parent,base_tree,rows,message,phase:\"PREPARED\",published:false};\n store(key,s);\n const h=await tools.mcp__codex_apps__github_fetch({url:\"https://api.github.com/repos/\"+repo+\"/git/ref/heads/\"+branch});\n if(h.isError||JSON.parse(h.structuredContent.content).object.sha!==parent)throw Error(\"branch changed\");\n s.tree_batches=[];s.tree=base_tree;store(key,s);\n const U=new Function(load(\"identityCode\"))();\n for(let at=0;at<rows.length;at+=128){\n  const batch=rows.slice(at,at+128);\n  const request={repository_full_name:repo,base_tree_sha:s.tree,tree_elements:batch.map(x=>({path:x.path,mode:\"100644\",type:\"blob\",sha:x.blob_sha||x.blob}))};\n  const request_bytes=U.utf8(JSON.stringify(request)).length;\n  if(request_bytes>65536)throw Error(\"bounded tree request exceeds64KiB\");\n  const step={first_row:at,rows:batch.length,request_bytes,request,phase:\"CREATE_TREE_DISPATCHED\"};\n  s.tree_batches.push(step);s.phase=\"CREATE_TREE_DISPATCHED\";store(key,s);\n  const t=await tools.mcp__codex_apps__github_create_tree(request);\n  step.complete_response=t;s.tree_response=t;store(key,s);\n  if(t.isError||!t.structuredContent?.sha)throw Error(\"captured tree outcome needs readonly inspection\");\n  step.tree=t.structuredContent.sha;step.phase=\"TREE_CREATED\";s.tree=step.tree;store(key,s);\n }\n s.phase=\"CREATE_COMMIT_DISPATCHED\";store(key,s);\n const c=await tools.mcp__codex_apps__github_create_commit({repository_full_name:repo,parent_sha:parent,tree_sha:s.tree,message});\n s.commit_response=c;store(key,s);\n if(c.isError||!c.structuredContent?.sha)throw Error(\"commit outcome unknown\");\n s.commit=c.structuredContent.sha;s.phase=\"UPDATE_REF_DISPATCHED\";store(key,s);\n const u=await tools.mcp__codex_apps__github_update_ref({repository_full_name:repo,branch_name:branch,expected_sha:parent,force:false,sha:s.commit});\n s.ref_response=u;store(key,s);\n if(u.isError||u.structuredContent?.success!==true)throw Error(\"ref result needs readonly inspection\");\n s.published=true;s.phase=\"PUBLISHED\";store(key,s);\n store(\"dev_head\",s.commit);store(\"dev_tree\",s.tree);\n const a=await tools.mcp__codex_apps__github_fetch({url:\"https://api.github.com/repos/\"+repo+\"/git/ref/heads/\"+branch});\n s.complete_post_ref_response=a;store(key,s);\n if(a.isError||JSON.parse(a.structuredContent.content).object.sha!==s.commit)throw Error(\"post publication mismatch\");\n s.ref_verified=true;store(key,s);return s;\n}";
async function publishRootBounded26(P,tools,state,U,G){
"use strict";
const repo="TrillionniumFoundation/HeptaTorch",base="https://api.github.com/repos/"+repo;
const ns=P.capture_namespace,guard=ns+":bounded-publication",events=[],beforeRows=[];
function need(x,s){if(!x)throw new Error("Root bounded publication: "+s);}
const sha=x=>typeof x==="string"&&/^[0-9a-f]{40}$/.test(x);
need(typeof ns==="string"&&ns.length>0&&sha(P.parent)&&sha(P.parent_tree)&&typeof P.branch==="string"&&P.branch==="hia/continuation-20261215","fixed Root publication tuple");
need(Array.isArray(P.files)&&P.files.length>0&&typeof P.message==="string"&&P.message.length>0,"explicit nonempty file publication");
need(state.get(guard)===undefined,"no prior publication invocation");
const rows=P.files;
need(new Set(rows.map(r=>r.path)).size===rows.length,"unique publication paths");
for(const r of rows){need(typeof r.path==="string"&&r.path.split("/").every(x=>x&&x!=="."&&x!=="..")&&!/[\u0000-\u001f\u007f\\]/.test(r.path)&&sha(r.blob_sha)&&Number.isSafeInteger(r.bytes)&&r.bytes>=0&&/^[0-9a-f]{64}$/.test(r.sha256),"complete literal file identity");need(r.mode===undefined||r.mode==="100644","unchanged ordinary-file publication mode");}
state.set(guard,{status:"CLAIMED_BEFORE_WRITES",parent:P.parent,parent_tree:P.parent_tree,files:rows,automatic_retry_permitted:false});
function snapshotError(e){const o={original_throw_type:e===null?"null":typeof e,original_throw_present:true};if(e&&typeof e==="object"){o.name=e.name??null;o.message=e.message??null;o.stack=e.stack??null;o.complete_own_properties=Object.fromEntries(Object.getOwnPropertyNames(e).map(k=>[k,e[k]]));}else if(e!==undefined)o.original_value=e;return o;}
async function call(name,args){
const event={ordinal:events.length,tool:name,complete_request:args,return_present:false,throw_present:false};events.push(event);state.set(ns+":tool-intent:"+event.ordinal,event);
try{const value=await tools[name](args);event.return_present=true;event.complete_response=value;state.set(ns+":complete-tool:"+event.ordinal,event);return value;}
catch(e){event.throw_present=true;event.complete_original_throw=snapshotError(e);state.set(ns+":complete-tool:"+event.ordinal,event);throw e;}
}
const captured={mcp__codex_apps__github_fetch:args=>call("mcp__codex_apps__github_fetch",args)};
function parse(response,label){need(!response?.isError&&typeof response?.structuredContent?.content==="string","complete successful "+label);return JSON.parse(response.structuredContent.content);}
const parent=parse(await captured.mcp__codex_apps__github_fetch({url:base+"/git/commits/"+P.parent}),"parent commit");
need(parent.sha===P.parent&&parent.tree?.sha===P.parent_tree,"parent commit owns exact base tree");
const readTree=createCompleteGitNodeReader26(captured,state,U,G,ns+":nodes");
for(const row of rows){
let tree=P.parent_tree,actual=null,missing=false;const pieces=row.path.split("/");
for(let n=0;n<pieces.length;n++){const data=await readTree(tree),matches=data.tree.filter(e=>e.path===pieces[n]);need(matches.length<=1,"unique beforeimage path");if(matches.length===0){missing=true;break;}const e=matches[0];if(n===pieces.length-1){actual=e;break;}need(e.type==="tree","beforeimage ancestor is directory");tree=e.sha;}
if(row.before!==undefined&&row.before!==null)need(!missing&&actual?.type==="blob"&&actual.mode==="100644"&&actual.sha===row.before.blob_sha&&actual.size===row.before.bytes,"whole existing beforeimage "+row.path);
else if(!missing)need(actual?.type==="blob"&&actual.mode==="100644"&&actual.sha===row.blob_sha&&actual.size===row.bytes,"unbound existing target unchanged "+row.path);
if(P.require_all_paths_new===true)need(missing,"every requested new path absent in parent");
beforeRows.push({path:row.path,parent_entry:actual,missing});
}
state.set(ns+":complete-beforeimage-admission",beforeRows);
let expectedTree=P.parent_tree,candidateCommit=null,delta=null,postRefVerified=false,refReadCount=0,deferredHead=null,deferredTree=null;
const wrapped={
async mcp__codex_apps__github_fetch(args){
need(args.url===base+"/git/ref/heads/"+P.branch,"original helper exact branch reads only");
const response=await call("mcp__codex_apps__github_fetch",args),value=parse(response,"branch ref");refReadCount++;
need(value.ref==="refs/heads/"+P.branch&&value.object?.type==="commit","complete exact branch ref");
need(value.object.sha===(candidateCommit||P.parent),"expected branch head");
if(candidateCommit!==null)postRefVerified=true;return response;
},
async mcp__codex_apps__github_create_tree(args){
need(refReadCount===1&&candidateCommit===null&&args.repository_full_name===repo&&args.base_tree_sha===expectedTree,"ordered original tree mutation");
const response=await call("mcp__codex_apps__github_create_tree",args);
need(!response?.isError&&sha(response?.structuredContent?.sha),"tree mutation outcome captured; unknown stops without retry");
expectedTree=response.structuredContent.sha;return response;
},
async mcp__codex_apps__github_create_commit(args){
need(candidateCommit===null&&args.repository_full_name===repo&&args.parent_sha===P.parent&&args.tree_sha===expectedTree&&args.message===P.message,"exact single-parent commit request");
delta=await checkCompleteTreeDelta26({parent_tree:P.parent_tree,current_tree:expectedTree,files:rows,require_all_paths_new:P.require_all_paths_new===true},readTree);
state.set(ns+":complete-precommit-tree-review",delta);
const response=await call("mcp__codex_apps__github_create_commit",args);
need(!response?.isError&&sha(response?.structuredContent?.sha),"commit mutation outcome captured; unknown stops without retry");
candidateCommit=response.structuredContent.sha;
const complete=parse(await captured.mcp__codex_apps__github_fetch({url:base+"/git/commits/"+candidateCommit}),"new complete commit");
need(complete.sha===candidateCommit&&complete.tree?.sha===expectedTree&&complete.parents?.length===1&&complete.parents[0].sha===P.parent&&complete.message===P.message,"whole new commit parent, tree and message");
state.set(ns+":complete-created-commit",complete);return response;
},
async mcp__codex_apps__github_update_ref(args){
need(candidateCommit!==null&&delta?.status==="PASS_EXACT_REQUESTED_TREE_DELTA"&&args.repository_full_name===repo&&args.branch_name===P.branch&&args.expected_sha===P.parent&&args.force===false&&args.sha===candidateCommit,"only exact nonforce compare-and-swap publication");
return call("mcp__codex_apps__github_update_ref",args);
}
};
function get(k){if(k==="repo")return repo;if(k==="branch")return P.branch;if(k==="dev_head")return P.parent;if(k==="dev_tree")return P.parent_tree;return state.get(k);}
function set(k,v){if(k==="dev_head"){deferredHead=v;return;}if(k==="dev_tree"){deferredTree=v;return;}state.set(k,v);}
try{
const original=new Function("tools","load","store",ORIGINAL_SOURCE+";return gitPublish;")(wrapped,get,set);
const result=await original(ns+":original",rows,P.message);
need(result.ref_verified===true&&postRefVerified&&refReadCount===2&&deferredHead===candidateCommit&&deferredTree===expectedTree,"complete post-ref proof before advancing Root state");
const proof={schema:"heptatorch.Root.bounded-publication.v2",status:"PASS_PUBLISHED_AND_COMPLETE_TREE_VERIFIED",commit:candidateCommit,tree:expectedTree,parent:P.parent,parent_tree:P.parent_tree,branch:P.branch,complete_roster:rows,complete_beforeimage_admission:beforeRows,complete_tree_review:delta,complete_original_helper_return:result,complete_tool_calls:events,original_commit_tree_ref_contract_preserved:true,all_unrelated_tree_branches_preserved:true,Root_head_advanced_after_full_ref_readback:true,automatic_retry_permitted:false};
state.set(ns+":complete-publication-proof",proof);state.set("dev_head",candidateCommit);state.set("dev_tree",expectedTree);state.set(guard,{status:proof.status,commit:candidateCommit,tree:expectedTree,automatic_retry_permitted:false});return proof;
}catch(e){state.set(guard,{status:"STOPPED_INSPECT_ORIGINAL_OUTCOME_DO_NOT_RETRY",parent:P.parent,expected_tree:expectedTree,candidate_commit:candidateCommit,complete_original_error:snapshotError(e),complete_tool_calls:events,complete_beforeimage_admission:beforeRows,complete_tree_review:delta,post_ref_verified:postRefVerified,automatic_retry_permitted:false});throw e;}
}
