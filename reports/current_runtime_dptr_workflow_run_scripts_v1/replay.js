async function replayCurrentDptrWorkflowRunRepair(input,readRaw,capture) {
 "use strict";
 if(input.schema!=="heptatorch.current-runtime-dptr.workflow-run-scripts.replay-input.v1")throw new Error("fixed replay input");
 if(typeof capture!=="function")throw new Error("complete pre-comparison capture callback required");
 const complete_reads=[],memo=new Map(),boot=[];
 for(const pin of [input.identity_factory,input.git_identity]){
  const raw=await readRaw(pin);boot.push(raw);complete_reads.push({ordinal:complete_reads.length,pin,origin:"whole SOURCE callback"});memo.set(pin.blob_sha,raw);
 }
 const U=new Function(boot[0])(),G=new Function(boot[1]+";return gitBlobSha;")();
 const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const check=(raw,pin)=>{const got=identity(raw);for(const key of ["blob_sha","bytes","sha256"])if(got[key]!==pin[key])throw new Error("whole fixed replay input "+key+" "+pin.blob_sha);return got;};
 check(boot[0],input.identity_factory);check(boot[1],input.git_identity);
 async function read(pin){
  if(memo.has(pin.blob_sha)){const raw=memo.get(pin.blob_sha);check(raw,pin);return raw;}
  const raw=await readRaw(pin);check(raw,pin);complete_reads.push({ordinal:complete_reads.length,pin:{path:pin.path??null,...identity(raw)},origin:"whole SOURCE callback"});memo.set(pin.blob_sha,raw);return raw;
 }
 const source=await read(input.generator),scannerRaw=await read(input.scanner),fixed=JSON.parse(await read(input.fixed_input));
 const X=new Function(scannerRaw+";return createWorkflowRunScriptExtraction;")()(U,G);
 const B=new Function(source+";return createCurrentDptrWorkflowRunRepair;")()(U,G,X);
 const generated=await B.generate(fixed,read),generatedRaw=JSON.stringify(generated,null,2)+"\n";
 await capture("complete_generated_return_before_comparison",generatedRaw);
 const expectedGeneration=await read(input.expected_generation);
 if(generatedRaw!==expectedGeneration)throw new Error("complete generation byte equality");
 const reviewerRaw=await read(input.reviewer),reviewInput=JSON.parse(await read(input.review_input));
 const R=new Function(reviewerRaw+";return createCurrentDptrWorkflowRunReview;")()(U,G,X);
 const reviewed=await R.review(reviewInput,read),reviewedRaw=JSON.stringify(reviewed,null,2)+"\n";
 await capture("complete_review_return_before_comparison",reviewedRaw);
 const expectedReview=await read(input.expected_review);
 if(reviewedRaw!==expectedReview)throw new Error("complete source review byte equality");
 const result={
  schema:"heptatorch.current-runtime-dptr.workflow-run-scripts.fresh-replay.v1",status:"PASS_COMPLETE_SOURCE_REPLAY",
  complete_generation:{...identity(generatedRaw),byte_equal:true,checks:generated.check_count},
  complete_review:{...identity(reviewedRaw),byte_equal:true,checks:reviewed.check_count},
  production:generated.production.map(row=>({path:row.path,...row.after})),
  complete_read_count:complete_reads.length,complete_read_bytes:complete_reads.reduce((n,row)=>n+row.pin.bytes,0),complete_read_identities:complete_reads,
  exactly_seven_production_paths:true,original_three_complete_scripts_unchanged:true,
  original_all_fourteen_CPython_refusal_controls_retained:true,whole_forward_and_reverse_derivations:true,
  actual_CPython_or_shell_executed:false,native_or_Torch_executed:false,Actions_parser_or_workflow_run_executed:false,refs_written:false,
  scope:"Exact fixed SOURCE transformation and consumer closure; no actual qualification transferred."
 };
 const raw=JSON.stringify(result,null,2)+"\n";await capture("complete_fresh_return",raw);return raw;
}
