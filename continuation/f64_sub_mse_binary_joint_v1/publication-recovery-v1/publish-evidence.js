async function publishR4Evidence(maxBatches,T,load,store,emit){
 const repo="TrillionniumFoundation/HeptaTorch",bootSHA="e3067b80a6b8cfc3908c20650f3694b394c170bf",planSHA="d5308da384e432779805faf95d36ab8f9ced3f40";
 async function body(sha){const r=await T.mcp__codex_apps__github_fetch_blob({repository_full_name:repo,blob_sha:sha});if(typeof r.structuredContent?.content!=="string")throw Error("physical recovery body unavailable "+sha);return r.structuredContent.content;}
 let b=load("Recovery:Bootstrap");if(!b)b=JSON.parse(await body(bootSHA));
 const H=Function("return ("+b.identity_code+")")()();store("Recovery:TreeIdentityCode",b.tree_identity_code);store("Recovery:Bootstrap",b);
 let plan=load("Recovery:EvidenceBatchPlan");if(!plan){const raw=await body(planSHA);if(H.identity(raw).blob_sha!==planSHA)throw Error("batch plan identity mismatch");plan=JSON.parse(raw);store("Recovery:EvidenceBatchPlan",plan);}
 const G=Function(b.publisher_code+";return createRecoveryPublisher")()(H,T,load,store);
 let ref=await G.getJSON("/git/ref/heads/"+plan.branch),head=ref.object.sha,c=await G.getJSON("/git/commits/"+head),ordinal=0;
 if(head===plan.start_commit){if(c.tree.sha!==plan.start_tree)throw Error("start tree differs");}
 else{const m=c.message.match(/^Publish R4 evidence batch ([0-9]+) of 23\n/);if(!m||!c.message.includes("Plan "+planSHA))throw Error("unknown branch head; inspect before continuing");ordinal=Number(m[1]);if(ordinal<1||ordinal>23)throw Error("invalid batch ordinal");}
 const done=[];
 for(let n=ordinal+1;n<=Math.min(plan.batches.length,ordinal+maxBatches);n++){
  const batch=plan.batches[n-1],p=await G.plan(c.tree.sha,batch.changes),receipt=await G.createAndVerify(p,"Recovery:EvidenceTree:"+n);
  const message="Publish R4 evidence batch "+n+" of 23\n\nPlan "+planSHA+". Add "+batch.changes.length+" complete derivation records ("+batch.bytes+" bytes) without changing production or workflow inputs. Preserve source snapshot "+b.source_commit+" and all 377 immutable SOURCE bindings. Original complete target tree "+plan.target_tree+". Native qualification remains pending actual CI.";
  const cr=await T.mcp__codex_apps__github_create_commit({repository_full_name:repo,parent_sha:head,tree_sha:receipt.tree,message});
  store("Recovery:EvidenceCommitCreate:"+n,cr);const sha=cr.structuredContent?.sha;if(!sha)throw Error("inspect stored commit creation for batch "+n);
  const got=await G.getJSON("/git/commits/"+sha);if(got.tree.sha!==receipt.tree||got.parents.length!==1||got.parents[0].sha!==head||got.message!==message)throw Error("new evidence commit differs");
  store("Recovery:EvidencePrepared:"+n,{commit:sha,tree:receipt.tree,parent:head,ordinal:n});emit({preparedBatch:n,commit:sha,tree:receipt.tree});
  const check=await G.getJSON("/git/ref/heads/"+plan.branch);if(check.object.sha!==head)throw Error("branch changed before update");
  const u=await T.mcp__codex_apps__github_update_ref({repository_full_name:repo,branch_name:plan.branch,expected_sha:head,force:false,sha});store("Recovery:EvidenceRefResult:"+n,u);
  const after=await G.getJSON("/git/ref/heads/"+plan.branch);let branchReadback=null;if(after.object.sha===head)branchReadback=await G.getJSON("/branches/"+plan.branch);if(after.object.sha!==sha&&!(branchReadback?.name===plan.branch&&branchReadback?.commit?.sha===sha))throw Error("evidence ref update unverified at batch "+n+": "+JSON.stringify(u.structuredContent||u.content));if(branchReadback)store("Recovery:EvidenceReadbackLag:"+n,{ref:after,branch:branchReadback});
  const record={ordinal:n,commit:sha,tree:receipt.tree,parent:head,paths:batch.changes.length,bytes:batch.bytes,remote_ref_verified:true};done.push(record);const ledger=load("Recovery:EvidenceLedger")||[];ledger.push(record);store("Recovery:EvidenceLedger",ledger);
  head=sha;c=got;store("Root:CurrentHead",head);store("Root:CurrentTree",c.tree.sha);emit({publishedBatch:n,commit:sha,paths:record.paths,bytes:record.bytes});
  if(n===plan.batches.length&&c.tree.sha!==plan.target_tree)throw Error("complete target tree differs after all batches");
 }
 return{head,tree:c.tree.sha,completed_through:ordinal+done.length,total_batches:plan.batches.length,published:done,complete_target_reached:c.tree.sha===plan.target_tree};
}