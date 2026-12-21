async function reviewRecovery83Tree(P,tools,U,G){
"use strict";
const base="https://api.github.com/repos/TrillionniumFoundation/HeptaTorch",nodes=new Map(),checks=[],beforeimages=[],directories=[];
const need=(ok,label)=>{checks.push({label,passed:!!ok});if(!ok)throw Error(label);};
async function readTree(sha){
 if(nodes.has(sha))return nodes.get(sha).data;
 const request={url:base+"/git/trees/"+sha},response=await tools.mcp__codex_apps__github_fetch(request);
 need(!response.isError&&typeof response.structuredContent?.content==="string","whole tree response "+sha);
 const raw=response.structuredContent.content,data=JSON.parse(raw);
 need(data.sha===sha&&data.truncated===false&&Array.isArray(data.tree),"complete nonrecursive tree "+sha);
 need(new Set(data.tree.map(e=>e.path)).size===data.tree.length&&data.tree.every(e=>typeof e.path==="string"&&!e.path.includes("/")&&/^[a-f0-9]{40}$/.test(e.sha)),"complete unique immediate names "+sha);
 nodes.set(sha,{sha,raw,data,pin:{blob_sha:G(raw),...U.identity(raw)},request,response});
 return data;
}
const same=(a,b)=>a&&b&&a.path===b.path&&a.mode===b.mode&&a.type===b.type&&a.sha===b.sha&&(a.type!=="blob"||a.size===b.size);
async function walk(prefix,oldSha,newSha,files){
 const values=await Promise.allSettled([oldSha?readTree(oldSha):Promise.resolve({tree:[]}),readTree(newSha)]);
 for(const v of values)if(v.status==="rejected")throw v.reason;
 const old=values[0].value.tree,after=values[1].value.tree,oldMap=new Map(old.map(e=>[e.path,e])),afterMap=new Map(after.map(e=>[e.path,e])),direct=[],groups=new Map();
 for(const p of files){const rest=prefix?p.path.slice(prefix.length+1):p.path,at=rest.indexOf("/");if(at<0)direct.push([rest,p]);else{const name=rest.slice(0,at);if(!groups.has(name))groups.set(name,[]);groups.get(name).push(p);}}
 const touched=new Set([...direct.map(([n])=>n),...groups.keys()]);
 const names=new Set([...oldMap.keys(),...touched]);need(after.length===names.size&&after.every(e=>names.has(e.path)),"complete directory population "+prefix);
 for(const [name,e]of oldMap)if(!touched.has(name))need(same(e,afterMap.get(name)),"all unrelated entries unchanged "+prefix+"/"+name);
 for(const [name,p]of direct){
  const a=oldMap.get(name)||null,b=afterMap.get(name);
  if(p.before===null||p.before===undefined)need(a===null,"new path absent "+p.path);
  else need(a&&a.type==="blob"&&a.mode==="100644"&&a.sha===p.before.blob_sha&&a.size===p.before.bytes,"exact original beforeimage "+p.path);
  need(b&&b.type==="blob"&&b.mode==="100644"&&b.sha===p.blob_sha&&b.size===p.bytes,"exact whole candidate path "+p.path);
  beforeimages.push({path:p.path,parent_entry:a,missing:a===null});
 }
 const work=[...groups];for(let at=0;at<work.length;at+=4){
  const values=await Promise.allSettled(work.slice(at,at+4).map(async([name,fs])=>{
   const a=oldMap.get(name)||null,b=afterMap.get(name);need(!a||a.type==="tree","original directory "+prefix+"/"+name);need(b&&b.type==="tree"&&b.mode==="040000","candidate directory "+prefix+"/"+name);
   await walk(prefix?prefix+"/"+name:name,a?.sha||null,b.sha,fs);
  }));for(const v of values)if(v.status==="rejected")throw v.reason;
 }
 directories.push({path:prefix,before:oldSha,after:newSha,entire_before_entries:old.length,entire_after_entries:after.length,all_unrequested_entries_preserved:true});
}
need(P.files.length===192&&new Set(P.files.map(p=>p.path)).size===192,"complete192 distinct intended paths");
await walk("",P.parent_tree,P.candidate_tree,P.files);
need(beforeimages.length===192&&beforeimages.filter(p=>!p.missing).length===2,"complete190 new and2 existing paths");
return {schema:"heptatorch.recovery83.read-only-complete-tree-review.v1",status:"PASS_COMPLETE_READONLY_TREE_RECONCILIATION",parent:P.parent,parent_tree:P.parent_tree,candidate_tree:P.candidate_tree,complete_file_roster:P.files,complete_beforeimages:beforeimages,complete_directories:directories,complete_checks:checks,check_count:checks.length,complete_nodes:[...nodes.values()],external_mutations:0,old_publisher_replayed:false,actual_native:false};
}