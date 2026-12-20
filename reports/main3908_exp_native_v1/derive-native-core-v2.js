function deriveExpNativeCore(input,U){
"use strict";
const files={},ledgers={},original=input.complete_original_files;
const pin=s=>U.identity(s);
function edit(name,before,after,label,all=false){
 let current=files[name],count=0;
 if(typeof current!=="string"||!before||before===after)throw Error("invalid edit "+name+" "+label);
 while(current.includes(before)){
  const at=current.indexOf(before);
  if(!all&&current.indexOf(before,at+before.length)!==-1)throw Error("ambiguous edit "+label);
  const next=current.slice(0,at)+after+current.slice(at+before.length);
  ledgers[name].edits.push({ordinal:ledgers[name].edits.length,label,at,before,after,before_source:pin(current),after_source:pin(next)});
  current=next;count++;if(!all)break;
 }
 if(!count)throw Error("absent edit "+label);files[name]=current;return count;
}
for(const [name,text]of Object.entries(original)){
 if(typeof text!=="string")throw Error("complete original "+name);
 files[name]=text;ledgers[name]={complete_before:text,original:pin(text),edits:[]};
}
edit("common.py",'SOURCE = dict(bytes=13712857, sha256="75f59c2b1e25f6a59802d71a00292200017e5e38eeea010337cf74fae5740a38")',
'SOURCE = dict(bytes=12837451, sha256="71a61e77af2afcd6bfc3f229b9636fbd73a6ef876e4a92e5f0b6c861d01cc26b")',"new entire Exp source");
edit("common.py","heptatorch.main3908.dptr-inline.complete-native-build-contract.v1","heptatorch.main3908.exp.complete-native-build-contract.v1","separate native contract");
edit("common.py","exact3908 dptr-inline native qualification","exact3908 Exp native qualification","new namespace description");
const common=pin(files["common.py"]);
for(const name of Object.keys(files).filter(x=>x.endsWith(".py")&&x!=="common.py"&&x!=="source_preflight.py")){
 edit(name,"43cdffe1356f72a7f3faeb6422a18dc5ab135a517999f791d157bed1a784e3b8",common.sha256,"whole new common importer pin");
}
const prior=files["source.py"];
const a=prior.indexOf("def composition_binding("),b=prior.indexOf("\n\ndef bind(",a);
if(a<0||b<0)throw Error("complete composition binding boundaries");
edit("source.py",prior.slice(a,b),input.complete_readonly_composition_binding.trimEnd(),"complete original composer through readonly exact-output callbacks");
const replacements={
"source.py":[
 ['plan["complete_import_declarations_checked"] == 6070','plan["complete_import_declarations_checked"] == 6085'],
 ['plan["total_call_sites"] == 43583','plan["total_call_sites"] == 43561'],
 ['plan["source_call_prediction"]["all_calls"] == 43583','plan["source_call_prediction"]["all_calls"] == 43561'],
 ['plan["source_call_prediction"]["external_calls"] == 31671','plan["source_call_prediction"]["external_calls"] == 32729'],
 ['plan["predicted_external_call_sites"] == 31671','plan["predicted_external_call_sites"] == 32729'],
 ['partition["complete_source_call_sites"] == 43583','partition["complete_source_call_sites"] == 43561'],
 ['partition["predicted_external_source_call_sites"] == 31671','partition["predicted_external_source_call_sites"] == 32729'],
 ['heptatorch.main3908.dptr-inline.complete-CPython-preparation.v1','heptatorch.main3908-exp.complete-CPython-preparation.v1'],
 ['PASS_COMPLETE3908_DPTR_INLINE_CPYTHON_SOURCE_AND64_CHECK_ONLY','PASS_COMPLETE3908_EXP_CPYTHON_SOURCE_AND64_CHECK_ONLY'],
 ['prepared["source_all_calls"] == 43583','prepared["source_all_calls"] == 43561'],
 ['prepared["source_external_calls"] == 31671','prepared["source_external_calls"] == 32729'],
 ['len(before["complete_inputs"]) == 294','len(before["complete_inputs"]) == 307'],
 ['all294 complete physical preflight inputs','all307 complete physical preflight inputs'],
 ['PASS_COMPLETE_MAIN3908_DPTR_INLINE_PYTHON_SOURCE_PREFLIGHT_ONLY','PASS_COMPLETE_MAIN3908_EXP_PYTHON_SOURCE_PREFLIGHT_ONLY'],
 ['actual_dptr_inline_composition_executed','actual_exp_repair_composition_executed'],
 ['verified["complete_fixed_inputs"] == 294','verified["complete_fixed_inputs"] == 307'],
 ['verified["source_all_calls"] == 43583','verified["source_all_calls"] == 43561'],
 ['verified["source_external_calls"] == 31671','verified["source_external_calls"] == 32729'],
 ['source_call_sites=43583, predicted_external_source_call_sites=31671','source_call_sites=43561, predicted_external_source_call_sites=32729'],
 ['heptatorch.main3908.dptr-inline.actual-source-admission.v1','heptatorch.main3908.exp.actual-source-admission.v1'],
 ['PASS_MAIN3908_DPTR_INLINE_FROZEN64_SOURCE_ADMISSION_ONLY','PASS_MAIN3908_EXP_FROZEN64_SOURCE_ADMISSION_ONLY']
],
"compose.py":[
 ['PASS_COMPLETE_MAIN3908_DPTR_INLINE_PYTHON_SOURCE_PREFLIGHT_ONLY','PASS_COMPLETE_MAIN3908_EXP_PYTHON_SOURCE_PREFLIGHT_ONLY'],
 ['report["complete_fixed_inputs"] == 294','report["complete_fixed_inputs"] == 307'],
 ['actual_dptr_inline_composition_executed','actual_exp_repair_composition_executed'],
 ['all294 original and candidate source-preflight inputs','all307 original and candidate source-preflight inputs']
],
"cold.py":[
 ['row["actual_ELF_relocation_rows"] == 31671','row["actual_ELF_relocation_rows"] == 32729'],
 ['row["all_source_calls"] == 43583','row["all_source_calls"] == 43561'],
 ['PASS_EXACT_MAIN3908_DPTR_INLINE_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY','PASS_EXACT_MAIN3908_EXP_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY'],
 ['predicted_external_source_calls=31671','predicted_external_source_calls=32729'],
 ['actual_ELF_relocation_rows_per_cold=31671','actual_ELF_relocation_rows_per_cold=32729']
],
"relocations.py":[['EXPECTED_ALL_CALLS = 43583','EXPECTED_ALL_CALLS = 43561'],['EXPECTED_EXTERNAL_CALLS = 31671','EXPECTED_EXTERNAL_CALLS = 32729']],
"run.py":[['DPTR_INLINE','EXP'],['heptatorch.main3908.dptr-inline.actual-native-build-run.v1','heptatorch.main3908.exp.actual-native-build-run.v1']]
};
for(const[name,rows]of Object.entries(replacements))for(const[x,y]of rows)edit(name,x,y,"exact Exp interface: "+x,true);
let receipt=files["source_receipt.py"];
const x=receipt.indexOf('    need(prepared["status"] == "PASS_COMPLETE3908_DPTR_INLINE_CPYTHON_SOURCE_AND64_CHECK_ONLY"');
const y=receipt.indexOf('    need(parent["status"] == "PASS_COMPLETE3908_CPYTHON_SOURCE_AND64_CHECK_ONLY"',x);
if(x<0||y<0)throw Error("complete original saved-report composition block");
edit("source_receipt.py",receipt.slice(x,y),input.complete_saved_source_report_binding,"complete saved Exp source/report/model predicates");
for(const[x,y]of[
 ["heptatorch.main3908.dptr-inline.","heptatorch.main3908.exp."],
 ["MAIN3908_DPTR_INLINE","MAIN3908_EXP"],
 [".github/workflows/hia-main3908-dptr-inline-source-preflight.yml",".github/workflows/hia-main3908-exp-source-preflight.yml"],
 ['len(before["complete_inputs"]) == 294','len(before["complete_inputs"]) == 307'],
 ['result["complete_fixed_inputs"] == 294','result["complete_fixed_inputs"] == 307'],
 ['actual_dptr_inline_composition_executed','actual_exp_repair_composition_executed'],
 ['result["source_all_calls"] == 43583','result["source_all_calls"] == 43561'],
 ['result["source_external_calls"] == 31671','result["source_external_calls"] == 32729'],
 ['partition["complete_source_call_sites"] == 43583','partition["complete_source_call_sites"] == 43561'],
 ['partition["predicted_external_source_call_sites"] == 31671','partition["predicted_external_source_call_sites"] == 32729']
])edit("source_receipt.py",x,y,"exact saved-source interface: "+x,true);
files["source_preflight.py"]=input.complete_exp_source_verifier;
ledgers["source_preflight.py"]={complete_before:input.complete_exp_source_verifier,original:pin(input.complete_exp_source_verifier),original_template_native_verifier:pin(original["source_preflight.py"]),edits:[]};
edit("source_preflight.py",'    return {key: os.environ[key] for key in names}','    return {key: os.environ[key] for key in names if key in os.environ}',"original optional current native context");
edit("source_preflight.py",'official_context=context(), source_publication=os.environ["GITHUB_SHA"],','official_context=context(), source_publication=os.environ.get("GITHUB_SHA"),',"original optional current native publication");
const contextLedger={schema:"heptatorch.main3908.exp.exact-text-derivation.v1",original:ledgers["source_preflight.py"].original,current:pin(files["source_preflight.py"]),edits:ledgers["source_preflight.py"].edits.map(({label,...r})=>r),global_inverse:true,coordinate_inverse:true};
const contextRaw=JSON.stringify(contextLedger,null,2)+"\n";
edit("source-preflight-context-edits.json",original["source-preflight-context-edits.json"],contextRaw,"complete original Exp verifier context ledger");
for(const[name,l]of Object.entries(ledgers)){
 l.complete_after=files[name];l.current=pin(files[name]);let inverse=files[name],literal=files[name];
 for(const r of [...l.edits].reverse()){
  if(inverse.slice(r.at,r.at+r.after.length)!==r.after)throw Error("coordinate inverse "+name);
  inverse=inverse.slice(0,r.at)+r.before+inverse.slice(r.at+r.after.length);
  const at=literal.indexOf(r.after);
  if(at<0)throw Error("literal inverse missing "+name);
  // Some constant substitutions have repeated after strings. The saved coordinate disambiguates the original occurrence.
  if(literal.slice(r.at,r.at+r.after.length)!==r.after)throw Error("literal occurrence binding "+name);
  literal=literal.slice(0,r.at)+r.before+literal.slice(r.at+r.after.length);
 }
 if(inverse!==l.complete_before||literal!==l.complete_before)throw Error("whole inverse "+name);
 l.complete_coordinate_inverse=pin(inverse);l.complete_bound_occurrence_inverse=pin(literal);
}
return {schema:"heptatorch.main3908.exp.native-core-source-derivation.v1",status:"PASS_COMPLETE_NATIVE_CORE_SOURCE_DERIVATION_ONLY",files,ledgers,common:pin(files["common.py"]),native_executed:false,Torch_executed:false,CPython_executed:false,actual_source_receipt_present:false,actual_native_image:null};
}