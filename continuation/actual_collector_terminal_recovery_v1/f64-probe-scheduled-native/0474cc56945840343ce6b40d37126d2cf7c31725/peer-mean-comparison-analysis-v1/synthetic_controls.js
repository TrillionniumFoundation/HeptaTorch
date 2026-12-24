function runMeanComparisonSyntheticControls(H, create, contractRaw, sourceBodies) {
"use strict";
const engine=create(H,contractRaw,sourceBodies),C=JSON.parse(contractRaw),checks=[];
function need(v,name,detail){if(!v)throw Error("synthetic mean analyzer control: "+name);checks.push({name,status:"PASS",...(detail===undefined?{}:{detail})});}
const clone=x=>JSON.parse(JSON.stringify(x)),N=lexeme=>({$synthetic_numeric_lexeme:lexeme});
function encode(x){if(x&&typeof x==="object"&&!Array.isArray(x)&&Object.keys(x).length===1&&typeof x.$synthetic_numeric_lexeme==="string")return x.$synthetic_numeric_lexeme;
 if(x===null||typeof x==="boolean"||typeof x==="string")return JSON.stringify(x);
 if(typeof x==="number"){if(!Number.isSafeInteger(x))throw Error("synthetic ordinary numbers restricted to small integers");return String(x);}
 if(Array.isArray(x))return "["+x.map(encode).join(",")+"]";
 if(x&&typeof x==="object")return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+encode(x[k])).join(",")+"}";
 throw Error("synthetic unsupported value");}
