function reviewMainRecoveryPublication(catalog,preparationRaw,indexRaw,identity) {
 "use strict";
 const checks=[];function need(ok,label){checks.push({label,pass:!!ok});if(!ok)throw Error("main recovery publication: "+label);}
 const canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
 const eq=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b)),pin=x=>({bytes:x.bytes,sha256:x.sha256});
 const spec=[
  ["rmsprop3583",3583,11554242,"a34325a1a11606729e5eb0dbccd3133a1ac95635ea99d8b5daaac30912995b9e","buildRmspropExactChain"],
  ["weighted3483",3483,11372821,"5d5d7f951cc5193d2f61d491ceaf4f222b0ab7955591badc6b71b9ef2f7d244d","buildWeighted3471ExactSource"],
  ["saved3595",3595,11610531,"44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15","recoverSaved3595"],
  ["common3670",3670,11813908,"a0e5eda426372c0b7b76e8edb5c7809ee26ddd6f321c9a56cbae4b9b2a259db5","recoverCommon3670"],
  ["common3675",3675,11825347,"35f957734d1597250b3a448ad442916084d1e016c1b947364cd230138793ab06","recoverCommon3675"],
  ["mse3619",3619,11677336,"6800cedbdb5d93d144b9348ee6f5aac45eb13916bdbd440997206bbd6fcb8a34","recoverMSE3619Chain"],
  ["main3692",3692,11877133,"24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3","recoverMain3692Final"]
 ];
 need(catalog.schema==="heptatorch.main3692.completed-exact-recovery-publication.v1","exact schema");
 need(catalog.fixed_main_commit==="34da88afacfc5680dc3274f8082edca87be4206a","fixed original main");
 need(eq(catalog.stages.map(x=>x.name),spec.map(x=>x[0])),"seven original recovery stages");
 const completeEntries=[];
 for(const [i,[name,count,bytes,sha256,entry]]of spec.entries()){
  const row=catalog.stages[i],pr=preparationRaw[name],ix=indexRaw[name];
  need(typeof pr==="string"&&eq(identity(pr),pin(row.preparation)),"complete preparation bytes "+name);
  need(typeof ix==="string"&&eq(identity(ix),pin(row.source_index)),"complete source index bytes "+name);
  const prep=JSON.parse(pr),index=JSON.parse(ix);
  need(eq(index,row.complete_source_index),"entire source index "+name);
  need(eq(index.source,{bytes,sha256}),"fixed original whole source "+name);
  need(row.entry===entry,"original entry name "+name);
  const code=prep.complete_recovery_code||prep.complete_whole_recovery||prep.complete_reconstruction_code;
  const match=new RegExp("^(?:async )?function "+entry+"\\(([^)]*)\\)").exec(code);
  need(!!match,"whole original entry declaration "+name);
  new Function(code+"\nreturn "+entry+";")();
  const parser=prep.complete_primitives||prep.complete_original_primitives||prep.complete_original_parser;
  need(eq(identity(parser),{bytes:8296,sha256:"e4102cbbb70a990ac9c29010553f6b72c66ba99802e8d2e6652fad78e2b9670f"}),"complete original parser "+name);
  const identityCode=prep.complete_identity||prep.complete_identity_code;
  need(eq(identity(identityCode),{bytes:2494,sha256:"df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"}),"complete original identity "+name);
  let offset=0;for(const [n,part]of index.parts.entries()){
   need(part.ordinal===n&&part.offset===offset&&Number.isSafeInteger(part.bytes)&&part.bytes>0,"source part order and length "+name+":"+n);
   need(/^[0-9a-f]{40}$/.test(part.blob)&&/^[0-9a-f]{64}$/.test(part.sha256),"source part immutable identities "+name+":"+n);offset+=part.bytes;
  }
  need(offset===bytes&&index.parts.length===4,"whole source part coverage "+name);
  const report=index.complete_report||index.actual_report;
  need(report&&/^[0-9a-f]{40}$/.test(report.blob)&&/^[0-9a-f]{64}$/.test(report.sha256)&&report.bytes>0,"complete prior actual report locator "+name);
  for(const stage of index.stage_reports||[])need(stage.report&&stage.source&&stage.functions>0&&stage.report.bytes>0,"prior individual complete stage receipt "+name+":"+stage.phase+":"+stage.functions);
  completeEntries.push({stage:name,functions:count,source:{bytes,sha256},entry,formal_arguments:match[1].split(","),complete_code:identity(code),previous_execution_report:report});
 }
 const last=JSON.parse(preparationRaw.main3692);
 need(eq(identity(last.complete_actual_source_proof),pin(catalog.actual_main_source_proof)),"complete fixed original main Python source proof received");
 need(last.complete_original_input_roster.length===353,"all original353 input rows");
 need(eq(last.complete_original_input_custody,catalog.complete_original_353_source_custody),"full353/187 original custody locator");
 need(catalog.source_successor_audits.independent.checks===343&&catalog.source_successor_audits.ours.checks===5005,"two frozen successor source audits");
 need(catalog.source_successor_audits.observed_successor==="af2991b1aa0327c449cfdc1f0abdf65a6ae5d3d8","explicit observed successor");
 need(catalog.source_successor_audits.same_fixed_common_source_package==="b73f189ca8b6824b05e4c3a941fcbca63e2753cc","fixed main package unchanged through audited successor");
 need(catalog.publication_scope.seven_entry_compatibility_patch_included===false,"no donor compatibility patch in this completed publication");
 need(catalog.execution.original_Python===false&&catalog.execution.physical_admission===false&&catalog.execution.HIA_VM===false&&catalog.execution.native===false&&catalog.execution.Torch===false,"source-only execution distinction");
 need(catalog.execution.new_convenience_orchestration_not_executed===true,"new orchestration explicitly not replayed");
 return {schema:"heptatorch.main3692.completed-recovery-publication-review.v1",status:"PASS_SOURCE_CATALOG_AND_ORIGINAL_ENTRY_INTERFACE",checks:checks.length,complete_checks:checks,complete_entry_interfaces:completeEntries,main_source:catalog.stages[6].complete_source_index.source,saved_source:catalog.stages[2].complete_source_index.source,reexecution:{source_constructors:false,XZ:false,Python:false,HIA_VM:false,native:false,Torch:false},qualification:"Verified the new publication catalog and the complete unchanged already-executed component entry interfaces; this review is not a new seven-stage replay or runtime qualification."};
}