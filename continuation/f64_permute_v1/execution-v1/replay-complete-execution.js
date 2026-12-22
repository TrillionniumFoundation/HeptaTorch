function createPermuteExecutionReplay(H){
 const enc=x=>JSON.stringify(x,null,2)+"\n",copy=x=>JSON.parse(JSON.stringify(x));
 const stable=x=>Array.isArray(x)?x.map(stable):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,stable(x[k])])):x;
 const eq=(a,b)=>JSON.stringify(stable(a))===JSON.stringify(stable(b));
 async function run(I,readWhole,capture){
  const checks=[],reads=[],captures=[],need=(x,s)=>{if(!x)throw Error("permute execution replay: "+s);checks.push(s);};
  async function take(p,label){const raw=await readWhole(p);need(typeof raw==="string","complete raw text "+label);const got=H.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>got[k]===p[k]),"complete physical identity "+label);reads.push({label,pin:copy(p)});return raw;}
  function captured(role,pin,raw){const got=H.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>got[k]===pin[k]),"whole captured "+role);capture({role,pin,raw});captures.push({role,pin});}
  need(I.schema==="heptatorch.permute.complete-execution-replay-input.v1","exact finite input schema");
  const snap=JSON.parse(await take(I.snapshot,"actual source snapshot before"));
  need(snap.actual_source_commit.sha==="1ebef4628e0cc59b9d06803c79077cc79edc4188"&&snap.actual_source_commit.tree.sha==="3066307b75dedd0e2131e470cb7dca6aae06e018"&&snap.actual_source_commit.parents.length===1&&snap.actual_source_commit.parents[0].sha==="a3e88128f2cc0e6d618b337997c08f779e798d29","actual fixed SOURCE commit/tree/Git parent");
  need(I.production.length===11&&new Set(I.production.map(x=>x.role)).size===11&&snap.verified_before_paths.length===11,"eleven complete unique production before/after roles");
  for(const row of I.production){const a=snap.verified_before_paths.find(x=>x.role===row.role);need(!!a&&a.path===row.path&&eq(a.before,row.before)&&a.actual_tree_entry.sha===row.before.blob_sha,"actual same-path SOURCE snapshot before "+row.role);}
  const chainProgram=await take(I.programs.chain,"unchanged declaration chain program"),adapter=await take(I.programs.adapter,"unchanged helper adapter"),inverseProgram=await take(I.programs.inverse,"complete inverse builder");
  const F=Function(chainProgram+";return buildActualFailureRepairDeclarations")(),A=Function(adapter+";return declarationHelpers")()(H),J=Function(inverseProgram+";return createPermuteDeclarationInverse")()(H);
  const beforeRaw=await take(I.before_chain_input,"complete prior chain input"),afterRaw=await take(I.after_chain_input,"complete current chain input"),before=JSON.parse(beforeRaw),after=JSON.parse(afterRaw),restore=copy(after);
  for(const key of ["source_commit","source_tree","source_provenance","prefix","public_contract","source_contract","native_contract"])restore[key]=copy(before[key]);restore.builders.root19=copy(before.builders.root19);
  need(enc(restore)===beforeRaw,"whole current chain input inverse changes only actual snapshot/source/public/native/root19 identity and evidence prefix");
  need(before.source_commit==="5ed9b67544dba89ad9e84d7308ac5750a7c52e80"&&after.source_commit===snap.actual_source_commit.sha&&after.source_tree===snap.actual_source_commit.tree.sha,"consecutive real SOURCE snapshot bindings");
  const RI=JSON.parse(await take(I.root19_builder_inverse,"complete Root19 builder before/after/inverse")),RB=await take(before.builders.root19,"actual prior Root19 builder"),RA=await take(after.builders.root19,"actual current Root19 builder");
  need(RI.complete_before_utf8===RB&&RI.complete_after_utf8===RA&&RI.complete_inverse_utf8===RB&&RI.literal_edits.length===2,"exact two Root19 immutable SOURCE/native identity replacements");
  let ff=RB,rr=RA;for(const e of RI.literal_edits){need(ff.split(e.before).length===2,"unique Root19 forward literal");ff=ff.split(e.before).join(e.after);}for(const e of [...RI.literal_edits].reverse()){need(rr.split(e.after).length===2,"unique Root19 inverse literal");rr=rr.split(e.after).join(e.before);}need(ff===RA&&rr===RB,"whole Root19 forward and immediate inverse");
  need(RI.preserved_previous_inverse.complete_utf8===await take(RI.preserved_previous_inverse.pin,"complete preceding Root19 inverse"),"entire preceding Root19 derivation preserved");
  const executions={},allBodies=new Map();
  for(const[label,input,expected]of [["before",before,I.before_chain_return],["after",after,I.after_chain_return]]){
   const outputs=[];const value=await F(copy(input),A,p=>take(p,label+" chain input"),r=>outputs.push(r)),raw=enc(value);
   need(raw===await take(expected,label+" entire original chain return"),"entire "+label+" chain return byte equality");
   need(value.complete_checks.length===223&&outputs.length===19,"unchanged complete chain checks and outputs "+label);
   need(eq(value.counts,{original135:135,typed126:126,fixed_reference21:21,nativeMSE15:15,shared1:1,original_comparisons:554,root19:120,scalar:148,saved:65,view:49}),"all original execution populations/comparisons and declaration checks "+label);
   need(value.actual_CPython===false&&value.actual_native===false&&value.actual_Torch===false,"no prior execution qualification transferred "+label);
   for(const out of outputs){need(out.raw===await take(out.pin,label+" actual captured "+out.role),"whole actual generated "+label+" "+out.role);allBodies.set(label+":"+out.pin.path,out.raw);}
   executions[label]={return:expected,counts:value.counts,roles:value.roles,outputs:value.outputs};captured(label+"_chain_return",expected,raw);
  }
  const oldS=JSON.parse(await take(before.source_contract,"actual previous SOURCE")),newS=JSON.parse(await take(after.source_contract,"actual current SOURCE"));
  const gates={},spec={sub12:["buildF64Sub12Diagnostic",122],sub18:["buildF64Sub18OneSidedDiagnostic",82],mse20:["buildMSEBinary20Diagnostic",106]};
  for(const[kind,[name,count]]of Object.entries(spec)){
   const K=I.diagnostics[kind],program=await take(K.builder,kind+" unchanged builder"),B=Function(program+";return "+name)(),fixed={};for(const p of K.fixed_dependencies)fixed[p.path]=await take(p,kind+" fixed complete source");
   const br=await take(K.before_input,kind+" prior input"),ar=await take(K.after_input,kind+" current input"),bi=JSON.parse(br),ai=JSON.parse(ar),restored=copy(ai);restored.roles=copy(bi.roles);restored.source_publication_commit=bi.source_publication_commit;
   need(enc(restored)===br&&ai.source_publication_commit===after.source_commit&&bi.source_publication_commit===before.source_commit,"whole gate input inverse changes only real snapshot/five exact identities "+kind);
   for(const[label,input,source,X]of [["before",bi,oldS,executions.before],["after",ai,newS,executions.after]]){
    const CI=label==="before"?before:after;need(eq(input.roles.public,CI.public_contract)&&eq(input.roles.source,CI.source_contract)&&eq(input.roles.native,CI.native_contract)&&eq(input.roles.typed,X.roles.T)&&eq(input.roles.binding,X.roles.B),"exact complete five-role gate join "+label+" "+kind);
    for(const p of input.units)need(source.complete_units.some(s=>["path","blob_sha","bytes","sha256"].every(k=>s[k]===p[k])),"unchanged actual complete provider "+label+" "+kind+" "+p.path);
    const bodies={...fixed};for(const p of [...Object.values(input.roles),...input.units])bodies[p.path]=await take(p,kind+" "+label+" late bound");
    const value=B(copy(input),bodies,A),raw=enc(value),rp=label==="before"?K.before_return:K.after_return,dp=label==="before"?K.before_diagnostic:K.after_diagnostic;
    need(raw===await take(rp,kind+" complete "+label+" return"),"entire original fixed builder return "+kind+" "+label);
    need(value.check_count===count&&value.actual_CPython===false&&value.actual_native===false&&value.actual_Torch===false,"all original checks and no qualification transfer "+kind+" "+label);
    need(value.complete_diagnostic_utf8===await take(dp,kind+" actual "+label+" diagnostic"),"entire actual generated diagnostic "+kind+" "+label);
    if(label==="after"){const reverse=Object.fromEntries(Object.keys(bodies).reverse().map(k=>[k,bodies[k]]));need(enc(B(copy(input),reverse,A))===raw,"whole reordered-input builder return "+kind);}
    allBodies.set(label+":"+dp.path,value.complete_diagnostic_utf8);captured(label+"_"+kind+"_return",rp,raw);
   }
   gates[kind]={builder:K.builder,before:K.before_diagnostic,after:K.after_diagnostic,before_return:K.before_return,after_return:K.after_return,checks:count};
  }
  const inverseRows=[];
  for(const row of I.production){const br=allBodies.get("before:"+row.path),ar=allBodies.get("after:"+row.path);need(typeof br==="string"&&typeof ar==="string","complete generated bodies for "+row.role);const value=J.build(row.role,br,ar,row.before,row.after),raw=enc(value);need(raw===await take(row.inverse,"whole inverse "+row.role),"entire generated immediate inverse "+row.role);inverseRows.push({role:row.role,before:row.before,after:row.after,inverse:row.inverse,checks:value.checks,edits:value.complete_identity_and_source_edits.length});captured(row.role+"_inverse",row.inverse,raw);}
  need(inverseRows.filter(x=>x.before.blob_sha!==x.after.blob_sha).length===10,"ten changed and one byte-identical pending production declaration");
  return {schema:"heptatorch.permute.complete-execution-replay-return.v1",status:"PASS_COMPLETE_SOURCE_DECLARATION_DERIVATION_ONLY",source_snapshot:snap.actual_source_commit.sha,source_tree:snap.actual_source_commit.tree.sha,checks:checks.length,complete_checks:checks,complete_input_reads:reads,complete_captures:captures,chains:executions,diagnostics:gates,complete_inverse_rows:inverseRows,all_original_populations_and_controls_preserved:true,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,full_PyTorch_qualified:false,refs_written:false};
 }
 return {run};
}
