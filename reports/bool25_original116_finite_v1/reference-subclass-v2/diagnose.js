"use strict";
function diagnoseBool116RuntimeErrorSubclass(input,U) {
 const checks=[];
 function need(ok,reason,facts){if(!ok)throw Error("Bool116 original-refusal diagnosis: "+reason);checks.push({ordinal:checks.length+1,reason,facts:facts===undefined?null:facts});}
 function same(a,b){if(a===b)return true;if(a===null||b===null||typeof a!=="object"||typeof b!=="object")return false;if(Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));}
 function ident(raw,want,label){const x=U.identity(raw);need(same(x,want),"whole original "+label,x);return x;}
 need(input.schema==="heptatorch.bool25-original116.reference-refusal-diagnosis-input.v2","complete input schema");
 ident(input.complete_original_readers.identity,{bytes:2494,sha256:"df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"},"identity helper");
 ident(input.complete_original_readers.losslessJSON,{bytes:2852,sha256:"92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212"},"lossless JSON source");
 const original=input.complete_original_reference;
 ident(original.raw,{bytes:743807,sha256:"f77fa8326df7056aa56fdc4fa6ee9d0ff1ee495d98b4c764dd391fa572628bff"},"actual saved reference report");
 need(original.name==="selected/application/reference/report.json"&&same(U.identity(original.raw),original.identity),"exact original member association");
 const parser=new Function(input.complete_original_readers.losslessJSON)(),parsed=parser(original.raw),report=parsed.value;
 need(parsed.stats.complete_parse===true&&parsed.stats.exact_unsafe_integer_tokens===190&&
      parsed.stats.all_unsafe_numeric_lexemes_preserved===true,"complete reference JSON preserves every original unsafe numeric lexeme");
 need(report.status==="PASS_BOOL_NOT25_ACTUAL_PINNED_AVX2_REFERENCE_TRAJECTORY"&&
      report.trajectories.length===1&&report.trajectories[0].negative_events.length===3,"entire original reported reference scope");
 const event=report.trajectories[0].negative_events[2];
 need(event.label==="reject-F32-bitwise-not"&&event.expected_native_status===7,"exact original F32 semantic refusal role");
 need(same(Object.keys(event.actual_exception).sort(),["is_RuntimeError","message","type"]),"all original exception fields retained");
 need(event.actual_exception.type==="NotImplementedError"&&event.actual_exception.is_RuntimeError===true&&
      event.actual_exception.message==='"bitwise_not_cpu" not implemented for \'Float\'',
      "actual original exception category and concrete subtype",{...event.actual_exception});
 const oldClauses=[
  {field:"actual_exception.is_RuntimeError",actual:event.actual_exception.is_RuntimeError,accepted:event.actual_exception.is_RuntimeError===true},
  {field:"actual_exception.type exact RuntimeError",actual:event.actual_exception.type,accepted:event.actual_exception.type==="RuntimeError"},
  {field:"actual_exception.message string",actual:typeof event.actual_exception.message,accepted:typeof event.actual_exception.message==="string"},
  {field:"actual_all_tensors_unchanged",actual:event.actual_all_tensors_unchanged,accepted:event.actual_all_tensors_unchanged===true},
  {field:"complete five Tensor before/after equality",actual:same(event.actual_all_tensors_before,event.actual_all_tensors_after),accepted:same(event.actual_all_tensors_before,event.actual_all_tensors_after)},
  {field:"native_status_not_invented_for_Torch",actual:event.native_status_not_invented_for_Torch,accepted:event.native_status_not_invented_for_Torch===true}
 ];
 need(oldClauses.filter(x=>!x.accepted).length===1&&!oldClauses[1].accepted,"only the reader-added exact class name clause fails",oldClauses);
 need(same(Object.keys(event.actual_all_tensors_before).sort(),["bool_input","bool_output","f32_input","i64_input","i64_output"])&&
      same(event.actual_all_tensors_before,event.actual_all_tensors_after),"every field of all five original before/after Tensor observations is unchanged");
 const python=input.complete_original_torch_case,wrapper=input.complete_original_reference_wrapper;
 ident(python.complete_source,{bytes:9444,sha256:"45fe214bddbbec1c2440b84ca21773fff72d380b7a5a574985fd645912fc7a86"},"original complete torch_case.py");
 ident(wrapper.complete_source,{bytes:11157,sha256:"c51e03949a4dd98bcb13da96d08b4ec2204d3a6c49bceaebd466d7479e01b656"},"original complete reference.py");
 need(python.path==="tests/bool_not25_existing_images3435_v1/torch_case.py"&&
      python.blob==="4e39b017f4523c40752ba1637c876981e8ea99dd","exact original Python adapter origin");
 const py=python.complete_source;
 for(const part of [
  'except RuntimeError as error:',
  'actual_exception=dict(type=type(error).__name__, message=str(error), is_RuntimeError=isinstance(error, RuntimeError))',
  'need(event["actual_exception"]["is_RuntimeError"] is True\n         and event["actual_all_tensors_unchanged"] is True\n         and event["actual_all_tensors_before"] == event["actual_all_tensors_after"]'
 ])need(py.includes(part),"complete original adapter clause "+part);
 need(!py.includes('event["actual_exception"]["type"] == "RuntimeError"'),"original complete comparator has no exact type-name equality");
 need(wrapper.complete_source.includes('adapter, adapter_code = G.local("torch_case.py")')&&
      wrapper.complete_source.includes('return adapter.trajectory(torch, item, tensor)')&&
      wrapper.complete_source.includes('complete_actual_code=dict(helper=helper_code, cases=cases_code, adapter=adapter_code)'),
      "actual original reference wrapper loads, invokes and records the complete adapter");
 const sourceRows=Object.entries(report.captured_inputs).filter(([p])=>p.endsWith("/"+python.path));
 need(sourceRows.length===1&&same(sourceRows[0][1].identity,python.identity),"whole actual captured-input source identity equals frozen Python adapter");
 need(same(Object.keys(report.complete_actual_code.adapter).sort(),["compare_trajectory","need","trajectory"])&&
      typeof report.complete_actual_code.adapter.trajectory.code==="object"&&
      typeof report.complete_actual_code.adapter.compare_trajectory.code==="object",
      "complete original adapter code records remain in the saved raw report; no independent CPython recompilation asserted");
 const edit=input.complete_source_edit,before=edit.before.raw,after=edit.after.raw,e=edit.complete_single_source_edit;
 ident(before,{bytes:12398,sha256:"14fb3813398d9d8c4c1e9b7fc0f911991fd5300c745cc9b5f983ca7835fa69c0"},"unchanged first failed JavaScript reader");
 ident(after,{bytes:12433,sha256:"657619d8d4c67c55c3163a06987bded10b94a78378b70587d18c878efe808499"},"one-expression candidate JavaScript reader");
 need(e.offset===8155&&e.old==='e.actual_exception.type==="RuntimeError"'&&
      e.replacement==='typeof e.actual_exception.type==="string"&&e.actual_exception.type.length>0',"exact one-expression source edit");
 need(before.indexOf(e.old)===e.offset&&before.indexOf(e.old,e.offset+1)===-1,"unique complete before-image");
 need(before.slice(0,e.offset)+e.replacement+before.slice(e.offset+e.old.length)===after,"whole forward source derivation");
 need(after.slice(0,e.offset)+e.old+after.slice(e.offset+e.replacement.length)===before&&
      after.replace(e.replacement,e.old)===before,"both complete source inverses");
 new Function(after+";return createBool25ReferenceComparison;");
 need(true,"candidate complete JavaScript grammar only, no referenceScope call");
 function expression(raw){
  const marker="const e=t.negative_events[2];need(",
        at=raw.indexOf(marker),end=raw.indexOf(',"whole actual semantic F32 refusal and every observed field");',at);
  need(at>=0&&end>at,"whole exact failed conjunction expression");
  return raw.slice(at+marker.length,end);
 }
 const oldExpression=expression(before),newExpression=expression(after);
 need(oldExpression.replace(e.old,e.replacement)===newExpression,"all other compound refusal predicates stay byte-for-byte");
 const oldPredicate=new Function("e","same","return ("+oldExpression+");"),
       candidatePredicate=new Function("e","same","return ("+newExpression+");");
 need(oldPredicate(event,same)===false&&candidatePredicate(event,same)===true,
      "only the isolated failed predicate is evaluated on the already saved actual event; full semantic reader is not invoked");
 const controls=[];
 function control(name,mutate,want){const value=JSON.parse(JSON.stringify(event));mutate(value);
  const actual=candidatePredicate(value,same);need(actual===want,"bounded explicit predicate control "+name);
  controls.push({name,expected:want,actual,synthetic_mutation_of_original_event:true});}
 control("reported RuntimeError base type keeps original category",x=>{x.actual_exception.type="RuntimeError";},true);
 control("reported actual NotImplementedError subtype keeps original category",x=>{},true);
 control("false original isinstance category refuses",x=>{x.actual_exception.is_RuntimeError=false;},false);
 control("null type metadata refuses",x=>{x.actual_exception.type=null;},false);
 control("empty type metadata refuses",x=>{x.actual_exception.type="";},false);
 control("numeric type metadata refuses",x=>{x.actual_exception.type=17;},false);
 control("non-string full message refuses",x=>{x.actual_exception.message=17;},false);
 control("explicit changed-tensors result refuses",x=>{x.actual_all_tensors_unchanged=false;},false);
 control("single extra after-field refuses",x=>{x.actual_all_tensors_after.bool_input.extra_diagnostic_field=1;},false);
 control("missing whole after-tensor refuses",x=>{delete x.actual_all_tensors_after.i64_output;},false);
 control("invented native status flag refuses",x=>{x.native_status_not_invented_for_Torch=false;},false);
 const lb=JSON.parse(edit.loader_before.raw),la=JSON.parse(edit.loader_after.raw),
       beforeModule=lb.modules.find(x=>x.name==="reference.js"),afterModule=la.modules.find(x=>x.name==="reference.js");
 need(same(beforeModule,edit.loader_old_complete_module)&&same(afterModule,edit.loader_new_complete_module),"complete old/new loader module pins");
 need(afterModule.blob_sha==="22b18d2649b0452dd2f6bc5679e062f3df8b7658"&&
      same({bytes:afterModule.bytes,sha256:afterModule.sha256},U.identity(after)),"loader pins full exact corrected module");
 la.modules[la.modules.findIndex(x=>x.name==="reference.js")]=beforeModule;
 need(JSON.stringify(la,null,2)+"\n"===edit.loader_before.raw,"every other original loader byte and module pin preserved by full inverse");
 need(input.complete_original_failure.check_ordinal===37372&&
      input.complete_original_failure.message==="Bool25 finite reader: whole actual semantic F32 refusal and every observed field",
      "original actual failure remains complete and unchanged");
 need(input.new_full_semantic_pass_executed===false&&input.original_application_or_ZIP_reexecuted===false,
      "diagnostic did not rerun a full semantic pass or original application or ZIP decoder");
 return {
  schema:"heptatorch.bool25-original116.reference-refusal-diagnosis.v2",
  status:"PASS_CONFIRMED_READER_ONLY_EXCESS_EXACT_EXCEPTION_TYPE_GUARD",
  checks:checks.length,complete_checks:checks,complete_isolated_predicate_controls:controls,
  complete_original_exception_event:event,complete_old_conjunct_results:oldClauses,
  complete_original_failure:input.complete_original_failure,
  original_reference_identity:original.identity,
  exact_original_source_mapping:{path:python.path,blob_sha:python.blob,identity:python.identity,
      complete_original_captured_input:sourceRows[0]},
  source_change:edit.complete_single_source_edit,
  original_complete_runtimeerror_and_before_after_predicates_preserved:true,
  original_type_name_or_message_rewritten:false,original_failure_reclassified:false,
  product_numerical_failure_demonstrated:false,
  full_corrected_semantic_reader_executed:false,full_corrected_semantic_status:"PENDING_ROOT_REVIEW_AND_GO",
  archived_Python_executed:false,new_HIA_or_native_or_Torch_executed:false,
  ZIP_or_original_application_reexecuted:false,all_full_qualification_boundaries_remain_HOLD:true
 };
}