function observed(dtype){return {SYNTHETIC_TEST_ONLY:true,dtype,shape:[],logical_words:[{ieee_little_endian:dtype==="float32"?"0000803f":"000000000000f03f"}],unsafe_integer:N("9007199254740993"),max_unsigned64:N("18446744073709551615"),signed_JSON_zero:N("-0.0")};}
const unequalCore=new Set([0,1,2,5,6,7,10,12,13]);
function coreReport(){const rows=engine.core_names.map((name,i)=>{const a={name,status:"PASS",observed:observed("float64")},b=clone(a);
 switch(i){
 case 0:b.observed.logical_words[0].ieee_little_endian="010000000000f03f";break;
 case 1:b.observed.unsafe_integer=N("9007199254740992");break;
 case 2:b.observed.unsafe_integer=N("9007199254740993.0");break;
 case 3:b.observed.signed_JSON_zero=N("0.0");break;
 case 4:a.observed.boolean_int_boundary=true;b.observed.boolean_int_boundary=1;break;
 case 5:a.observed.only_native={leaf:N("18446744073709551615")};break;
 case 6:a.observed.array=[1,2,3];b.observed.array=[1,2];break;
 case 7:a.observed.container=[];b.observed.container={};break;
 case 8:a.observed.cross_type=N("9007199254740992");b.observed.cross_type=N("9007199254740992.0");break;
 case 9:a.observed.decimal=N("1.50");b.observed.decimal=N("1.5");break;
 case 10:a.observed["a/b~"]="left";b.observed["a/b~"]="right";break;
 case 11:a.observed.nan={class:"nan"};b.observed.nan={class:"nan"};break;
 case 12:a.observed.logical_words[0].ieee_little_endian="0000000000000080";b.observed.logical_words[0].ieee_little_endian="0000000000000000";break;
 case 13:b.observed.max_unsigned64=N("18446744073709551614");break;
 }
 return {ordinal:i,name,equal:!unequalCore.has(i),complete_native:a,complete_Torch:b};
 });
 return {schema:"heptatorch.f64.mean-ad.strict-paired-comparison.v1",status:"FAIL_COMPLETE_EXACT_FIXED_F64_MEAN_AD_CASES",complete_comparisons:rows,finite_infinity_signed_zero_original_bits_compared:true,NaN_class_only_in_comparison_original_payloads_retained_in_reports:true,tolerance_used:false,source_predictions_used_as_oracle:false,full_F64_mean_equivalence_claimed:false};
}
function publicReport(form){const core=coreReport(),rows=engine.public_names.map((name,i)=>{const a={name,status:"PASS",observed:observed("float32")},b=clone(a);if(i===0)b.observed.logical_words[0].ieee_little_endian="0100803f";return {ordinal:i,name,equal:i!==0,complete_native:a,complete_Torch:b};});
 for(const row of core.complete_comparisons)rows.push({...clone(row),ordinal:rows.length});
 return {schema:"heptatorch.f64.mean-ad.public-entry-comparison.v1",status:"FAIL_COMPLETE_EXACT_PUBLIC_MEAN_CASES",public_call_form:form,complete_comparisons:rows,complete_original_AD_comparison:core,original_71_case_comparator_unchanged:true,tolerance_used:false,source_predictions_used_as_oracle:false,NaN_class_only_original_payloads_retained:true,full_F64_mean_equivalence_claimed:false};
}
const models=Object.fromEntries(engine.roster.map(r=>[r.role,r.kind==="core"?coreReport():publicReport(r.call_form)]));
function packet(values){const bodies=Object.fromEntries(engine.roster.map(r=>[r.role,encode(values[r.role])+"\n"]));const manifest={schema:"heptatorch.six-original-mean-comparison-analysis-input.v1",evidence_kind:"SYNTHETIC_TEST_ONLY",original_run:{run_id:"SYNTHETIC_TEST_ONLY",job_id:"SYNTHETIC_TEST_ONLY",head_sha:"SYNTHETIC_TEST_ONLY"},analysis_contract:{path:C.self_path,...H.identity(contractRaw)},reports:engine.roster.map(r=>({role:r.role,original_identity:H.identity(bodies[r.role]),original_relative_path:r.role.split("/")[0]+"/comparison-"+r.side+".json",retention:{evidence_kind:"SYNTHETIC_TEST_ONLY",description:"Generated solely to test the analyzer; never an actual native/Torch report."}}))};return {manifest,bodies};}
const positivePacket=packet(models),positive=engine.analyzeSynthetic(positivePacket.manifest,positivePacket.bodies);
need(positive.evidence_kind==="SYNTHETIC_TEST_ONLY"&&positive.limits.actual_reports_read===false,"synthetic evidence cannot become actual");
need(positive.top_level_comparison_rows===442&&positive.nested_original_AD_aliases===284,"all2x71+4x75 and4x71 nested aliases processed");
need(positive.reports_with_original_FAIL_status===6&&positive.total_unequal_rows===58,"all six synthetic failure states preserved and58 independently selected failed rows");
need(positive.total_unequal_leaves===58&&positive.complete_reports.reduce((s,x)=>s+x.structural_difference_count,0)===6,"every58 unequal leaves and6 structural differences enumerated");
need(positive.complete_reports.reduce((s,x)=>s+x.equal_value_representation_difference_count,0)===24,"all24 lexeme/type differences equal under original Python semantics retained separately");
const first=positive.complete_reports[0],unsafe=first.complete_row_analysis[1].unequal_leaves[0];
need(unsafe.native.original_number_lexeme==="9007199254740993"&&unsafe.Torch.original_number_lexeme==="9007199254740992"&&unsafe.native.exceeds_JS_safe_integer===true,"adjacent integers above2^53 remain distinct");
const uint=first.complete_row_analysis[13].unequal_leaves[0];
need(uint.native.original_number_lexeme==="18446744073709551615"&&uint.Torch.original_number_lexeme==="18446744073709551614","unsigned64 integer lexemes retained without Number conversion");
need(first.complete_row_analysis[10].unequal_leaves[0].native.json_pointer.endsWith("/a~1b~0"),"JSON pointer slash and tilde escaping");
need(first.NaN_comparison_class_nodes.length>0&&first.NaN_comparison_class_nodes.every(x=>x.original_payload_present_here===false)&&first.NaN_payload_not_in_comparison_not_reconstructed===true,"class-only NaNs never acquire invented payload bits");
need(first.complete_original_bit_string_census.some(x=>x.decoded_value==="0000000000000080")&&first.complete_original_bit_string_census.some(x=>x.decoded_value==="0000000000000000"),"both original signed-zero IEEE word strings retained");

