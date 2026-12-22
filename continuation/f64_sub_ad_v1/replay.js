"use strict";
async function replayF64SubComponent(input,readRaw,capture,U){
 const checks=[],reads=[],cache=new Map(),outputs=[];
 function need(ok,label){checks.push({label,pass:!!ok});if(!ok){const e=Error(label);e.complete_partial_result={checks,reads,outputs};throw e;}}
 async function whole(pin){if(cache.has(pin.blob_sha))return cache.get(pin.blob_sha);const raw=await readRaw(pin);need(typeof raw==="string","whole source text "+pin.path);const id=U.identity(raw);need(id.blob_sha===pin.blob_sha&&id.bytes===pin.bytes&&id.sha256===pin.sha256,"complete three identities "+pin.path);cache.set(pin.blob_sha,raw);reads.push(pin);return raw;}
 need(input.schema==="heptatorch.f64-sub.finite-replay-input.v1","exact replay input");
 const raw={};for(const [role,pin]of Object.entries(input.files))raw[role]=await whole(pin);
 const fixed=JSON.parse(raw.input),component=JSON.parse(raw.component),fixture=JSON.parse(raw.cases),support=JSON.parse(raw.support);
 for(const pin of input.whole_header_units)await whole(pin);
 for(const row of fixed.functions){const unit=await whole(row.source_unit);need(unit.slice(row.start,row.end)===row.complete_before,"actual original complete function range "+row.name);need(unit.split(row.complete_before).length===2,"unique whole original "+row.name);}
 for(const h of fixed.complete_call_headers){const unit=await whole(h.source_unit);need(unit.split("\n").includes(h.complete_header),"actual full callee declaration "+h.name);}
 need((await whole(support.source_unit)).slice(support.start,support.end)===support.complete_body,"actual complete gradient-copy source range");
 async function save(name,value,expected){const text=JSON.stringify(value,null,2)+"\n";await capture(name,text);outputs.push({name,identity:U.identity(text),captured_before_comparison:true});need(text===expected,name+" entire return exactly reproduced");return value;}
 const build=(0,eval)(raw.generator+"\n;buildF64SubComponent;");
 const made=await save("component",build(fixed,U),raw.component);
 need(made.source_check_count===input.expected.generator_checks,"generator complete check count");
 need(made.complete_after_hepta===raw.hepta,"all four replacement HIA bodies exact");
 need(raw.hepta.includes('{"value":9223372036854775808}')&&!raw.hepta.includes('{"value":9223372036854776000}'),"exact lexical u64 sign mask survives every serialization");
 const SSA=(0,eval)(raw.ssa+"\n;createF64ViewCloneSSAReviewer;")(U),bodies=Object.fromEntries(component.complete_replacements.map(r=>[r.name,r.complete_after])),headers=Object.fromEntries(fixed.complete_call_headers.map(h=>[h.name,{parameters:h.parameters,results:h.results}]));
 const sr=await save("SSA",SSA.run(bodies,headers),raw.ssa_result);need(sr.checks===input.expected.SSA_checks,"all finite SSA checks");
 const model=(0,eval)(raw.model+"\n;runF64SubFiniteNonNative;");
 const mr=await save("NON_NATIVE",model(component,fixture,support,U),raw.model_result);need(mr.checks===input.expected.NON_NATIVE_checks&&mr.cases===input.expected.NON_NATIVE_scenarios,"all bounded NON_NATIVE scenarios");
 need(component.changed_functions===4&&component.added_functions===0,"core definition count unchanged");
 return{schema:"heptatorch.f64-sub.finite-replay-result.v1",status:"PASS_FINITE_SOURCE_COMPONENT_AND_NON_NATIVE_REPLAY",checks:checks.length,complete_checks:checks,complete_reads:reads,complete_output_identities:outputs,generator_checks:made.source_check_count,SSA_checks:sr.checks,NON_NATIVE_checks:mr.checks,NON_NATIVE_scenarios:mr.cases,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,actual_Owner_atomicity:false,qualification:"NONE"};
}
