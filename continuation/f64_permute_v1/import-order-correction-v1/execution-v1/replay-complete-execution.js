// Complete fixed declaration replay for the physical unit54 import-order correction.
// The entire prior R10 replay is executed unchanged; no HIA/native/Torch execution occurs here.
function createImportOrderExecutionReplay(H){
 const enc=x=>JSON.stringify(x,null,2)+"\n",copy=x=>JSON.parse(JSON.stringify(x));
 const stable=x=>Array.isArray(x)?x.map(stable):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,stable(x[k])])):x;
 const eq=(a,b)=>JSON.stringify(stable(a))===JSON.stringify(stable(b));
 async function run(I,readWhole,capture){
  const checks=[],reads=[],captures=[],need=(x,s)=>{if(!x)throw Error("import-order execution replay: "+s);checks.push(s);};
  async function take(p,label){const raw=await readWhole(p);need(typeof raw==="string","whole UTF8 "+label);const got=H.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>got[k]===p[k]),"whole physical identity "+label);reads.push({label,pin:copy(p)});return raw;}
  async function captured(role,pin,raw){need(["blob_sha","bytes","sha256"].every(k=>H.identity(raw)[k]===pin[k]),"entire captured output "+role);captures.push({role,pin});if(capture)await capture({role,pin,raw});}
  need(I.schema==="heptatorch.import-order.complete-execution-replay-input.v1","fixed current replay input");
  const snap=JSON.parse(await take(I.snapshot,"actual canonical before and SOURCE snapshot"));
  need(snap.actual_canonical_before_commit.sha==="361382083582499e1466af6d7481531e748b5a8a"&&snap.actual_source_commit.sha==="a24b1caec67232f57cc04624359bfe0aac4e1707"&&snap.actual_source_commit.tree.sha==="618f60316b603ca3a982a7fcc5e3924381f91860"&&snap.actual_source_commit.parents.length===1&&snap.actual_source_commit.parents[0].sha===snap.actual_canonical_before_commit.sha,"actual exact SOURCE snapshot and canonical parent");
  need(snap.verified_before_paths.length===11&&I.production.length===11&&new Set(I.production.map(r=>r.path)).size===11,"eleven unique actual production paths");
  for(const row of I.production){const v=snap.verified_before_paths.find(x=>x.role===row.role);need(!!v&&eq(v.before,row.before)&&v.path===row.path&&v.actual_tree_entry.sha===row.before.blob_sha&&v.actual_source_snapshot_entry.sha===row.before.blob_sha,"actual two-tree complete before "+row.role);}
  const previousCode=await take(I.previous.program,"complete unchanged preceding replay program"),previousInput=JSON.parse(await take(I.previous.input,"complete unchanged preceding replay input")),previousCaptured={};
  const previousRunner=Function("H",previousCode+";return createTerminalEventExecutionReplay(H)")(H);
  const previous=await previousRunner.run(previousInput,p=>take(p,"unchanged previous replay input"),r=>{previousCaptured[r.role]=r;});
  const previousRaw=enc(previous);
  need(previousRaw===await take(I.previous.complete_return,"entire actual preceding replay return"),"entire preceding complete replay reproduced");
  need(previous.checks===873&&previous.complete_inverse_rows.length===11&&previous.actual_CPython===false&&previous.actual_native===false&&previous.actual_Torch===false,"whole prior finite proof retained without execution transfer");
  await captured("previous_complete_replay_return",I.previous.complete_return,previousRaw);
  const chainCode=await take(I.programs.chain,"whole unchanged chain builder"),adapterCode=await take(I.programs.adapter,"whole unchanged adapter"),inverseCode=await take(I.programs.inverse,"whole current inverse builder");
  need(eq(I.programs.chain,previousInput.programs.chain)&&eq(I.programs.adapter,previousInput.programs.adapter),"original chain and adapter programs unchanged");
  const F=Function(chainCode+";return buildActualFailureRepairDeclarations")(),A=Function(adapterCode+";return declarationHelpers")()(H),J=Function("H",inverseCode+";return createImportOrderDeclarationInverse(H)")(H);
  const beforeRaw=await take(previousInput.after_chain_input,"complete actual prior chain input"),before=JSON.parse(beforeRaw),afterRaw=await take(I.chain.input,"complete current chain input"),after=JSON.parse(afterRaw),restored=copy(after);
  for(const key of ["prefix","source_commit","source_tree","source_provenance","public_contract","source_contract","native_contract"])restored[key]=copy(before[key]);restored.builders.root19=copy(before.builders.root19);
  need(enc(restored)===beforeRaw,"whole chain input inverse changes only actual identities, provenance and exact Root19 binding");
  need(after.source_commit===snap.actual_source_commit.sha&&after.source_tree===snap.actual_source_commit.tree.sha&&before.source_commit==="1ebef4628e0cc59b9d06803c79077cc79edc4188","actual immediate SOURCE publications");
  need(before.public_contract.blob_sha==="2c766e05cc3acdfd46c531eef94b37b1d0886626"&&after.public_contract.blob_sha==="efb834fdccb5c1a2dc2b74e6a41fba536025bbe6"&&before.source_contract.blob_sha==="7f8e2e77406cd0925cc71ea0693cbb59f61d9331"&&after.source_contract.blob_sha==="191540daad5585891282fffd02662cdc661b0a61"&&before.native_contract.blob_sha==="948455b69b76892f3f644aadf1aa3dc3ee58b344"&&after.native_contract.blob_sha==="cc4d4d03dbe5f6819a106dcf1a928ae9e6e449f1","exact current public/SOURCE/native identity transitions");
  const oldS=JSON.parse(await take(before.source_contract,"whole original SOURCE")),S=JSON.parse(await take(after.source_contract,"whole current SOURCE"));
  need(eq(S.complete_source_identity,oldS.complete_source_identity)&&eq(S.complete_counts,oldS.complete_counts)&&eq(S.qualification_only_counts,oldS.qualification_only_counts)&&eq(S.limits,oldS.limits),"entire aggregate, main/probe populations and limits unchanged");
  const RI=JSON.parse(await take(I.root19_complete_derivation,"complete Root19 two-identity derivation")),rb=await take(before.builders.root19,"entire original Root19 builder"),ra=await take(after.builders.root19,"entire current Root19 builder");
  need(RI.complete_before_utf8===rb&&RI.complete_after_utf8===ra&&RI.complete_inverse_utf8===rb&&RI.literal_edits.length===2&&eq(RI.before,before.builders.root19)&&eq(RI.after,after.builders.root19),"complete Root19 before/after/whole inverse");
  const oldN=before.native_contract,newN=after.native_contract;
  need(eq(RI.literal_edits,[{before:oldN.blob_sha,after:newN.blob_sha},{before:oldN.sha256,after:newN.sha256}]),"only exact current native blob/SHA literals");
  let f=rb,r=ra;for(const e of RI.literal_edits){need(f.split(e.before).length===2,"unique Root19 forward");f=f.replace(e.before,e.after);}for(const e of [...RI.literal_edits].reverse()){need(r.split(e.after).length===2,"unique Root19 inverse");r=r.replace(e.after,e.before);}need(f===ra&&r===rb,"whole Root19 two-literal forward/inverse");
  need(RI.preserved_previous_inverse.complete_utf8===await take(RI.preserved_previous_inverse.pin,"complete older Root19 inverse"),"whole older Root19 proof retained");
  const generated=[],current=await F(copy(after),A,p=>take(p,"current chain input"),r=>generated.push(r)),currentRaw=enc(current);
  need(currentRaw===await take(I.chain.complete_return,"entire expected current chain return"),"entire current chain return reproduced");
  need(current.complete_checks.length===223&&generated.length===19&&eq(current.counts,{original135:135,typed126:126,fixed_reference21:21,nativeMSE15:15,shared1:1,original_comparisons:554,root19:120,scalar:148,saved:65,view:49}),"all original chain populations and checks");
  const currentBodies=new Map();
  for(const out of generated){need(out.raw===await take(out.pin,"whole actual current chain output "+out.role),"whole current chain after "+out.role);currentBodies.set(out.pin.path,out.raw);await captured("chain_"+out.role,out.pin,out.raw);}
  await captured("current_complete_chain_return",I.chain.complete_return,currentRaw);
  const gates={},spec={sub12:["buildF64Sub12Diagnostic",122],sub18:["buildF64Sub18OneSidedDiagnostic",82],mse20:["buildMSEBinary20Diagnostic",106]};
  for(const[kind,[name,count]]of Object.entries(spec)){
   const K=I.diagnostics[kind],oldK=previousInput.diagnostics[kind];
   need(eq(K.builder,oldK.builder)&&eq(K.fixed_dependencies,oldK.fixed_dependencies),"whole original fixed builder and all dependencies "+kind);
   const code=await take(K.builder,kind+" unchanged builder"),B=Function(code+";return "+name)(),biRaw=await take(oldK.after_input,kind+" whole actual prior input"),bi=JSON.parse(biRaw),ai=JSON.parse(await take(K.input,kind+" current input")),restore=copy(ai);
   restore.source_publication_commit=bi.source_publication_commit;for(const role of ["public","source","native","typed","binding"])restore.roles[role]=copy(bi.roles[role]);
   need(enc(restore)===biRaw,"whole current gate input inverse and unchanged exact provider units "+kind);
   need(eq(ai.roles.public,after.public_contract)&&eq(ai.roles.source,after.source_contract)&&eq(ai.roles.native,after.native_contract)&&eq(ai.roles.typed,current.roles.T)&&eq(ai.roles.binding,current.roles.B)&&ai.source_publication_commit===after.source_commit,"exact five current gate roles and real SOURCE commit "+kind);
   const bodies={};for(const p of [...K.fixed_dependencies,...Object.values(ai.roles),...ai.units])bodies[p.path]=await take(p,kind+" entire bound provider");
   for(const p of ai.units)need(S.complete_units.some(r=>eq(r,p)),"whole current complete HIA provider "+kind+" "+p.name);
   const value=B(copy(ai),bodies,A),raw=enc(value);need(raw===await take(K.complete_return,kind+" whole expected return"),"entire original gate builder return "+kind);
   need(value.check_count===count&&value.actual_CPython===false&&value.actual_native===false&&value.actual_Torch===false,"all original gate checks and no execution qualification "+kind);
   need(value.complete_diagnostic_utf8===await take(K.diagnostic,kind+" whole actual production diagnostic"),"entire actual current diagnostic "+kind);
   need(enc(B(copy(ai),Object.fromEntries(Object.keys(bodies).reverse().map(k=>[k,bodies[k]])),A))===raw,"complete provider-order invariant return "+kind);
   currentBodies.set(K.diagnostic.path,value.complete_diagnostic_utf8);gates[kind]={builder:K.builder,before:oldK.after_diagnostic,after:K.diagnostic,complete_return:K.complete_return,checks:count};
   await captured(kind+"_complete_return",K.complete_return,raw);
  }
  const ID=JSON.parse(await take(I.inverse_builder_derivation,"whole inverse builder derivation")),oldInverseCode=await take(previousInput.programs.inverse,"whole unchanged preceding inverse builder");
  need(ID.complete_before_utf8===oldInverseCode&&ID.complete_after_utf8===inverseCode&&ID.complete_inverse_utf8===oldInverseCode&&ID.helper_bytes_unchanged===true&&oldInverseCode.includes(ID.whole_original_compare_get_apply_helpers)&&inverseCode.includes(ID.whole_original_compare_get_apply_helpers),"entire unchanged inverse algebra and complete builder derivation");
  const inverseRows=[];
  for(const row of I.production){
   const old=previous.complete_inverse_rows.find(x=>x.role===row.role),previousRaw=await take(row.previous_inverse,"whole immediate previous inverse "+row.role),previousInverse=JSON.parse(previousRaw);
   need(!!old&&eq(old.after,row.before)&&eq(old.inverse,row.previous_inverse)&&previousCaptured[row.role+"_inverse"].raw===previousRaw,"entire reproduced preceding inverse and before join "+row.role);
   const beforeBody=previousInverse.complete_after_utf8,afterBody=currentBodies.get(row.path);need(typeof afterBody==="string"&&beforeBody===await take(row.before,"whole actual declaration before "+row.role),"complete current production bodies "+row.role);
   const value=J.build(row.role,beforeBody,afterBody,row.before,row.after,previousRaw),raw=enc(value);
   need(raw===await take(row.inverse,"whole current inverse "+row.role),"entire current inverse reproduced "+row.role);
   inverseRows.push({role:row.role,before:row.before,after:row.after,inverse:row.inverse,previous_inverse:row.previous_inverse,checks:value.checks,edits:value.complete_identity_edits.length});await captured(row.role+"_inverse",row.inverse,raw);
  }
  need(inverseRows.reduce((n,r)=>n+r.edits,0)===226&&inverseRows.reduce((n,r)=>n+r.checks,0)===1330&&inverseRows.filter(r=>r.before.blob_sha!==r.after.blob_sha).length===10,"exact complete inverse census and unchanged pending binding");
  return {schema:"heptatorch.import-order.complete-execution-replay-return.v1",status:"PASS_COMPLETE_SOURCE_ONLY_EXECUTION_DECLARATION_REPLAY",source_snapshot:after.source_commit,source_tree:after.source_tree,canonical_production_before:snap.actual_canonical_before_commit.sha,checks:checks.length,complete_checks:checks,complete_input_reads:reads,complete_captures:captures,previous_complete_replay_return:I.previous.complete_return,previous_complete_replay_checks:previous.checks,current_chain:{complete_return:I.chain.complete_return,roles:current.roles,outputs:current.outputs,counts:current.counts},diagnostics:gates,complete_inverse_rows:inverseRows,all_original_populations_numerical_controls_and_process_obligations_preserved:true,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,full_PyTorch_qualified:false,refs_written:false};
 }
 return {run};
}
