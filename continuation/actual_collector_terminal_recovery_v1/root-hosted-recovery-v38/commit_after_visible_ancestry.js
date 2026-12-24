async function commitVerifiedFiles(label,message,pins,H,G,T,load,store,additionalParents=[]){
 const repo="TrillionniumFoundation/HeptaTorch",branch="hia/continuation-20261215",head=load("Root:CurrentHead"),tree=load("Root:CurrentTree");
 const lease=await G.getJSON("/git/ref/heads/"+branch);if(lease.object.sha!==head)throw Error("changed branch lease");
 const plan=await G.plan(tree,pins.map(p=>({path:p.path,blob_sha:p.blob_sha,before:p.before??null,mode:"100644"})));await G.createAndVerify(plan,label+":Tree");
 const r=await T.commit({repository_full_name:repo,parent_sha:head,additional_parent_shas:additionalParents,tree_sha:plan.expected_tree,message});const sha=r.structuredContent?.sha;if(r.isError||!sha)throw Error("missing created commit");
 const result={commit:sha,parent:head,additional_parents:additionalParents,tree:plan.expected_tree,files:pins.length};store(label+":PendingRef",result);
 const c=await G.getJSON("/git/commits/"+sha);if(c.tree.sha!==plan.expected_tree||JSON.stringify(c.parents.map(x=>x.sha))!==JSON.stringify([head,...additionalParents]))throw Error("whole commit parents/tree mismatch");
 const ahead=await G.getJSON("/compare/"+head+"..."+sha+"?per_page=1&page=2");if(ahead.status!=="ahead"||ahead.behind_by!==0||ahead.merge_base_commit?.sha!==head)throw Error("new commit ancestry not yet visible");store(label+":VisibleAncestry",{status:ahead.status,ahead_by:ahead.ahead_by,behind_by:ahead.behind_by,merge_base:ahead.merge_base_commit.sha});
 const rr=await T.ref({repository_full_name:repo,branch_name:branch,sha,expected_sha:head,force:false});store(label+":RefResult",rr);
 let now;for(let readAttempt=0;readAttempt<4;readAttempt++){now=await G.getJSON("/git/ref/heads/"+branch);if(now.object.sha===sha)break;if(now.object.sha!==head||readAttempt===3)throw Error("ref readback mismatch");await new Promise(resolve=>setTimeout(resolve,750));}
 store("Root:CurrentHead",sha);store("Root:CurrentTree",plan.expected_tree);store(label+":Published",result);store(label+":PendingRef",null);return result;
}