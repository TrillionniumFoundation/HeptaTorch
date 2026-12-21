"use strict";
async function replayTypedViewCumsumFunctionMerge(I,readRaw,U,Git,captureOriginal) {
 const reads=[],checks=[];
 const identity=raw=>Object.assign({blob_sha:Git(raw,U)},U.identity(raw));
 const same=(a,b)=>a&&b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 function need(ok,label){checks.push({label,pass:!!ok});if(!ok)throw Error(label);}
 async function read(pin,label){need(pin&&/^[a-f0-9]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[a-f0-9]{64}$/.test(pin.sha256),"complete immutable pin "+label);const raw=await readRaw(pin);need(typeof raw==="string"&&same(identity(raw),pin),"whole immutable source "+label);reads.push({label,pin,complete_identity:identity(raw)});return raw;}
 need(I.schema==="heptatorch.typed-view-cumsum.merge-replay-input.v1"&&I.actual_execution_allowed===false,"SOURCE-only exact replay scope");
 need(typeof readRaw==="function"&&typeof captureOriginal==="function","complete SOURCE reader and original-return capture");
 let resultRaw=null,controlsRaw=null,controlCases=[];
 try{
  const fixed=JSON.parse(await read(I.fixed_input,"fixed merge input")),R={};
  for(const [role,pin]of Object.entries(fixed.sources))R[role]=await read(pin,role);
  await read(fixed.tools.identity,"unchanged identity factory");
  await read(fixed.tools.git,"unchanged Git identity factory");
  const parser=await read(fixed.tools.source_tools,"unchanged complete HIA source parser"),ssaSource=await read(fixed.tools.SSA,"unchanged complete SSA checker"),program=await read(I.program,"complete merge implementation"),controlProgram=await read(I.controls,"complete narrow refusal controls");
  const T=new Function(parser+";return createStateCopySourceTools;")()(U),SSA=new Function(ssaSource+";return createF64ViewCloneSSAReviewer;")()(U),M=new Function(program+";return createTypedViewCumsumFunctionMerge;")()(U,Git,T,SSA);
  const result=M.derive(fixed,R);resultRaw=JSON.stringify(result,null,2)+"\n";
  await captureOriginal({kind:"COMPLETE_NEW_SOURCE_RETURN_BEFORE_EQUALITY",raw:resultRaw});
  const expected=await read(I.expected_result,"complete prior SOURCE return");
  need(resultRaw===expected,"entire deterministic merge and SSA return byte exact");
  const patchRaw=JSON.stringify(result.patch,null,2)+"\n",frozenPatch=await read(I.patch,"complete immutable function patch");
  need(patchRaw===frozenPatch,"complete generated function patch byte exact");
  const controlFn=new Function(controlProgram+";return reviewTypedViewCumsumMergeControls;")();
  const controls=controlFn(fixed,R,M,T,patchRaw,I.patch,c=>controlCases.push(c));controlsRaw=JSON.stringify(controls,null,2)+"\n";
  await captureOriginal({kind:"COMPLETE_NEW_NON_NATIVE_CONTROLS_BEFORE_EQUALITY",raw:controlsRaw});
  const stable=JSON.stringify(controls.stable_result,null,2)+"\n",expectedStable=await read(I.expected_control_stable,"complete prior stable control projection");
  need(stable===expectedStable,"all control assertions, refusal messages and complete map proofs exact");
  return{schema:"heptatorch.typed-view-cumsum.function-merge-fresh-replay.v1",status:"PASS_SOURCE_AND_EXPLICIT_NON_NATIVE_REPLAY",derive_checks:result.checks,SSA_checks:result.complete_SSA.checks,NON_NATIVE_cases:controls.stable_result.case_count,NON_NATIVE_checks:controls.stable_result.checks,replay_checks:checks.length,complete_checks:checks,complete_read_roster:reads,complete_result_identity:identity(resultRaw),complete_new_control_return_identity:identity(controlsRaw),control_stable_identity:identity(stable),control_stacks_comparison:"Real full stacks retained; only deterministic projection is compared across invocations.",full_image_placement_or_budget_qualified:false,CPython_executed:false,compiler_executed:false,native_executed:false,Torch_executed:false,refs_written:false};
 }catch(e){
  const original={kind:"COMPLETE_SOURCE_REPLAY_FAILURE",complete_original_throw:e===null?{kind:"null"}:e===undefined?{kind:"undefined"}:e instanceof Error?{kind:"Error",name:e.name,message:e.message,stack:e.stack}: {kind:typeof e,value:e},complete_partial_source_result:e&&typeof e==="object"?e.complete_partial_result??null:null,complete_source_return:resultRaw,complete_control_return:controlsRaw,complete_control_cases:controlCases,complete_checks:checks,complete_reads:reads};
  try{await captureOriginal(original);}catch(secondary){if(e&&typeof e==="object")e.capture_secondary=secondary;}
  throw e;
 }
}
