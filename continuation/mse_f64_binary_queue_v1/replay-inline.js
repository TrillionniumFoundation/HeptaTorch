"use strict";
function createMseBinaryQueueInlineReplay(U) {
 async function run(input,readWhole,capture) {
  const checks=[],reads=[],captures=[];
  const encode=x=>JSON.stringify(x,null,2)+"\n";
  function need(ok,label){checks.push({label,pass:!!ok});if(!ok){const e=Error(label);e.complete_partial_result={checks,reads,captures};throw e;}}
  function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
  function identityEqual(a,b){return a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;}
  async function whole(role,pin){
   need(!!pin&&typeof pin.blob_sha==="string"&&Number.isInteger(pin.bytes)&&typeof pin.sha256==="string","complete pin "+role);
   const raw=await readWhole(pin);
   need(typeof raw==="string","whole text "+role);
   const got=U.identity(raw);
   need(identityEqual(got,pin),"complete triple identity "+role);
   reads.push({role,pin,observed:got});
   return raw;
  }
  function hold(role,raw){if(capture)capture(role,raw);captures.push({role,identity:U.identity(raw)});return raw;}
  need(input.schema==="heptatorch.mse-binary-queue.inline-replay-input.v1","exact replay input schema");
  const uRaw=await whole("identity factory",input.dependencies.U);
  const gitRaw=await whole("Git identity factory",input.dependencies.Git);
  const tRaw=await whole("source parser",input.dependencies.T);
  const localU0=new Function(uRaw)();
  const git=new Function(gitRaw+";return gitBlobSha;")();
  const localU={...localU0,identity:raw=>({blob_sha:git(raw,localU0),...localU0.identity(raw)})};
  for(const text of ["","HIA source identity\n",uRaw])need(identityEqual(localU.identity(text),U.identity(text)),"provided and admitted identity agree "+text.length);
  const T=new Function("U",tRaw+";return createStateCopySourceTools(U);")(localU);
  const sourceProgram=await whole("source generator",input.dependencies.generator);
  const ssaProgram=await whole("SSA reviewer",input.dependencies.ssa);
  const ssaDerivation=JSON.parse(await whole("SSA derivation",input.dependencies.ssa_derivation));
  need(ssaDerivation.complete_after===ssaProgram,"complete SSA afterimage");
  need(identityEqual(localU.identity(ssaDerivation.complete_before),ssaDerivation.before),"complete SSA original identity");
  const se=ssaDerivation.edit;
  need(ssaDerivation.complete_before.split(se.before).length===2,"SSA edit is unique");
  need(ssaDerivation.complete_before.replace(se.before,se.after)===ssaProgram,"complete SSA forward");
  need(ssaProgram.split(se.after).length===2&&ssaProgram.replace(se.after,se.before)===ssaDerivation.complete_before,"complete SSA inverse");
  const modelProgram=await whole("bounded actual-text interpreter",input.dependencies.controls);
  const fixedRaw=await whole("complete generator input",input.fixed_input);
  const fixed=JSON.parse(fixedRaw),sources={};
  for(const [role,pin]of Object.entries(fixed.sources))sources[pin.blob_sha]=await whole("generator input "+role,pin);
  const generate=new Function(sourceProgram+";return createMseBinaryQueueInlineComponent;")()(localU,T);
  const generated=generate.run(fixed,pin=>{
   const raw=sources[pin.blob_sha];
   need(typeof raw==="string"&&identityEqual(localU.identity(raw),pin),"complete generator callback "+pin.blob_sha);
   return raw;
  });
  const sourceRaw=hold("complete_source_return",encode(generated));
  need(sourceRaw===await whole("expected complete source return",input.expected.source),"whole source return exactly equal");
  need(encode(generated.component)===await whole("final component",input.expected.component),"whole component exactly equal");
  need(generated.hepta===await whole("final HIA candidate",input.expected.candidate),"whole HIA candidate exactly equal");
  need(generated.component.counts.replacements===4&&generated.component.counts.additions===0&&generated.component.counts.moves===0,"four replacements no additions or moves");
  need(generated.component.original_function_count_preserved===true,"original complete function population preserved");
  need(generated.component.local_unit_projection.definitions===99&&generated.component.local_unit_projection.signatures===230&&generated.component.local_unit_projection.instructions===5406,"actual local unit projection");
  need(generated.component.local_unit_projection.NO_GET===true&&generated.component.local_unit_projection.physical===false,"local whole unit is explicitly logical only");
  const after=Object.fromEntries(generated.component.replacements.map(r=>[r.name,r.complete_after]));
  const before=Object.fromEntries(generated.component.replacements.map(r=>[r.name,r.complete_before]));
  const SSA=new Function(ssaProgram+";return createF64ViewCloneSSAReviewer;")()(localU);
  const ssa=SSA.run(after,generated.headers),ssaRaw=hold("complete_SSA_return",encode(ssa));
  need(ssaRaw===await whole("expected complete SSA return",input.expected.ssa),"whole SSA return exactly equal");
  need(ssa.functions===4&&ssa.checks===4245,"actual four-function SSA count");
  const apply=ssa.complete_function_results.find(r=>r.name==="mse_f64_v1_apply");
  need(apply.blocks===36&&apply.instructions===117&&apply.highest_ssa_slot===322,"actual inlined apply limits");
  const modelFactory=new Function(modelProgram+";return createMseBinaryQueueBoundedControls;")();
  const model=modelFactory(localU).run(after,before,generated.contexts),modelRaw=hold("complete_NON_NATIVE_return",encode(model));
  need(modelRaw===await whole("expected complete bounded return",input.expected.model),"whole bounded return exactly equal");
  need(model.cases===68&&model.checks===299&&model.actual_native===false&&model.actual_Torch===false,"explicit finite non-native scope");
  const intermediate=JSON.parse(sources[fixed.sources.helper_component.blob_sha]);
  const oldAfter=Object.fromEntries(intermediate.replacements.map(r=>[r.name,r.complete_after]));
  for(const a of intermediate.additions)oldAfter[a.name]=a.complete_body;
  const prior=modelFactory(localU).run(oldAfter,before,generated.contexts);
  function withoutSteps(x){if(Array.isArray(x))return x.map(withoutSteps);if(x&&typeof x==="object")return Object.fromEntries(Object.entries(x).filter(([k])=>k!=="steps").map(([k,v])=>[k,withoutSteps(v)]));return x;}
  need(prior.complete_results.length===model.complete_results.length,"all intermediate cases present");
  const pairs=model.complete_results.map((r,i)=>{
   const equal=eq(withoutSteps(r),withoutSteps(prior.complete_results[i]));
   need(equal,"complete inline observable case "+r.name);
   return {name:r.name,complete_observable_equal:equal};
  });
  const equivalence={schema:"heptatorch.mse-binary-queue.inline-model-equivalence.v1",cases:pairs.length,complete_results:pairs,only_excluded_field:"steps: interpreter instruction/transfer count, not a native observation",actual_native:false,actual_Torch:false};
  const eqRaw=hold("complete_inline_equivalence",encode(equivalence));
  need(eqRaw===await whole("expected complete inline equivalence",input.expected.inline_equivalence),"whole inline equivalence exactly equal");
  return {schema:"heptatorch.mse-binary-queue.complete-inline-replay.v1",status:"PASS_FINITE_SOURCE_SSA_AND_EXPLICIT_NON_NATIVE_REPLAY",checks:checks.length,complete_checks:checks,complete_reads:reads,complete_return_captures:captures,source_checks:generated.check_count,SSA_checks:ssa.checks,NON_NATIVE_cases:model.cases,NON_NATIVE_checks:model.checks,inline_observable_cases:pairs.length,actual_CPython:false,actual_native:false,actual_Torch:false,full64_graph_executed:false,ref_writes:0};
 }
 return {run};
}
