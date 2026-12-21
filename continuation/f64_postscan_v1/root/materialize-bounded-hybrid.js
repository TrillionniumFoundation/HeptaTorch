async function materializeBoundedHybridTrees107(P,tools,state,U,G){
"use strict";
const repo="TrillionniumFoundation/HeptaTorch",base="https://api.github.com/repos/"+repo,ns=P.namespace,events=[],nodes=new Map(),beforeRows=[],directoryProofs=[];
const sha=s=>typeof s==="string"&&/^[0-9a-f]{40}$/.test(s);
const forbidden=new Set(P.forbidden_tree_identities||[]),known=P.known_completed_directories||[];
const treeIdentity=entries=>{const id=P.tree_identity(entries);need(sha(id)&&!forbidden.has(id),"computed tree identity is valid and not an uncertain prior target");return id;};
function need(ok,label){if(!ok)throw Error("exact publication trees: "+label);}
function scalarError(error){return{type:error===null?"null":typeof error,name:error?.name??null,message:error?.message??null,stack:error?.stack??null,value:typeof error==="string"||typeof error==="number"||typeof error==="boolean"?error:null};}
need(typeof ns==="string"&&ns.length>0&&sha(P.parent)&&sha(P.parent_tree)&&P.branch==="hia/continuation-20261215","fixed Root publication tuple");
need(typeof P.tree_identity==="function"&&[...forbidden].every(sha)&&Array.isArray(known),"explicit whole-tree identity and prior outcome fences");
need(Array.isArray(P.files)&&P.files.length>0&&new Set(P.files.map(r=>r.path)).size===P.files.length,"nonempty unique full file roster");
for(const r of P.files)need(typeof r.path==="string"&&r.path.split("/").every(x=>x&&x!=="."&&x!=="..")&&!/[\u0000-\u001f\u007f\\]/.test(r.path)&&sha(r.blob_sha)&&Number.isSafeInteger(r.bytes)&&r.bytes>=0&&/^[0-9a-f]{64}$/.test(r.sha256)&&(r.mode===undefined||r.mode==="100644"),"complete ordinary-file pin");
const allPaths=new Set(P.files.map(row=>row.path));
for(const row of P.files){const parts=row.path.split("/");for(let at=1;at<parts.length;at++)need(!allPaths.has(parts.slice(0,at).join("/")),"no file/directory collision in requested paths");}
need(state.get(ns+":entered")===undefined,"no automatic replay of a prior invocation");
state.set(ns+":entered",{parent:P.parent,parent_tree:P.parent_tree,files:P.files,phase:"READ_ONLY_ADMISSION",refs_written:false});
async function call(name,args){
 const event={ordinal:events.length,tool:name,complete_request:args,return_present:false,throw_present:false};events.push(event);state.set(ns+":complete-calls",events);
 try{const response=await tools[name](args);event.return_present=true;event.complete_response=response;state.set(ns+":complete-calls",events);return response;}
 catch(error){event.throw_present=true;event.error_diagnostics=scalarError(error);event.full_thrown_value_serialization_claimed=false;state.set(ns+":complete-calls",events);throw error;}
}
function parse(response,label){need(!response?.isError&&typeof response?.structuredContent?.content==="string","complete "+label);return JSON.parse(response.structuredContent.content);}
async function readTree(id){
 if(nodes.has(id))return nodes.get(id).data;
 need(sha(id)&&!forbidden.has(id),"tree identifier is not an uncertain prior target");
 const args={url:base+"/git/trees/"+id},response=await call("mcp__codex_apps__github_fetch",args),data=parse(response,"nonrecursive tree");
 need(data.sha===id&&data.truncated===false&&Array.isArray(data.tree),"whole tree response");
 const names=new Set();
 for(const e of data.tree){need(typeof e.path==="string"&&e.path.length>0&&!e.path.includes("/")&&!names.has(e.path)&&sha(e.sha)&&["blob","tree","commit"].includes(e.type),"unique complete direct entry");names.add(e.path);if(e.type==="blob")need(Number.isSafeInteger(e.size)&&e.size>=0,"whole blob byte extent");}
 const raw=response.structuredContent.content,node={raw,data,pin:{blob_sha:G(raw,U),...U.identity(raw)},request:args,response,source_read_origin:"complete exact-tree materializer GET"};
 nodes.set(id,node);state.set(ns+":complete-node:"+id,node);return data;
}
async function beforePath(path){
 let id=P.parent_tree;const parts=path.split("/");
 for(let i=0;i<parts.length;i++){const tree=await readTree(id),entry=tree.tree.find(e=>e.path===parts[i]);if(!entry)return null;if(i===parts.length-1)return entry;need(entry.type==="tree","existing directory ancestor");id=entry.sha;}
}
function sameEntry(a,b){return a&&b&&a.path===b.path&&a.mode===b.mode&&a.type===b.type&&a.sha===b.sha&&(a.type!=="blob"||a.size===b.size);}
async function build(prefix,oldId,files){
 const old=oldId?await readTree(oldId):{tree:[]},desired=new Map(old.tree.map(e=>[e.path,{...e}])),groups=new Map(),direct=[];
 for(const file of files){const relative=prefix?file.path.slice(prefix.length+1):file.path,i=relative.indexOf("/");if(i<0)direct.push(file);else{const name=relative.slice(0,i);if(!groups.has(name))groups.set(name,[]);groups.get(name).push(file);}}
 const updates=[];
 for(const [name,members]of groups){const before=desired.get(name);need(!before||before.type==="tree","exact directory update");const path=prefix?prefix+"/"+name:name,child=await build(path,before?.sha||null,members),entry={path:name,mode:"040000",type:"tree",sha:child};if(!sameEntry(before,entry)){updates.push(entry);desired.set(name,entry);}}
 for(const file of direct){const name=prefix?file.path.slice(prefix.length+1):file.path,entry={path:name,mode:"100644",type:"blob",sha:file.blob_sha,size:file.bytes};if(!sameEntry(desired.get(name),entry)){updates.push({path:name,mode:"100644",type:"blob",sha:file.blob_sha});desired.set(name,entry);}}
 if(!updates.length){need(oldId!==null,"unchanged directory has a complete original");return oldId;}
 const wanted=[...desired.values()],expected=treeIdentity(wanted);
 const reuse=known.find(x=>x.path===prefix&&x.after===expected);
 if(reuse){
  const after=await readTree(expected);
  need(after.tree.length===desired.size&&after.tree.every(e=>sameEntry(e,desired.get(e.path))),"whole exact known completed directory");
  directoryProofs.push({path:prefix,before:oldId,after:expected,complete_steps:[],known_completed_directory_reused:true,prior_success:reuse,unrequested_entries_preserved:true});
  state.set(ns+":complete-directory-proofs",directoryProofs);return expected;
 }
 const wholeArgs={repository_full_name:repo,base_tree_sha:null,tree_elements:wanted.map(({path,mode,type,sha})=>({path,mode,type,sha}))};
 if(prefix!==""&&wanted.length<=128&&U.identity(JSON.stringify(wholeArgs)).bytes<=65536){
  const response=await call("mcp__codex_apps__github_create_tree",wholeArgs);
  need(!response?.isError&&sha(response?.structuredContent?.sha)&&response.structuredContent.sha===expected,"known exact bounded complete snapshot outcome; unknown stops");
  const after=await readTree(expected);
  need(after.tree.length===desired.size&&after.tree.every(e=>sameEntry(e,desired.get(e.path))),"every complete snapshot direct entry");
  directoryProofs.push({path:prefix,before:oldId,after:expected,complete_steps:[{before:oldId,after:expected,updates:wholeArgs.tree_elements,base_tree_sha:null,complete_after_identity:expected,whole_readback:true}],bounded_complete_snapshot:true,unrequested_entries_preserved:true});
  state.set(ns+":complete-directory-proofs",directoryProofs);return expected;
 }
 let currentId=oldId,current=new Map(old.tree.map(e=>[e.path,{...e}])),steps=[];
 for(let at=0;at<updates.length;at+=1){
  const batch=updates.slice(at,at+1),nextEntries=new Map(current);
  for(const entry of batch)nextEntries.set(entry.path,{...desired.get(entry.path)});
  const expectedNext=treeIdentity([...nextEntries.values()]),args={repository_full_name:repo,base_tree_sha:currentId,tree_elements:batch};
  need(U.identity(JSON.stringify(args)).bytes<=65536,"unchanged64KiB complete tree request bound");
  const response=await call("mcp__codex_apps__github_create_tree",args);
  need(!response?.isError&&sha(response?.structuredContent?.sha),"known create outcome; uncertain outcome stops without retry");
  const next=response.structuredContent.sha;
  need(next===expectedNext,"whole computed incremental tree identity");
  for(const entry of batch)current.set(entry.path,{...desired.get(entry.path)});
  const after=await readTree(next);
  need(after.tree.length===current.size,"entire intermediate directory population");
  for(const entry of after.tree)need(sameEntry(entry,current.get(entry.path)),"every complete intermediate directory entry "+prefix+"/"+entry.path);
  steps.push({before:currentId,after:next,updates:batch,complete_after_identity:next,whole_readback:true});currentId=next;
 }
 need(currentId===expected&&current.size===desired.size&&[...desired].every(([name,entry])=>sameEntry(entry,current.get(name))),"whole exact final directory");
 directoryProofs.push({path:prefix,before:oldId,after:currentId,complete_steps:steps,unrequested_entries_preserved:true});state.set(ns+":complete-directory-proofs",directoryProofs);return currentId;
}
try{
 const parent=parse(await call("mcp__codex_apps__github_fetch",{url:base+"/git/commits/"+P.parent}),"parent commit");
 need(parent.sha===P.parent&&parent.tree?.sha===P.parent_tree,"complete fixed parent commit and tree");
 const ref=parse(await call("mcp__codex_apps__github_fetch",{url:base+"/git/ref/heads/"+P.branch}),"current branch");
 need(ref.ref==="refs/heads/"+P.branch&&ref.object?.sha===P.parent&&ref.object.type==="commit","current parent before immutable writes");
 for(const row of P.files){
  const entry=await beforePath(row.path);
  if(row.before!==undefined&&row.before!==null)need(entry&&entry.type==="blob"&&entry.mode==="100644"&&entry.sha===row.before.blob_sha&&entry.size===row.before.bytes,"complete exact existing beforeimage "+row.path);
  else need(entry===null||(entry.type==="blob"&&entry.mode==="100644"&&entry.sha===row.blob_sha&&entry.size===row.bytes),"new or byte-identical unbound path "+row.path);
  beforeRows.push({path:row.path,parent_entry:entry,missing:entry===null});
 }
 state.set(ns+":complete-beforeimages",beforeRows);
 const tree=await build("",P.parent_tree,P.files);
 const result={schema:"heptatorch.Root.exact-tree-materialization.v1",status:"PASS_EXACT_KNOWN_DIRECTORIES_MATERIALIZED_AND_WHOLE_READ_BACK",parent:P.parent,parent_tree:P.parent_tree,branch:P.branch,tree,complete_roster:P.files,complete_beforeimages:beforeRows,complete_directory_proofs:directoryProofs,complete_nodes:[...nodes].map(([sha,node])=>({sha,...node})),complete_tool_calls:events,original128_entry_and64KiB_request_bounds_preserved:true,commit_calls:0,ref_calls:0,qualification_granted:false,automatic_retry:false};
 state.set(ns+":complete-result",result);return result;
}catch(error){
 state.set(ns+":complete-failure",{status:"STOPPED_EXACT_TREE_MATERIALIZATION_NO_RETRY",parent:P.parent,parent_tree:P.parent_tree,error_diagnostics:scalarError(error),full_thrown_value_serialization_claimed:false,complete_tool_calls:events,complete_beforeimages:beforeRows,complete_directory_proofs:directoryProofs,commit_calls:0,ref_calls:0});
 throw error;
}
}
