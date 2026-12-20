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
