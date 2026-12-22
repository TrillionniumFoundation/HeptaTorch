"use strict";
async function replayOneSidedF64Sub(input,read,H,capture){
 const checks=[],reads=[],cache=new Map(),captured=[];
 const exact=x=>({blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256});
 const encode=x=>JSON.stringify(x,null,2)+"\n";
 function need(ok,label){checks.push({label,pass:!!ok});if(!ok){const e=Error(label);e.complete_partial_result={checks,reads,captured};throw e;}}
 async function raw(p){const key=(p.repository||"TrillionniumFoundation/HeptaTorch")+":"+p.blob_sha;
  if(cache.has(key))return cache.get(key);
  const text=await read(p);need(typeof text==="string","complete physical body "+p.path);
  need(JSON.stringify(H.identity(text))===JSON.stringify(exact(p)),"complete three-part identity "+p.path);
  cache.set(key,text);reads.push({path:p.path,repository:p.repository||"TrillionniumFoundation/HeptaTorch",...exact(p)});return text;
 }
 async function retain(name,text){need(typeof capture==="function","complete raw capture callback");await capture(name,text);captured.push({name,...H.identity(text),captured_before_equality:true});}
 const componentRaw=await raw(input.component),component=JSON.parse(componentRaw);
 need(await raw(input.functions)===component.complete_after_hepta,"full three-function SOURCE artifact");
 const I=JSON.parse(await raw(input.derivation_input)),bodies={};
 for(const pin of [I.source_contract,...I.units])bodies[pin.blob_sha]=await raw(pin);
 const derive=(0,eval)((await raw(input.derivation_program))+"\nderiveOneSidedF64Sub");
 const derived=derive(I,bodies,H),derivedRaw=encode(derived);await retain("derivation",derivedRaw);
 need(derivedRaw===await raw(input.derivation_expected),"complete derivation raw return equality");
 need(encode(derived.component)===componentRaw,"complete published component equality");
 const factory=(0,eval)((await raw(input.SSA_program))+"\ncreateF64ViewCloneSSAReviewer");
 const after=Object.fromEntries(component.complete_replacements.map(r=>[r.name,r.complete_after]));
 const ss=factory(H).run(after,derived.headers),ssRaw=encode(ss);await retain("SSA",ssRaw);
 const manifest=JSON.parse(await raw(input.SSA_manifest));let expected="",next=0;
 need(manifest.logical_GET===false&&manifest.encoding==="utf-8","SSA physical reconstruction only");
 for(const p of manifest.parts){need(p.start===next&&p.end===p.start+p.bytes,"exact ordered raw part");expected+=await raw(p);next=p.end;}
 need(JSON.stringify(H.identity(expected))===JSON.stringify(manifest.logical_identity),"complete SSA reconstructed identity");
 need(ssRaw===expected,"complete SSA raw return equality");
 const M=JSON.parse(await raw(input.model_input)),C=JSON.parse(bodies[I.source_contract.blob_sha]);
 need(M.complete_component===componentRaw,"model actual component exact");
 for(const f of M.functions){
  need(C.complete_units.some(p=>JSON.stringify(p)===JSON.stringify(f.source)),"model exact current provider "+f.name);
  const unit=await raw(f.source);
  need(unit.slice(f.start,f.end)===f.complete_body,"whole current unit complete function slice "+f.name);
  need(JSON.stringify(H.identity(f.complete_body))===JSON.stringify(f.body),"complete model body identity "+f.name);
 }
 const cases=JSON.parse(await raw(input.focused_cases));
 need(JSON.stringify(cases.cases)===JSON.stringify(M.cases)&&JSON.stringify(cases.regressions)===JSON.stringify(M.regressions),"complete focused case population unchanged");
 const review=(0,eval)((await raw(input.model_program))+"\nreviewOneSidedF64Sub");
 const models=review(M,H),modelsRaw=encode(models);await retain("explicit_NON_NATIVE",modelsRaw);
 need(modelsRaw===await raw(input.model_expected),"complete NON_NATIVE raw return equality");
 need(derived.checks===257&&ss.checks===6802&&models.checks===480,"bounded result populations");
 need(component.added_functions.length===0&&component.changed_functions.length===3,"three replacements and no new function");
 need(models.actual_CPython===false&&models.actual_native===false&&models.actual_Torch===false,"no execution qualification transfer");
 return {schema:"heptatorch.f64-sub-one-sided.complete-replay.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY",
  input_sources:reads,physical_bodies:reads.length,physical_bytes:reads.reduce((a,p)=>a+p.bytes,0),checks:checks.length,complete_checks:checks,
  original_returns:captured,derivation_checks:derived.checks,SSA_checks:ss.checks,explicit_NON_NATIVE_checks:models.checks,
  component:input.component,case_counts:models.limits,actual_CPython:false,actual_Torch:false,actual_native:false,
  qualification:"Full original three returns captured before byte comparison. No compiler, native Owner, whole graph or actual gate run."};
}
