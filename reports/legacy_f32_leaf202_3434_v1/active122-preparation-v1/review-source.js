function review3434ActiveBindingInput(packet){
const identity=new Function(packet.complete_identity_utility)().identity;let checks=0;const reports=[];
function need(ok,m){checks++;if(!ok)throw Error("3434 active122 source review: "+m);}
function same(a,b,m){need(JSON.stringify(a)===JSON.stringify(b),m);}
function reconstruct(original,edits,expected,label){
 let current=original;const stages=[];
 for(const e of edits){
  same(identity(current),e.original,label+" full before");const positions=[];for(let p=0;(p=current.indexOf(e.before,p))>=0;p+=e.before.length)positions.push(p);
  same(positions,e.positions,label+" exact intervals");need(positions.length===e.occurrences,label+" count");
  const next=current.split(e.before).join(e.after);same(identity(next),e.derived,label+" full after");need(next.split(e.after).length-1===e.occurrences,label+" reverse count");
  need(next.split(e.after).join(e.before)===current,label+" global inverse");
  let rev=next;for(let i=positions.length-1;i>=0;i--){const at=positions[i]+i*(e.after.length-e.before.length);need(rev.slice(at,at+e.after.length)===e.after,label+" inverse interval");rev=rev.slice(0,at)+e.before+rev.slice(at+e.after.length);}
  need(rev===current,label+" coordinate inverse");stages.push({label:e.label,original:e.original,derived:e.derived,occurrences:e.occurrences});current=next;
 }
 need(current===expected,label+" whole result");
 for(const e of [...edits].reverse()){need(current.split(e.after).length-1===e.occurrences,label+" final reverse occurrence");current=current.split(e.after).join(e.before);}
 need(current===original,label+" whole final inverse");
 reports.push({label,original:identity(original),derived:identity(expected),stages,whole_global_and_coordinate_inverse:true});
}
const oldRaw=packet.complete_original_input_raw,newRaw=packet.complete_active_input_raw;
same(identity(oldRaw),{bytes:241003,sha256:"5af73203b6e03d334695d7444401175590d3c559c8e60ca25f45d457e1fc67f2"},"exact original e13");
same(identity(newRaw),{bytes:253715,sha256:"40f32aab32cc91dddc3a0a706f9fc1e3b1b8ef58f10ecd9477cfa8318659b3c9"},"exact active122 input");
const old=JSON.parse(oldRaw),p=JSON.parse(newRaw);
reconstruct(old.complete_runner,packet.runner_whole_edits,p.complete_runner,"eight runner edits");
reconstruct(old.complete_runner_generator,packet.generator_whole_edits,p.complete_runner_generator,"two generator edits");
reconstruct(oldRaw,packet.input_whole_edits,newRaw,"nine full serialized input edits");
reconstruct(packet.complete_original_execution_wrapper,packet.wrapper_whole_edits,packet.complete_execution_wrapper,"six wrapper edits");
need(packet.runner_whole_edits.length===8&&packet.generator_whole_edits.length===2&&packet.input_whole_edits.length===9&&packet.wrapper_whole_edits.length===6,"exact transaction census");
reconstruct(p.complete_runner_derivation.complete_original,p.complete_runner_derivation.edits,p.complete_runner,"all33 historical runner edits");
const generated=new Function("return ("+p.complete_runner_generator+");")()({identityCode:p.complete_identity_utility,complete_original:p.complete_runner_derivation.complete_original,edits:p.complete_runner_derivation.edits});
need(generated===p.complete_runner,"original strict generator reproduces whole new runner");
need(typeof new Function("return ("+p.complete_runner+");")()==="function","runner JavaScript parses without invoking it");
new Function("tools","load","store","notify","text","return (async()=>{"+packet.complete_execution_wrapper+"})();");
for(const[key,pin]of Object.entries(p.fixed_code_identities))same(identity(p[key]),pin,"whole fixed source "+key);
const unchanged=Object.keys(old).filter(k=>JSON.stringify(old[k])===JSON.stringify(p[k]));
same(unchanged,packet.unchanged_top_fields,"entire unchanged top-level field census");
for(const k of ["complete_executor","complete_reverse_reference","complete_source_parser","complete_original_engine","complete_original_session","complete_original_byte_delta","complete_tensor_capture","complete_original_final_empty_Owner_reader","complete_legacy_inline_work_reader","complete_case","complete_reference","complete_source_index","complete_source_composition_report"])same(p[k],old[k],"fixed critical full field "+k);
same(p.fixture_identity,old.fixture_identity,"whole fixture identity");same(p.reference_identity,old.reference_identity,"whole finite reference identity");
same(p.complete_source_composition_report.candidate,{bytes:11274792,sha256:"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"},"same exact3434 HIA");
same(p.legacy202_active_binding_extension.expected,{public_commands:122,entry_trials:123,tensor_observations:29,original_public_commands_preserved:110,new_query_commands:6,new_read_commands:6},"explicit122/123/29 profile");
const names=Object.entries(p.complete_case.inputs).filter(([n,v])=>v.requires).map(([n])=>n);same(names,["a","b","c"],"same three required inputs");
need(p.complete_runner.includes(packet.complete_new_observation_helper),"full new helper present");
need((p.complete_runner.match(/observeActiveLeafBindings\("first",inputTensors\)/g)||[]).length===1&&(p.complete_runner.match(/observeActiveLeafBindings\("second",inputTensors\)/g)||[]).length===1,"exactly two observation sites");
need((packet.complete_new_observation_helper.match(/tensor\(/g)||[]).length===1,"each iteration uses existing two-command tensor observer once");
need(packet.complete_new_observation_helper.includes('["202","1","2",tokens[name],"0","0","0","0"]')&&packet.complete_new_observation_helper.includes('["202","1","3",tokens[name],"0","0","0","0"]'),"exact original query/read opcodes");
for(const str of ["actual[0].before,actual[0].after","actual[1].before,actual[1].after",'got.complete_descriptor_words[45]==="1"',"BigInt(got.complete_descriptor_words[48])>0n","BigInt(got.complete_descriptor_words[49])>0n","valueProjection(baselineInputs[name]),valueProjection(got)"])need(packet.complete_new_observation_helper.includes(str),"strict additional observation predicate "+str);
for(const name of ["nonempty","bound"])need(p.complete_runner.includes('"ranknlegacy202_leaf_lifecycle.'+name+'"'),"require actual "+name+" HIA coverage before PASS");
same(identity(packet.complete_original_HIA_leaf_lifecycle),{bytes:3459,sha256:"8e1cc6441ecec132b76e3b0e6a551771b6a7cb95f0b1ed6628a1de0630a138aa"},"complete original active binding HIA body");
need(packet.complete_execution_wrapper.includes('if(load("legacy202:active122-actual-run-start"))throw Error("Existing execution record forbids duplicate HIA invocation")'),"separate one-execution guard");
need(packet.complete_execution_wrapper.includes("start+=2800000")&&packet.complete_execution_wrapper.includes('store("legacy202:active122-complete-source",null)'),"same bounded complete result freezing and source release");
need(!packet.complete_execution_wrapper.includes("legacy202:actual3434-"),"old actual evidence store never overwritten");
need(packet.preparation_scope.actual_HIA_executed===false&&packet.preparation_scope.actual_native_executed===false,"preparation-only status");
return {schema:"heptatorch.legacy2023434.active122.source-review.v1",status:"PASS_COMPLETE_ACTIVE122_SOURCE_PREPARATION_NOT_EXECUTED",checks,input:identity(newRaw),runner:identity(p.complete_runner),generator:identity(p.complete_runner_generator),wrapper:identity(packet.complete_execution_wrapper),source:p.complete_source_composition_report.candidate,whole_derivations:reports,unchanged_top_fields:unchanged,unchanged_fixed_code:Object.keys(p.fixed_code_identities).filter(k=>k!=="complete_runner"&&k!=="complete_runner_generator").map(k=>({field:k,...p.fixed_code_identities[k]})),expected:p.legacy202_active_binding_extension.expected,required_actual_new_coverage:p.legacy202_active_binding_extension.required_actual_coverage,original_ordinary110_commands_math_refusals_release_preserved:true,adds_only_twelve_existing_public202_query_read_commands:true,all_original_runtime_limits_preserved:true,no_Owner_injection_or_mutation:true,actual_HIA_executed:false,actual_Python_executed:false,actual_native_executed:false,actual_Torch_executed:false,qualification:"Source-only preparation; execution requires root review and a free sole VM window. Successful actual trace is not inherited from original110."};
}