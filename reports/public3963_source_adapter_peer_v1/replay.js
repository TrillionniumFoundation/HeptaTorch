function replayPublic3963FinitePeer(U,G){
 const id=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const p3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
 const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const pin=p=>Object.fromEntries(["path","blob_sha","bytes","sha256"].filter(k=>p[k]!==undefined).map(k=>[k,p[k]]));
 return async function replay(P,readRaw,capture){
  const checks=[],reads=[],cache={};
  const check=(ok,label)=>{if(!ok)throw Error("public3963 finite replay: "+label);checks.push({label,pass:true});};
  check(typeof capture==="function","explicit complete-return capture before comparison");
  check(P.schema==="heptatorch.public3963.finite-peer-replay-input.v1","fixed finite replay scope");
  const allowed={};
  for(const p of [P.reviewer,P.identity_reviewer,P.fixed_input,P.expected_peer_return,P.expected_identity_return,P.author_ready,P.author_roster,P.source_identity_library,P.git_identity_library,...P.complete_review_source_inputs]){
   check(!allowed[p.blob_sha]||same(p3(allowed[p.blob_sha]),p3(p)),"unambiguous physical source identity");
   allowed[p.blob_sha]=pin(p);
  }
  async function get(p){
   const q=pin(p);
   check(allowed[q.blob_sha]&&same(p3(allowed[q.blob_sha]),p3(q))&&q.bytes<=900000,"exact physical allowlist only");
   if(Object.prototype.hasOwnProperty.call(cache,q.blob_sha))return cache[q.blob_sha];
   const raw=await readRaw(q);
   check(typeof raw==="string"&&same(id(raw),p3(q)),"whole callback EOF Git SHA identity "+q.blob_sha);
   cache[q.blob_sha]=raw;reads.push({pin:q,identity:id(raw),source:"ONE_COMPLETE_CALLBACK_NOT_A_CLAIM_OF_NETWORK_IF_CALLER_CACHED"});return raw;
  }
  for(const p of Object.values(allowed))await get(p);
  const I=JSON.parse(await get(P.fixed_input)),a=JSON.parse(await get(P.author_ready)),roster=JSON.parse(await get(P.author_roster)),cp=JSON.parse(await get(I.checkpoint));
  check(same(a.publication_roster,P.author_roster),"final author exact publication roster");
  check(same(a.final_exact_bindings.activation_contract,I.final_activation_contract)&&same(a.final_exact_bindings.automatic_workflow,I.final_workflow),"final author two files equal finite review targets");
  const expected=cp.stable_production.map(x=>({path:x.path,...p3(x.after)})).concat([I.final_activation_contract,I.final_workflow].map(pin)).sort((a,b)=>a.path.localeCompare(b.path));
  const production=roster.rows.filter(r=>r.kind==="production").map(pin).sort((a,b)=>a.path.localeCompare(b.path));
  check(roster.production_count===68&&production.length===68&&new Set(production.map(p=>p.path)).size===68,"final68 complete production declaration");
  check(same(expected,production),"all66 checkpoint identities unchanged and only final two added");
  check(a.actual_CPython===false&&a.actual_native===false&&a.actual_Torch===false&&a.refs_written===false,"author does not confer actual qualification");
  const review=new Function(await get(P.reviewer)+";return reviewPublic3963SourceAdapters;")()(U,G);
  let primary;
  try{primary=await review(I,get);}
  catch(error){capture({phase:"finite-public-adapter-review",returned:false,original_error:error});throw error;}
  capture({phase:"finite-public-adapter-review",returned:true,complete_return:primary});
  const primaryRaw=JSON.stringify(primary,null,2)+"\n";
  capture({phase:"finite-public-adapter-review-serialization",returned:true,complete_raw:primaryRaw,identity:id(primaryRaw)});
  const finalReview=new Function(await get(P.identity_reviewer)+";return reviewPublic3963FinalIdentityClosure;")()(U,G);
  let identity;
  try{identity=await finalReview(I,get);}
  catch(error){capture({phase:"complete-final-identity-review",returned:false,original_error:error});throw error;}
  capture({phase:"complete-final-identity-review",returned:true,complete_return:identity});
  const identityRaw=JSON.stringify(identity,null,2)+"\n";
  capture({phase:"complete-final-identity-review-serialization",returned:true,complete_raw:identityRaw,identity:id(identityRaw)});
  const expectedPrimaryRaw=await get(P.expected_peer_return),expectedIdentityRaw=await get(P.expected_identity_return);
  function deterministic(raw){
   const value=JSON.parse(raw);
   check(Array.isArray(value.complete_NON_NATIVE_models)&&value.complete_NON_NATIVE_models.length===10,"exact10 negative model results");
   for(const row of value.complete_NON_NATIVE_models){
    check(row.rejected===true&&typeof row.complete_error_descriptor.stack==="string"&&row.complete_error_descriptor.stack.length>0,"full actual runtime error stack retained in original return");
    delete row.complete_error_descriptor.stack;
   }
   return JSON.stringify(value,null,2)+"\n";
  }
  const stablePrimary=deterministic(primaryRaw),stableExpected=deterministic(expectedPrimaryRaw);
  capture({phase:"stable-comparison-inputs",returned:true,complete_current_projection:stablePrimary,current_identity:id(stablePrimary),expected_identity:id(stableExpected),removed_fields:"Only complete_NON_NATIVE_models[0..9].complete_error_descriptor.stack; originals preserved in both immutable full returns"});
  check(stablePrimary===stableExpected,"entire stable finite SOURCE result exact");
  check(identityRaw===expectedIdentityRaw,"entire final identity SOURCE result exact");
  check(primary.checks===435&&identity.checks===444,"frozen finite review populations879");
  return {schema:"heptatorch.public3963.finite-peer-fresh-replay.v1",status:"PASS_FULL_BOUNDED_SOURCE_FRESH_REPLAY_ONLY",complete_checks:checks,checks:checks.length,complete_reader_inputs:reads,complete_read_callbacks:reads.length,complete_read_bytes:reads.reduce((n,r)=>n+r.pin.bytes,0),reviewer:P.reviewer,identity_reviewer:P.identity_reviewer,fixed_input:P.fixed_input,author_ready:P.author_ready,author_roster:P.author_roster,complete_original_main_return:id(primaryRaw),complete_original_identity_return:id(identityRaw),expected_main_return:P.expected_peer_return,expected_identity_return:P.expected_identity_return,complete_stable_projection:id(stablePrimary),stable_projection_equal:true,whole_identity_return_equal:true,original_error_stacks_claimed_equal:false,source_checks:879,NON_NATIVE_negative_models:10,actual_CPython:false,actual_native:false,actual_Torch:false,whole64_graph_reexecuted:false,original135_numerical_suite_executed:false,refs_written:false};
 };
}
