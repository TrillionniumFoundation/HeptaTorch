async function replayMain3777ActualActivation(input,U,readBlobRawString,onOutput){
"use strict";
const need=(x,m)=>{if(!x)throw Error("main3777 actual activation replay: "+m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),cache=new Map();
const read=async p=>{const sha=p.blob??p.blob_sha;need(/^[0-9a-f]{40}$/.test(sha),"immutable blob id");let raw=cache.get(sha);if(raw===undefined){raw=await readBlobRawString(sha);need(typeof raw==="string","whole raw UTF8 string");cache.set(sha,raw);}need(same(U.identity(raw),{bytes:p.bytes,sha256:p.sha256}),"whole blob identity "+sha);return raw;};
const parse=async p=>JSON.parse(await read(p)),ev=raw=>new Function("return ("+raw+");")();
need(input.schema==="heptatorch.main3777.actual-qualified-controller-replay-inputs.v1","fixed input schema");
need(input.pending_publication==="11a0b58bd03567152a9ab59b4de85af35909cd27"&&input.actual_qualification_publication==="8e1b7010a649da62e88a2fb0408a01c87bfc4c95","fixed published parents");
const p=await parse(input.inputs.preparation),b=await parse(input.inputs.actual_qualification_bundle),recovery=await parse(input.inputs.original_builder_recovery),correction=await parse(input.inputs.workflow_generator_correction);
const builderRaw=await read(input.inputs.original_builder_generator),activationRaw=await read(input.inputs.original_activation_generator),originalWorkflowRaw=await read(input.inputs.original_workflow_generator),workflowRaw=await read(input.inputs.corrected_workflow_generator);
need(builderRaw===p.complete_builder_activation_generator&&activationRaw===p.complete_activation_generator&&originalWorkflowRaw===p.complete_workflow_generator,"three exact prepared generators");
need(correction.complete_original===originalWorkflowRaw&&correction.complete_current===workflowRaw,"explicit exact workflow guard revision");
need(same(input.complete_actual_input_roster,b.complete_26_historical_inputs),"all26 exact original locators");
const actual=await ev(await read(input.inputs.actual_restore))(b,U.identity,async sha=>{const row=b.complete_26_historical_inputs.find(x=>x.blob_sha===sha);need(!!row,"original blob from complete roster");return read(row);});
const published={head:input.pending_publication,files:[]};
for(const row of input.published_pending_files)published.files.push({...row,content:await read(row)});
const result=ev(activationRaw)(p,actual,recovery,U.identity,ev(p.complete_original_edit_helper),ev(builderRaw),ev(workflowRaw));
const expected=new Map(input.expected_output_roster.map(row=>[row.path,row]));
need(expected.size===41&&result.complete_files.length===41,"exact whole41 output population");
for(const f of result.complete_files){const row=expected.get(f.path);need(!!row&&same(U.identity(f.content),{bytes:row.bytes,sha256:row.sha256}),"exact generated whole output "+f.path);if(f.original_blob_sha!==undefined)need(f.original_blob_sha===row.blob,"actual original Git blob preserved");if(onOutput)await onOutput(f,row);}
const report=ev(await read(input.inputs.reviewer))(p,actual,result,correction,b,published,U),reportRaw=JSON.stringify(report,null,2)+"\n";
need(reportRaw===await read(input.expected_review),"complete finite review output byte-equal");
const workflowRawProof=JSON.stringify(result.complete_workflow_derivation,null,2)+"\n",builderRawProof=JSON.stringify(result.complete_actual_builder_derivation,null,2)+"\n";
need(same(U.identity(workflowRawProof),{bytes:input.expected_workflow_derivation.bytes,sha256:input.expected_workflow_derivation.sha256}),"complete workflow derivation unchanged");
need(same(U.identity(builderRawProof),{bytes:input.expected_builder_derivation.bytes,sha256:input.expected_builder_derivation.sha256}),"complete eight-edit builder derivation unchanged");
return {schema:"heptatorch.main3777.actual-activation-complete-replay.v1",status:"PASS_WHOLE_ACTUAL_INPUT_BOUND_ACTIVATION_SOURCE_REPLAY",checks:report.checks,complete_report:report,complete_report_identity:U.identity(reportRaw),complete_result:result,all41_generated_outputs_equal:true,all26_original_input_bytes_preserved:true,workflow_guard_failure_preserved:true,current_native_executed:false,Python_executed:false,HIA_VM_executed:false,Torch_executed:false,workflow_dispatched:false,refs_modified:false};
}