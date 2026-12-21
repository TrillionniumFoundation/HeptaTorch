
function createPublisher121(tools,load,store,U){
const repo="TrillionniumFoundation/HeptaTorch",base="https://api.github.com/repos/"+repo;
const need=(ok,msg)=>{if(!ok)throw Error(msg);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const triple=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
const clean=r=>({path:r.path,mode:r.mode,type:r.type,sha:r.sha});
const norm=rows=>rows.map(clean).sort((a,b)=>a.path.localeCompare(b.path));
async function put(scope,path,raw){
 const pin=U.pin(raw),key=scope+":"+pin.blob_sha;need(pin.bytes<=675000,"bounded text");
 if(load(key+":complete")){const d=load(key+":complete");need(d.path===path,"explicit alias");return d;}
 need(!load(key+":entered"),"no uncertain blob replay");store(key+":entered",true);
 const p=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:repo,blob_sha:pin.blob_sha});store(key+":probe",p);
 if(p.structuredContent?.error_code==="NOT_FOUND"){
 const m=await tools.mcp__codex_apps__github_create_blob({repository_full_name:repo,content:raw,encoding:"utf-8"});store(key+":create",m);
 need(!m.isError&&m.structuredContent?.sha===pin.blob_sha,"uncertain blob create");
 const r=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:repo,blob_sha:pin.blob_sha});store(key+":readback",r);
 need(!r.isError&&r.structuredContent?.content===raw,"whole blob readback");
 }else need(!p.isError&&p.structuredContent?.content===raw,"existing blob or uncertain GET");
 const row={path,...pin,mode:"100644",before:null};store("Root121:raw:"+pin.blob_sha,raw);store(key+":complete",row);return row;
}
async function readTree(sha){
 need(!(load("dev_forbidden_trees")||[]).includes(sha),"fenced tree");
 const c=load("Root121:tree:"+sha);if(c)return c;
 const q=await tools.mcp__codex_apps__github_fetch({url:base+"/git/trees/"+sha});store("Root121:tree-read:"+sha,q);
 need(!q.isError&&typeof q.structuredContent?.content==="string","whole tree GET");const d=JSON.parse(q.structuredContent.content);
 need(d.sha===sha&&d.truncated===false&&U.treeSha(d.tree)===sha,"complete Git tree");store("Root121:tree:"+sha,d);return d;
}
async function plan(scope,head,tree,files){
 need(!load(scope+":plan-entered"),"plan entered");store(scope+":plan-entered",true);
 const seen=new Set(),trie={children:{},files:{}};
 for(const row of files){
 need(typeof row.path==="string"&&!row.path.startsWith("/")&&!row.path.includes("\\")&&row.path.split("/").every(p=>p&&p!=="."&&p!=="..")&&!seen.has(row.path),"unique target");seen.add(row.path);
 const raw=load("Root121:raw:"+row.blob_sha);need(typeof raw==="string"&&same(U.pin(raw),triple(row)),"whole after "+row.path);
 if(row.before){const old=load("Root121:raw:"+row.before.blob_sha);need(typeof old==="string"&&same(U.pin(old),triple(row.before)),"whole before "+row.path);}
 let node=trie;const ps=row.path.split("/");for(const p of ps.slice(0,-1))node=node.children[p]??={children:{},files:{}};node.files[ps.at(-1)]=row;
 }
 const nodes=[],before=[];
 async function walk(node,oldSha,path){
 const original=oldSha?(await readTree(oldSha)).tree.map(clean):[],map=new Map(original.map(r=>[r.path,r]));
 for(const[name,child]of Object.entries(node.children).sort()){need(!node.files[name],"file-directory collision");const o=map.get(name);need(!o||o.type==="tree","directory role");const sha=await walk(child,o?.sha||null,path?path+"/"+name:name);map.set(name,{path:name,mode:"040000",type:"tree",sha});}
 for(const[name,row]of Object.entries(node.files).sort()){
 const o=map.get(name);if(row.before)need(o?.type==="blob"&&o.sha===row.before.blob_sha&&o.mode===(row.mode||"100644"),"exact before "+row.path);else need(o===undefined,"new path absent "+row.path);
 need(!o||o.sha!==row.blob_sha,"real delta");before.push({path:row.path,before:o||null,after:row.blob_sha});map.set(name,{path:name,mode:row.mode||"100644",type:"blob",sha:row.blob_sha});}
 const entries=[...map.values()],sha=U.treeSha(entries);need(!(load("dev_forbidden_trees")||[]).includes(sha),"fenced plan");
 const changed=entries.filter(r=>!original.some(o=>same(clean(o),clean(r))));nodes.push({path,before:oldSha,after:sha,original,entries,changed});return sha;
 }
 const P={scope,parent:head,parent_tree:tree,root:await walk(trie,tree,""),files,nodes,before};store(scope+":plan",P);return P;
}

