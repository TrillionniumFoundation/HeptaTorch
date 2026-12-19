async function replayInactiveWide3870ApplicationReady(ready,readBlobRawString,U){
 const id=typeof U==="function"?U:U.identity,cache=new Map(),received=[];
 function require(ok,message){if(!ok)throw Error(message);}
 async function read(pin){
  let raw=cache.get(pin.blob_sha);
  if(raw===undefined){raw=await readBlobRawString(pin.blob_sha);require(typeof raw==="string","whole raw-string blob API");cache.set(pin.blob_sha,raw);}
  const actual=id(raw);require(actual.bytes===pin.bytes&&actual.sha256===pin.sha256,"whole immutable blob identity "+pin.blob_sha);
  received.push({blob_sha:pin.blob_sha,...actual});return raw;
 }
 const refs=ready.complete_replay_inputs;
 const input=JSON.parse(await read(refs.application_input)),generator=await read(refs.application_generator);
 const generated=new Function("return ("+generator+");")()(input,U);
 const generationRaw=JSON.stringify(generated,null,2)+"\n";
 require(JSON.stringify(id(generationRaw))===JSON.stringify(ready.complete_generation_identity),"full generator output identity");
 const workflowInput=JSON.parse(await read(refs.workflow_input));
 workflowInput.application=generated;
 const workflowGenerator=await read(refs.workflow_generator);
 const workflow=new Function("return ("+workflowGenerator+");")()(workflowInput,U);
 const expectedWorkflowRaw=await read(refs.workflow_derivation);
 require(JSON.stringify(workflow,null,2)+"\n"===expectedWorkflowRaw,"entire original-to18step workflow derivation raw");
 const roster=JSON.parse(await read(refs.production_roster));
 require(roster.execution_enabled===false&&roster.actual_source_receipt===null&&roster.files.length===37,"complete inactive production roster");
 const actual=[];
 for(const row of roster.files){
  const raw=await read(row),expected=row.path===workflow.workflow_path?workflow.workflow:generated.files[row.path.slice(generated.namespace.length+1)];
  require(typeof expected==="string"&&raw===expected,"whole actual production file equals generator output "+row.path);
  actual.push({path:row.path,blob_sha:row.blob_sha,...id(raw)});
 }
 const reviewCode=await read(refs.source_reviewer);
 const review=new Function("return ("+reviewCode+");")()(input,generated,workflow,U);
 const expectedReviewRaw=await read(refs.source_review);
 require(JSON.stringify(review,null,2)+"\n"===expectedReviewRaw,"complete490 review result raw");
 require(review.checks===490&&review.execution_enabled===false&&review.native_executed===false,"complete bounded source-only result");
 const serializedFacts=JSON.parse(await read(refs.facts_serialization_review));
 const facts=new Function("return ("+serializedFacts.complete_program+");")()(serializedFacts.complete_input,U);
 require(JSON.stringify(facts)===JSON.stringify(serializedFacts.complete_expected_result)&&facts.checks===10,"complete separate actual-source blocker audit");
 return{schema:"heptatorch.wide3870.application-complete-immutable-source-replay.v1",
 status:"PASS_COMPLETE37_INACTIVE_SOURCE_FILES_AND490_REVIEW",
 complete_received:received,unique_blobs:cache.size,complete_unique_bytes:[...cache.values()].reduce((n,x)=>n+id(x).bytes,0),
 complete_production_roster:actual,complete_generator_output:ready.complete_generation_identity,
 complete_workflow_derivation:id(expectedWorkflowRaw),complete_source_review:review,
 complete_facts_serialization_review:facts,
 workflow_path:workflow.workflow_path,steps:18,current_pins:201,historical_input_pins:82,
 source:generated.contract.source,current_runtime_image:null,execution_enabled:false,
 archive_downloaded:false,reference_originals_received:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}