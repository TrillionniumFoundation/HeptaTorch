async function publishR5Batch(I,H,G,T,load,store){
 const state=load("R5Publish:State");if(!state)throw Error("durable bootstrap must be published first");
 const batch=I.batches[state.next];if(!batch)return{complete:true,state};
 const ref=await G.getJSON("/git/ref/heads/"+I.branch);if(ref.object.sha!==state.head)throw Error("unexpected branch head before batch");
 const verified=load("R5Publish:Verified")||{},needed=batch.files.filter(p=>!verified[p.blob_sha]);
 const rr=await Promise.allSettled(needed.map(async p=>{const r=await T.fetchBlob({repository_full_name:I.repository,blob_sha:p.blob_sha});const raw=r.structuredContent?.content;if(typeof raw!=="string")throw Error("whole physical blob unavailable "+p.path);const id=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])if(id[k]!==p[k])throw Error("whole physical identity "+p.path+" "+k);return id;}));
 for(const r of rr){if(r.status!=="fulfilled")throw r.reason;verified[r.value.blob_sha]=r.value;}store("R5Publish:Verified",verified);
 const plan=await G.plan(state.tree,batch.files.map(p=>({path:p.path,blob_sha:p.blob_sha,before:p.before,mode:"100644"})));
 await G.createAndVerify(plan,"R5Publish:Batch:"+state.next);
 const response=await T.createCommit({repository_full_name:I.repository,parent_sha:state.head,tree_sha:plan.expected_tree,message:"Archive complete R5 six-function relocation SOURCE "+(state.next+1)+"/"+I.batches.length});
 const sha=response.structuredContent?.sha;if(!sha)throw Error("commit not returned");
 const row={index:state.next,commit:sha,parent:state.head,tree:plan.expected_tree,files:batch.files.length,bytes:batch.bytes};
 store("R5Publish:PendingRef",row);
 const c=await G.getJSON("/git/commits/"+sha);if(c.tree.sha!==row.tree||c.parents.length!==1||c.parents[0].sha!==state.head)throw Error("commit readback");
 const write=await T.updateRef({repository_full_name:I.repository,branch_name:I.branch,expected_sha:state.head,sha,force:false});store("R5Publish:LastRefResult",write);
 const read=await G.getJSON("/git/ref/heads/"+I.branch);if(read.object.sha!==sha){const branch=await G.getJSON("/branches/"+encodeURIComponent(I.branch));if(branch.commit.sha!==sha)throw Error("ref readback mismatch");}
 const next={next:state.next+1,head:sha,tree:row.tree,ledger:state.ledger.concat(row)};store("R5Publish:State",next);store("Root:CurrentHead",sha);store("Root:CurrentTree",row.tree);store("R5Publish:PendingRef",null);
 return row;
}