async function makeNode(scope,node){
const key=scope+":node:"+node.after;if(load(key+":complete"))return load(key+":complete");
need(!load(key+":entered"),"no uncertain tree replay");need(!(load("dev_forbidden_trees")||[]).includes(node.after),"fenced tree mutation");store(key+":entered",true);
try{
 const p=await tools.mcp__codex_apps__github_fetch({url:base+"/git/trees/"+node.after});store(key+":probe",p);let r=p;
 if(p.structuredContent?.error_code==="NOT_FOUND"){const a={repository_full_name:repo,tree_elements:node.full?node.entries:node.changed};if(!node.full)a.base_tree_sha=node.before;
 const m=await tools.mcp__codex_apps__github_create_tree(a);store(key+":create",m);need(!m.isError&&m.structuredContent?.sha===node.after,"uncertain tree create");
 r=await tools.mcp__codex_apps__github_fetch({url:base+"/git/trees/"+node.after});store(key+":readback",r);}
 need(!r.isError&&typeof r.structuredContent?.content==="string","whole created tree GET");const d=JSON.parse(r.structuredContent.content);
 need(d.sha===node.after&&d.truncated===false&&U.treeSha(d.tree)===d.sha&&same(norm(d.tree),norm(node.entries)),"whole delta and siblings");
 store("Root121:tree:"+d.sha,d);store(key+":complete",{path:node.path,sha:d.sha,entries:d.tree.length});return load(key+":complete");
}catch(error){const f=load("dev_forbidden_trees")||[];if(!f.includes(node.after)){f.push(node.after);store("dev_forbidden_trees",f);}store(key+":failure",{message:String(error),fenced:node.after});throw error;}
}
async function materialize(scope){
const P=load(scope+":plan");need(P&&!load(scope+":materialize-entered"),"fresh complete plan");store(scope+":materialize-entered",true);
for(const n of P.nodes){if(n.path!==""&&n.entries.length<=128&&JSON.stringify(n.entries).length<=64000)await makeNode(scope,{...n,full:true});
else{let prev=n.before,rows=n.original.slice();for(const c of n.changed){rows=rows.filter(x=>x.path!==c.path).concat([c]);const after=U.treeSha(rows);await makeNode(scope,{path:n.path,before:prev,after,entries:rows,changed:[c],full:prev===null});prev=after;}need(prev===n.after,"incremental final identity");}}
await readTree(P.root);store(scope+":materialize-complete",P);return P;
}
async function publish(scope,message){
const P=load(scope+":materialize-complete");need(P&&!load(scope+":publish-entered"),"fresh whole tree");store(scope+":publish-entered",true);
const url=base+"/git/ref/heads/hia/continuation-20261215",b=await tools.mcp__codex_apps__github_fetch({url});store(scope+":ref-before",b);need(!b.isError&&JSON.parse(b.structuredContent.content).object.sha===P.parent,"branch changed");
const m=await tools.mcp__codex_apps__github_create_commit({repository_full_name:repo,parent_sha:P.parent,tree_sha:P.root,message});store(scope+":commit-create",m);const sha=m.structuredContent?.sha;need(!m.isError&&/^[0-9a-f]{40}$/.test(sha),"uncertain commit");
const r=await tools.mcp__codex_apps__github_fetch({url:base+"/git/commits/"+sha});store(scope+":commit-read",r);need(!r.isError,"whole commit");const d=JSON.parse(r.structuredContent.content);need(d.sha===sha&&d.tree.sha===P.root&&d.parents.length===1&&d.parents[0].sha===P.parent&&d.message===message,"exact parent/tree/message");
const moved=await tools.mcp__codex_apps__github_update_ref({repository_full_name:repo,branch_name:"hia/continuation-20261215",expected_sha:P.parent,force:false,sha});store(scope+":ref-cas",moved);
const f=await tools.mcp__codex_apps__github_fetch({url});store(scope+":ref-after",f);need(!f.isError&&JSON.parse(f.structuredContent.content).object.sha===sha,"uncertain ref, no replay");
const result={commit:sha,tree:P.root,parent:P.parent,files:P.files.length,ref:"refs/heads/hia/continuation-20261215",whole_delta_verified:true,force:false};store(scope+":complete",result);store("dev_head",sha);store("dev_tree",P.root);return result;
}
return{put,readTree,plan,materialize,publish};
}
return createPublisher121;