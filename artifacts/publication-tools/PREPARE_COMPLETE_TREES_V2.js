async function prepareTrees(rows){
 const hash=eval("("+load("r56:treeHash")+")"),get=eval("("+load("r56:gitGet")+")"),trie={},proof=[];
 for(const row of rows){if(!row.whole_source_verified||!row.path||row.path.startsWith("/")||row.path.split("/").some(x=>!x||x==="."||x==="..")||!/^[a-f0-9]{40}$/.test(row.sha))throw Error("unverified target "+row.path);let node=trie;const parts=row.path.split("/");for(let i=0;i<parts.length-1;i++){node.children??={};if(node.files?.[parts[i]])throw Error("target collision");node=node.children[parts[i]]??={}}node.files??={};const name=parts.at(-1);if(node.files[name]||node.children?.[name])throw Error("duplicate target");node.files[name]=row}
 async function build(old,node,path){
  let previous=[];if(old){let doc=load("r56:tree:"+old);if(!doc){doc=await get("/git/trees/"+old);if(doc.truncated||doc.sha!==old||hash(doc.tree)!==old)throw Error("original complete tree mismatch "+path);store("r56:tree:"+old,doc)}previous=doc.tree}
  const entries=new Map(previous.map(x=>[x.path,{path:x.path,mode:x.mode,type:x.type,sha:x.sha}]));
  for(const [name,child]of Object.entries(node.children??{})){const entry=entries.get(name);if(entry&&entry.type!=="tree")throw Error("directory/file collision");entries.set(name,{path:name,mode:"040000",type:"tree",sha:await build(entry?.sha,child,path?path+"/"+name:name)})}
  for(const [name,row]of Object.entries(node.files??{})){const entry=entries.get(name);if(entry&&entry.type!=="blob")throw Error("file/directory collision");entries.set(name,{path:name,mode:row.mode??entry?.mode??"100644",type:"blob",sha:row.sha})}
  const all=[...entries.values()],expected=hash(all);if(expected===old)return old;
  const delta=all.filter(e=>{const p=previous.find(x=>x.path===e.path);return !p||p.sha!==e.sha||p.mode!==e.mode||p.type!==e.type});
  const args={repository_full_name:"TrillionniumFoundation/HeptaTorch",tree_elements:old?delta:all};if(old)args.base_tree_sha=old;
  const cached=load("r56:tree:"+expected);
  if(cached){if(cached.sha!==expected||cached.truncated||hash(cached.tree)!==expected)throw Error("complete cached tree identity mismatch "+path);const canonical=es=>JSON.stringify(es.map(({path,mode,type,sha})=>({path,mode,type,sha})).sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0));if(canonical(cached.tree)!==canonical(all))throw Error("complete cached tree body mismatch "+path)}
  else{const response=await tools.mcp__codex_apps__github_create_tree(args);if(response.isError||response.structuredContent?.sha!==expected){store("r56:failed-tree-creation",{path,old,expected,args,response,proof});throw Error("created complete tree mismatch "+path)}}
  store("r56:tree:"+expected,{sha:expected,tree:all,truncated:false});proof.push({path,before:old??null,after:expected,whole_before_entries:previous.map(({path,mode,type,sha})=>({path,mode,type,sha})),whole_after_entries:all,exact_delta:delta});store("r56:tree-proof-working",proof);return expected
 }
 const sha=await build(load("r56:base_tree"),trie,"");return{sha,proof}
}
