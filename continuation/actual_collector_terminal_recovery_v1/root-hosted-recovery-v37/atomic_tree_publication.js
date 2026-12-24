function completeAtomicPublicationGit(H,G,T,label,load,store) {
  return {...G,createAndVerify:async(p,key)=>{
    store(label+":AtomicPlan",p);
    const result=await T.mcp__codex_apps__github_create_tree({
      repository_full_name:"TrillionniumFoundation/HeptaTorch",base_tree_sha:p.base_tree,
      tree_elements:p.changes.map(c=>({path:c.path,mode:c.mode||"100644",type:"blob",sha:c.blob_sha}))});
    store(label+":AtomicCreateResult",result);
    if(!result.isError&&result.structuredContent?.sha!==p.expected_tree)throw Error("atomic created tree differs from complete calculated tree");
    const nodes=Object.entries(p.expected_nodes),checks=[];
    for(let i=0;i<nodes.length;i+=4){
      const batch=nodes.slice(i,i+4),out=await Promise.allSettled(batch.map(async([sha,entries])=>{
        const actual=await G.tree(sha,true);
        if(JSON.stringify(actual.tree)!==JSON.stringify(entries))throw Error("complete tree contents differ "+sha);
        return {sha,complete_direct_entries:entries.length,whole_identity_recomputed:true};
      }));
      for(const row of out){if(row.status!=="fulfilled")throw row.reason;checks.push(row.value);}
    }
    store(key,{sha:p.expected_tree,changes:p.changes.length,complete_verified_trees:checks,
      create_tool_reported_error:!!result.isError,ambiguous_create_resolved_by_full_expected_tree_read:!!result.isError});
    return p.expected_tree;
  }};
}
