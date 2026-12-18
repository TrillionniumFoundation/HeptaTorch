(async function publishExact(C){
const R="TrillionniumFoundation/HeptaTorch",root="/workspace/scratch/26f138161a0c/heptatorch-ng6-r151";
function u(r){if(r.isError)throw Error(JSON.stringify(r));return r.structuredContent||JSON.parse(r.content.find(x=>x.type==="text").text);}
async function save(n,q){const raw=JSON.stringify(q,null,2)+"\n";const p=u(await tools.mcp__codex_apps__github_create_blob({repository_full_name:R,content:raw,encoding:"utf-8"}));if(u(await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:R,blob_sha:p.sha})).content!==raw)throw Error("offline receipt full Git readback");const records=load("offline_publication_receipts")||[];records.push({name:n,blob:p.sha,content:raw});store("offline_publication_receipts",records);notify({receipt:n,blob:p.sha});}
async function head(){const q=u(await tools.mcp__codex_apps__github_fetch({url:"https://api.github.com/repos/"+R+"/branches/main"}));return typeof q.content==="string"?JSON.parse(q.content):q;}
const files=C.entries.map(e=>({path:e.path,sha:e.blob})),names=files.map(e=>e.path).sort();if(names.length!==new Set(names).size)throw Error("duplicate path");
for(let i=0;i<3;i++){
 const b=await head(),parent=b.commit.sha;const t=u(await tools.mcp__codex_apps__github_create_tree({repository_full_name:R,base_tree_sha:b.commit.commit.tree.sha,tree_elements:files.map(e=>({...e,mode:"100644",type:"blob"}))}));
 const commit=u(await tools.mcp__codex_apps__github_create_commit({repository_full_name:R,parent_sha:parent,tree_sha:t.sha,message:C.message})).sha;
 await save(C.name+"-proposal-"+i+".json",{parent,commit,tree:t.sha,files});
 let update;try{update=await tools.mcp__codex_apps__github_update_ref({repository_full_name:R,branch_name:"main",expected_sha:parent,sha:commit,force:false});}catch(e){update={error:String(e)};}
 const n=await head();let ok=n.commit.sha===commit;if(!ok){const c=u(await tools.mcp__codex_apps__github_compare_commits({repo_full_name:R,base:commit,head:n.commit.sha}));ok=c.status==="ahead"&&c.behind_by===0;}
 if(!ok){if(n.commit.sha===parent)throw Error("unknown unchanged-main CAS; no replay "+JSON.stringify(update));continue;}
 const c=u(await tools.mcp__codex_apps__github_compare_commits({repo_full_name:R,base:parent,head:commit}));
 if(c.too_large||c.files.length!==names.length||c.files.some(e=>e.status!=="added")||JSON.stringify(c.files.map(e=>e.filename).sort())!==JSON.stringify(names))throw Error("complete exact added path compare");
 const report={status:"PASS_FULL_OBJECT_EXACT_PATHS_AND_MAIN_READBACK",parent,commit,main:n.commit.sha,files,force:false,attempt:i};
 await save(C.name+"-publication.json",report);store(C.name+"_commit",commit);return {commit,main:n.commit.sha,files:files.length};
}throw Error("fresh CAS exhausted; retained all proposals");
})
