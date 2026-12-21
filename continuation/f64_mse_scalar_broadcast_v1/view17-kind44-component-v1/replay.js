async function replayOpcode17View44(input,readRaw,capture){
 "use strict";
 const rawU=await readRaw(input.identity_helper),U=(0,eval)("("+rawU+")")(),checks=[],reads=[],captured=[];
 function need(v,label){checks.push({label,pass:!!v});if(!v){const e=Error(label);e.complete_partial_result={checks,reads,captured};throw e;}}
 function identity(raw,p){const a=U.identity(raw);need(a.blob_sha===p.blob_sha&&a.bytes===p.bytes&&a.sha256===p.sha256,"whole physical identity "+p.blob_sha);}
 identity(rawU,input.identity_helper);reads.push(input.identity_helper);
 async function read(pin){const raw=await readRaw(pin);identity(raw,pin);reads.push(pin);return raw;}
 async function preserve(label,result,pin,pretty){const raw=JSON.stringify(result,null,pretty?2:undefined)+"\n";await capture(label,raw);captured.push({label,...U.identity(raw)});const expected=await read(pin);need(raw===expected,"complete original return byte equality "+label);return result;}
 const gen=(0,eval)("("+await read(input.generator)+")"),originalInput=JSON.parse(await read(input.generator_input));
 const two=await preserve("two-body-generation",gen(originalInput,U),input.two_body,true);
 const inline=(0,eval)("("+await read(input.inline_generator)+")");
 const final=await preserve("one-body-inline-generation",inline(two,U),input.inline_component,true);
 const SSA=(0,eval)("(()=>{"+await read(input.SSA)+"\nreturn createF64ViewCloneSSAReviewer;})()")(U);
 const oldSSA=await preserve("two-body-SSA",SSA.run(two.body_map,two.direct_provider_headers),input.old_SSA_result,true);
 const newSSA=await preserve("one-body-SSA",SSA.run(final.body_map,final.direct_provider_headers),input.inline_SSA_result,true);
 const controls=(0,eval)("("+await read(input.controls)+")"),originals=JSON.parse(await read(input.control_originals));
 const modeled=await preserve("finite-NON_NATIVE-controls",controls(final,two,originals,originalInput.view.complete_body,U),input.control_result,false);
 need(final.replacements.length===1&&final.additions.length===0,"one replacement zero additions");
 need(newSSA.complete_function_results[0].instructions<128,"actual inline instruction count below128");
 return{schema:"heptatorch.f64-opcode17-kind44.replay.v1",status:"PASS_COMPLETE_FINITE_SOURCE_AND_DECLARED_NON_NATIVE",checks:checks.length,complete_checks:checks,complete_reads:reads,complete_original_return_captures:captured,generation_checks:two.checks,inline_checks:final.checks,two_body_SSA_checks:oldSSA.checks,inline_SSA_checks:newSSA.checks,NON_NATIVE_checks:modeled.checks,NON_NATIVE_observations:modeled.case_observations,actual_CPython:false,actual_native:false,actual_Torch:false,refs_written:0};
}