function pair(a,b){const d=engine.parseLossless('{"a":'+a+',"b":'+b+'}');return {doc:d,a:d.root.lookup.get("a"),b:d.root.lookup.get("b")};}
const unitCases=[
 ["adjacent_large_int","9007199254740993","9007199254740992",false],
 ["large_int_float_exact","9007199254740992","9007199254740992.0",true],
 ["large_int_float_rounded","9007199254740993","9007199254740993.0",false],
 ["unsigned64_adjacent","18446744073709551615","18446744073709551614",false],
 ["negative_large_int","-9007199254740993","-9007199254740992",false],
 ["signed_decimal_zero","-0.0","0.0",true],
 ["bool_int_original_semantics","true","1",true],
 ["bool_float_original_semantics","false","0.0",true],
 ["int_float_decimal","3","3.0",true],
 ["different_real_float","0.1","0.10000000000000002",false],
 ["subnormal_float","5e-324","0.0",false],
 ["null_missing","{\"a\":null}","{}",false],
 ["array_order","[1,2]","[2,1]",false],
 ["object_order","{\"a\":1,\"b\":2}","{\"b\":2,\"a\":1}",true],
 ["empty_container_kind","[]","{}",false],
 ["nan_class","{\"class\":\"nan\"}","{\"class\":\"nan\"}",true]];
for(const [name,a,b,expected] of unitCases){const p=pair(a,b);need(engine.pythonEqual(p.a,p.b)===expected,"lossless equality "+name,{native_original_JSON:a,Torch_original_JSON:b,expected_original_Python_equality:expected});}
const structurePair=pair('{"0":1}','[1]'),structureDiff=engine.differences(structurePair.doc,structurePair.a,structurePair.b,["a"],["b"]);
need(structureDiff.structural_differences.length===1&&structureDiff.unequal_leaves.length===0,"different container kinds with equal actual child values do not invent missing leaves");
const emptyDiff=first.complete_row_analysis[7].unequal_leaves;
need(emptyDiff.length===1&&emptyDiff[0].native.present===true&&emptyDiff[0].Torch.present===true&&emptyDiff[0].reason==="different_empty_container_kinds","both present empty containers retain their exact unequal values");
const unicodeRaw='{"a/b~":"é😀","x":9007199254740993}',unicode=engine.parseLossless(unicodeRaw),un=unicode.root.lookup.get("a/b~"),ud=engine.describe(unicode,un,["a/b~"]);
need(ud.json_pointer==="/a~1b~0"&&ud.original_UTF8_byte_range[0]===H.identity(unicodeRaw.slice(0,un.start)).bytes&&ud.original_UTF8_byte_range[1]===H.identity(unicodeRaw.slice(0,un.end)).bytes,"exact UTF8 ranges with multibyte and astral characters");
function rejects(name,call,fragment){let error=null;try{call();}catch(e){error=e;}need(error!==null&&String(error.message).includes(fragment),"rejection "+name,{complete_error:String(error&&error.message),required_predicate_fragment:fragment});}
function modelReject(name,mutate,fragment){const values=clone(models);mutate(values);const p=packet(values);rejects(name,()=>engine.analyzeSynthetic(p.manifest,p.bodies),fragment);}
modelReject("unknown_original_root_field",v=>{v["core_mean/a"].extra=true;},"exact original core comparison fields");
modelReject("missing_71st_core_row",v=>{v["core_mean/a"].complete_comparisons.pop();},"entire original comparison population");
modelReject("wrong_case_order",v=>{const r=v["core_mean/a"].complete_comparisons;[r[0],r[1]]=[r[1],r[0]];},"original case order");
modelReject("float_ordinal",v=>{v["core_mean/a"].complete_comparisons[0].ordinal=N("0.0");},"exact small integer field");
modelReject("forged_equal_flag",v=>{v["core_mean/a"].complete_comparisons[0].equal=true;},"stored equal flag");
modelReject("forged_PASS_status",v=>{v["core_mean/a"].status="PASS_COMPLETE_EXACT_FIXED_F64_MEAN_AD_CASES";},"original complete PASS/FAIL state");
modelReject("wrong_public_call_form",v=>{v["public_mean_tensor/a"].public_call_form="functional";},"exact public call form");
modelReject("wrong_nested_alias_values",v=>{const r=v["public_mean_tensor/a"].complete_original_AD_comparison.complete_comparisons[14];r.complete_native.observed.unsafe_integer=N("9007199254740995");r.complete_Torch.observed.unsafe_integer=N("9007199254740995");},"entire public/nested original71 alias");
modelReject("wrong_nested_ordinal",v=>{v["public_mean_tensor/a"].complete_original_AD_comparison.complete_comparisons[0].ordinal=4;},"original case order");
modelReject("tolerance_inflation",v=>{v["core_mean/a"].tolerance_used=true;},"original no-qualification flag tolerance_used");
modelReject("source_oracle_inflation",v=>{v["core_mean/a"].source_predictions_used_as_oracle=true;},"original no-qualification flag source_predictions_used_as_oracle");
modelReject("wrong_original_schema",v=>{v["core_mean/a"].schema="wrong";},"exact original comparison schema");
modelReject("failed_local_row",v=>{v["core_mean/a"].complete_comparisons[0].complete_native.status="FAIL";},"complete original locally passed row");
modelReject("nonobject_observation",v=>{v["core_mean/a"].complete_comparisons[0].complete_native.observed=[];},"complete original locally passed row");
modelReject("missing_complete_Torch",v=>{delete v["core_mean/a"].complete_comparisons[0].complete_Torch;},"exact comparison row fields");
modelReject("changed_NaN_scope",v=>{v["core_mean/a"].NaN_class_only_in_comparison_original_payloads_retained_in_reports=false;},"original finite bits and NaN comparison scope");
modelReject("omitted_public_original_comparator",v=>{v["public_mean_tensor/a"].original_71_case_comparator_unchanged=false;},"exact public call form");
for(const [name,raw,fragment]of[
 ["duplicate_key",'{"a":1,"a":2}',"duplicate decoded JSON key"],
 ["escaped_duplicate_key",'{"a":1,"\\u0061":2}',"duplicate decoded JSON key"],
 ["NaN_token",'{"a":NaN}',"JSON value token"],
 ["Infinity_token",'{"a":Infinity}',"JSON value token"],
 ["overflow_decimal",'{"a":1e999}',"nonfinite decimal"],
 ["leading_zero",'{"a":01}',"object closing brace"],
 ["trailing_content",'{"a":1}{}',"no trailing JSON content"],
 ["unterminated_string",'{"a":"x}',"unterminated string"],
 ["depth_budget","[".repeat(258)+"0"+"]".repeat(258),"depth budget"],
 ["numeric_token_budget","1".repeat(4301),"numeric-token budget"]])rejects(name,()=>engine.parseLossless(raw),fragment);
