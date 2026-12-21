async function replayCumsumF64BinaryChainSuccessor(fixed,readRaw,capture){
 if(fixed.schema!=="heptatorch.cumsum-binary-chain.fixed-replay.v1"||fixed.actual_execution_allowed!==false)throw Error("exact SOURCE-only replay descriptor");
 if(typeof readRaw!=="function"||typeof capture!=="function")throw Error("complete reader and pre-comparison capture required");
 const source={},reads=[];let U,G;
 async function read(role,pin){const raw=await readRaw(pin);if(typeof raw!=="string")throw Error("whole SOURCE raw required: "+role);source[role]=raw;reads.push({role,pin});return raw;}
 const up=fixed.roles.find(x=>x.role==="U"),gp=fixed.roles.find(x=>x.role==="G");
 await read("U",up.pin);await read("G",gp.pin);
 U=new Function(source.U)();G=new Function(source.G+";return gitBlobSha;")();
 const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)}),checks=[];
 function need(ok,label){checks.push({label,pass:!!ok});if(!ok){const e=Error(label);e.complete_partial_result={checks,reads};throw e;}}
 function verify(raw,pin,label){const q=identity(raw);for(const k of["blob_sha","bytes","sha256"])need(q[k]===pin[k],"whole "+label+"/"+k);return q;}
 verify(source.U,up.pin,"U");verify(source.G,gp.pin,"G");
 for(const row of fixed.roles)if(row.role!=="U"&&row.role!=="G"){const raw=await read(row.role,row.pin);verify(raw,row.pin,row.role);}
 const object=role=>JSON.parse(source[role]),outputs=[];
 async function run(label,call,expectedRole){
  let value,raw;
  try{value=call();raw=JSON.stringify(value,null,2)+"\n";}
  catch(e){await capture(label+"/complete-throw",JSON.stringify({name:e?.name,message:e?.message,stack:e?.stack,complete_partial_result:e?.complete_partial_result??null},null,2)+"\n");throw e;}
  await capture(label,raw);
  need(raw===source[expectedRole],"entire original return byte-equal after complete capture: "+label);
  outputs.push({label,complete_return:identity(raw),expected:fixed.roles.find(x=>x.role===expectedRole).pin});
  return value;
 }
 const original=object("original_component"),current=object("current_component");
 const derive=new Function(source.derive+";return deriveCumsumF64BinaryChainFix;")();
 const fix=await run("whole-one-body-derivation",()=>derive(original.body_map.f64ad_chain_check,U,G),"expected_fix");
 const compose=new Function(source.compose+";return composeCumsumF64BinarySuccessor;")();
 const composed=await run("whole-nine-body-successor",()=>compose(source.original_component,fix,U,G),"expected_composition");
 need(composed.complete_after===source.current_component,"whole final component fixed input equals returned successor");
 const provider=object("providers"),location=fixed.original_saved_provider;
 const body=source.original_saved_unit.slice(location.offset,location.end);
 verify(body,location.identity,"entire original binary saved provider body");
 const original_saved={...location,body};
 const T=new Function(source.T+";return createStateCopySourceTools;")()(U);
 const reviewer=new Function(source.review+";return reviewCumsumBinaryChainSuccessor;")();
 const review=await run("complete-source-review",()=>reviewer({original_component:original,current_component:current,fix,providers:provider,original_saved,original_saved_unit:source.original_saved_unit},U,G,T),"expected_review");
 const SSA=new Function(source.SSA+";return createF64ViewCloneSSAReviewer;")()(U);
 const ssa=await run("changed-chain-complete-SSA",()=>SSA.run({f64ad_chain_check:current.body_map.f64ad_chain_check},review.complete_headers),"expected_SSA");
 const controlInput=object("control_input");
 need(controlInput.complete_original_chain===original.body_map.f64ad_chain_check&&controlInput.complete_current_chain===current.body_map.f64ad_chain_check,"both entire control chains are the actual component bodies");
 for(const role of["original_binary_node_valid","original_binary_saved_check","original_inplace_saved_check"]){
  const loc=fixed.control_originals[role],unit=source[loc.role],value=unit.slice(loc.offset,loc.end);
  verify(value,loc.identity,"complete control source "+role);
  need(value===controlInput[role],"exact full original HIA body used by finite dispatcher "+role);
 }
 const controls=new Function(source.controls+";return checkCumsumBinaryChainDispatch;")();
 const control=await run("complete-NON_NATIVE-dispatch",()=>controls(controlInput,U),"expected_controls");
 need(review.checks===1105&&ssa.checks===831&&control.checks===42&&control.cases===12,"exact finite successor/source/interface control scope");
 return{schema:"heptatorch.cumsum-binary-chain.complete-replay.v1",status:"PASS_FRESH_COMPLETE_SOURCE_OUTPUTS",checks:checks.length,complete_checks:checks,
 complete_reads:reads,complete_outputs:outputs,original_source_checks:review.checks,changed_chain_SSA_checks:ssa.checks,NON_NATIVE_semantic_checks:control.checks,NON_NATIVE_cases:control.cases,
 actual_native:false,actual_CPython:false,actual_Torch:false,actual_graph_recomputed:false,refs_written:false,old_qualifications_inherited:false};
}
