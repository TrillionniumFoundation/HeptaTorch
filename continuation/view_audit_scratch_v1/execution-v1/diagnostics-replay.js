function replayR8D3(I,read,H){
 const checks=[],inputs=[],rows=[],enc=x=>JSON.stringify(x,null,2)+"\n",cp=x=>JSON.parse(JSON.stringify(x));
 function need(v,m){if(!v)throw Error(m);checks.push(m);}
 function take(p,label){const raw=read(p),a=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])need(a[k]===p[k],"whole "+label+" "+k);inputs.push({label,pin:p});return raw;}
 need(I.schema==="heptatorch.view-audit-scratch.diagnostics-replay-input.v1","fixed replay input");
 const snapshot=JSON.parse(take(I.snapshot,"actual SOURCE snapshot readback"));
 need(snapshot.sha==="5ed9b67544dba89ad9e84d7308ac5750a7c52e80"&&snapshot.tree.sha==="822d9a93e47af9c6a9ac30bc09fcdff3ceb891b3","exact real source commit/tree");
 const A=Function(take(I.adapter,"hash adapter")+";return createD3BuilderHashAdapter")()(H),fixed={};
 for(const p of I.dependencies)fixed[p.path]=take(p,"fixed dependency");
 const names={sub12:["buildF64Sub12Diagnostic",122],sub18:["buildF64Sub18OneSidedDiagnostic",82],mse20:["buildMSEBinary20Diagnostic",106]};
 for(const kind of Object.keys(names)){
  const K=I.diagnostics[kind],F=Function(take(K.builder,kind+" builder")+";return "+names[kind][0])(),oldRaw=take(K.before_input,kind+" original input"),newRaw=take(K.after_input,kind+" new input"),old=JSON.parse(oldRaw),next=JSON.parse(newRaw),restored=cp(next);
  restored.source_publication_commit=old.source_publication_commit;restored.roles=cp(old.roles);
  need(enc(restored)===oldRaw&&next.source_publication_commit===snapshot.sha&&old.source_publication_commit==="e590952e139abec7f0665c1de0a725b7e412bd52","only real snapshot/five role identities change "+kind);
  function bodies(input,reverse){const B={...fixed};for(const p of [...Object.values(input.roles),...input.units])B[p.path]=take(p,kind+" late bound");return reverse?Object.fromEntries(Object.keys(B).reverse().map(k=>[k,B[k]])):B;}
  const before=F(cp(old),bodies(old,false),A),after=F(cp(next),bodies(next,false),A),beforeReturn=take(K.before_return,kind+" complete original return"),afterReturn=take(K.after_return,kind+" complete new return");
  need(enc(before)===beforeReturn&&enc(after)===afterReturn,"entire original and new builder returns "+kind);
  need(enc(F(cp(next),bodies(next,true),A))===afterReturn,"entire reordered input replay return "+kind);
  need(before.complete_diagnostic_utf8===take(K.before_diagnostic,kind+" actual original production")&&after.complete_diagnostic_utf8===take(K.after_diagnostic,kind+" actual new production"),"entire actual Git production bodies "+kind);
  need(before.check_count===names[kind][1]&&after.check_count===names[kind][1],"unchanged complete builder check population "+kind);
  const inverse=JSON.parse(take(K.inverse,kind+" full inverse"));
  need(inverse.complete_before_utf8===before.complete_diagnostic_utf8&&inverse.complete_after_utf8===after.complete_diagnostic_utf8,"entire inverse before/after "+kind);
  const b=JSON.parse(inverse.complete_before_utf8),a=JSON.parse(inverse.complete_after_utf8),f=cp(b),r=cp(a);
  need(inverse.complete_identity_edits.length===34,"exact34 identity leaf edits "+kind);
  for(const e of inverse.complete_identity_edits){
   need(["source_publication_commit","public_installation_contract","source_contract","native_contract","native_template","candidate_source","typed_gate_contract","image_binding","basis_files"].includes(e.path[0])&&(e.path[0]==="source_publication_commit"||["blob_sha","bytes","sha256"].includes(e.path.at(-1))),"only identity leaves "+kind);
   let x=f,y=r;for(const k of e.path.slice(0,-1)){x=x[k];y=y[k];}const k=e.path.at(-1);
   need(enc(x[k])===enc(e.before)&&enc(y[k])===enc(e.after),"exact leaf inverse preconditions "+kind);x[k]=e.after;y[k]=e.before;
  }
  need(enc(f)===inverse.complete_after_utf8&&enc(r)===inverse.complete_before_utf8,"entire JSON byte forward/inverse "+kind);
  for(const k of ["production_files","module_roles","original_module_roles","required_functions","boundaries","timeouts","process_order","output_status","output_contract"])need(enc(b[k])===enc(a[k]),"complete unchanged execution/numerical obligation "+kind+" "+k);
  need(after.actual_CPython===false&&after.actual_native===false&&after.actual_Torch===false,"no execution/qualification transfer "+kind);
  rows.push({kind,checks:after.check_count,before:K.before_diagnostic,after:K.after_diagnostic,complete_before_return:K.before_return,complete_after_return:K.after_return,complete_inverse:K.inverse,whole_returns_equal:true,whole_identity_inverse:true,all_numerical_and_guard_obligations_preserved:true});
 }
 return {schema:"heptatorch.view-audit-scratch.diagnostics-complete-replay.v1",status:"PASS_COMPLETE_SOURCE_DERIVATION_ONLY",checks:checks.length,complete_checks:checks,complete_inputs:inputs,diagnostics:rows,source_snapshot:snapshot.sha,source_tree:snapshot.tree.sha,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,refs_written:false};
}