const wrongId=clone(positivePacket.manifest);wrongId.reports[0].original_identity.sha256="0".repeat(64);
rejects("wrong_whole_report_identity",()=>engine.analyzeSynthetic(wrongId,positivePacket.bodies),"whole actual report three identities");
const wrongRole=clone(positivePacket.manifest);[wrongRole.reports[0],wrongRole.reports[1]]=[wrongRole.reports[1],wrongRole.reports[0]];
rejects("wrong_six_role_order",()=>engine.analyzeSynthetic(wrongRole,positivePacket.bodies),"exact six report role order");
const forgedActual=clone(positivePacket.manifest);forgedActual.evidence_kind="ACTUAL_RETAINED_ORIGINAL_REPORTS";
rejects("synthetic_actual_kind_mix",()=>engine.analyzeSynthetic(forgedActual,positivePacket.bodies),"explicit original/synthetic evidence kind");
const sourceMutation={...sourceBodies,core_suite:sourceBodies.core_suite+"\n"};
rejects("changed_original_suite_body",()=>create(H,contractRaw,sourceMutation),"whole source three identities core_suite");
const completePositiveRaw=JSON.stringify(positive,null,2)+"\n";
return {summary:{schema:"heptatorch.lossless-mean-analyzer.synthetic-controls.v1",status:"PASS_HOSTED_SYNTHETIC_ANALYZER_CONTROLS_ONLY",control_count:checks.length,complete_controls:checks,complete_positive_analysis_identity:H.identity(completePositiveRaw),complete_generated_manifest:positivePacket.manifest,complete_generated_report_identities:positivePacket.manifest.reports.map(x=>({role:x.role,identity:x.original_identity})),synthetic_rows:442,synthetic_nested_aliases:284,synthetic_failed_rows:58,synthetic_unequal_leaves:58,actual_original_reports_read:0,actual_CPython:false,actual_native:false,actual_Torch:false,actual_HIA:false,qualification_granted:false},complete_positive_analysis:positive,complete_positive_raw:completePositiveRaw};
}
