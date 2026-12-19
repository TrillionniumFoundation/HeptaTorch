async function replayExactStep64Reference(ready,readBlobRaw,identity) {
 const rawByPath={},readRows=[],seen=new Set();
 for(const row of ready.files) {
   if(seen.has(row.path)) throw new Error("duplicate oracle source path");seen.add(row.path);
   const raw=await readBlobRaw(row.blob);if(typeof raw!=="string") throw new Error("whole oracle blob required");
   const id=identity(raw);if(id.bytes!==row.bytes||id.sha256!==row.sha256) throw new Error("oracle identity "+row.path);
   rawByPath[row.path]=raw;readRows.push({...row,whole_read:true});
 }
 const bindings=JSON.parse(rawByPath[ready.bindings_path]);
 for(const row of bindings.donor_functions) {
   const raw=await readBlobRaw(row.blob);if(typeof raw!=="string") throw new Error("whole donor body required");
   const id=identity(raw);if(id.bytes!==row.bytes||id.sha256!==row.sha256) throw new Error("donor identity "+row.role);
   readRows.push({...row,whole_read:true});
 }
 if(rawByPath[ready.loader_path]!==ready.complete_loader_source) throw new Error("loader source binding");
 const oracle=new Function(rawByPath[ready.model_path]+"\nreturn buildStepWordOracle();")();
 const review=new Function(rawByPath[ready.review_path]+"\nreturn runStepWordOracleChecks;")();
 const result=review(oracle,identity),raw=JSON.stringify(result,null,2)+"\n";
 if(raw!==rawByPath[ready.result_path]) throw new Error("complete oracle result differs");
 if(result.status!=="PASS_SOURCE_REFERENCE_ONLY"||result.checks!==169538) throw new Error("source review scope or count");
 return {schema:"heptatorch.step64.exact-dyadic-fresh-replay.v1",status:"PASS_COMPLETE_SOURCE_REFERENCE_REPLAY",
   complete_reads:readRows,complete_result:result,complete_result_identity:identity(raw),
   native_execution_qualified:false,actual_PyTorch_execution_qualified:false};
}
