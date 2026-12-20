function derive3908DptrNativeCore(input,U){
"use strict";
const id=x=>U.identity(x),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),ledgers={},out={},assert=(v,m)=>{if(!v)throw Error(m);};
function edit(name,original){let raw=original;const edits=[];return{one(before,after,label){assert(before!==after&&raw.split(before).length===2,"one exact "+name+" "+label);const at=raw.indexOf(before),prior=id(raw);raw=raw.replace(before,after);edits.push({ordinal:edits.length,at,before,after,before_source:prior,after_source:id(raw),label});return this;},all(before,after,label){assert(before!==after,"distinct "+label);let count=0;while(raw.includes(before)){this.oneOccurrence(before,after,label+" "+count++);}assert(count>0,"nonempty "+name+" "+label);return this;},oneOccurrence(before,after,label){const at=raw.indexOf(before),prior=id(raw);assert(at>=0,"found "+label);raw=raw.slice(0,at)+after+raw.slice(at+before.length);edits.push({ordinal:edits.length,at,before,after,before_source:prior,after_source:id(raw),label,coordinate_only:true});return this;},section(start,end,body,label){const at=raw.indexOf(start),to=raw.indexOf(end,at+start.length);assert(at>=0&&to>at,"function boundaries "+name+" "+label);return this.one(raw.slice(at,to),body,label);},done(){let inverse=raw;for(const e of [...edits].reverse()){assert(inverse.slice(e.at,e.at+e.after.length)===e.after,"full coordinate inverse "+name+" "+e.label);inverse=inverse.slice(0,e.at)+e.before+inverse.slice(e.at+e.after.length);}assert(inverse===original,"complete inverse "+name);out[name]=raw;ledgers[name]={complete_before:original,complete_after:raw,original:id(original),current:id(raw),edits,coordinate_inverse:true};return raw;}};}
const src=input.source,ns=input.namespaces,M=input.source_manifest;
assert(src.bytes===13712857&&src.sha256==="75f59c2b1e25f6a59802d71a00292200017e5e38eeea010337cf74fae5740a38","exact candidate source");
const commons=edit("common.py",input.native["common.py"])
.one('SOURCE = dict(bytes=12839315, sha256="b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165")',
     'SOURCE = dict(bytes=13712857, sha256="75f59c2b1e25f6a59802d71a00292200017e5e38eeea010337cf74fae5740a38")',"new whole source")
.one('"heptatorch.main3884.call-forwarders.complete-native-build-contract.v1"','"heptatorch.main3908.dptr-inline.complete-native-build-contract.v1"',"independent contract schema")
.one('"""Complete physical custody for exact3908 call-forwarder native qualification."""','"""Complete physical custody for exact3908 dptr-inline native qualification."""',"scope").done();
const commonHash=id(commons).sha256,oldHash=id(input.native["common.py"]).sha256;
const minor=["archive.py","cold.py","custody.py","linker.py","native_build.py","relocations.py","run.py","stage.py","compose.py","source.py","source_receipt.py"];
for(const name of minor){
 const e=edit(name,input.native[name]);e.all(oldHash,commonHash,"whole local common pin");
 if(["cold.py","relocations.py"].includes(name))e.all("32732","31671","current exact relocation prediction");
 if(["source.py"].includes(name))e.all("32732","31671","current candidate source prediction").all("6081","6070","complete current import declaration population");
 if(["run.py","source.py"].includes(name))e.all("heptatorch.main3908.call-forwarders.","heptatorch.main3908.dptr-inline.","independent schema");
 if(name==="run.py"){e.all("PASS_MAIN3908_FROZEN64_SOURCE_ADMISSION_ONLY","PASS_MAIN3908_DPTR_INLINE_FROZEN64_SOURCE_ADMISSION_ONLY","candidate source status").all("PASS_EXACT_MAIN3908_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY","PASS_EXACT_MAIN3908_DPTR_INLINE_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY","candidate cold status").all("PASS_COMPLETE_MAIN3908_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY","PASS_COMPLETE_MAIN3908_DPTR_INLINE_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY","candidate registry status");}
 if(name==="cold.py"){e.all("PASS_EXACT_MAIN3908_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY","PASS_EXACT_MAIN3908_DPTR_INLINE_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY","candidate cold status").one("parent_original_global_source_prediction_accepted=False,","parent_original_global_source_prediction_accepted=True,\n                  historical3884_original_global_source_prediction_accepted=False,","preserve distinct parent and grandparent predictions");}
 if(name==="compose.py"){
  e.one('"all207 original source-preflight inputs preserved"','"all294 original and candidate source-preflight inputs preserved"',"input extent message");
  e.one('"PASS_COMPLETE_MAIN3908_PYTHON_SOURCE_PREFLIGHT_ONLY"','"PASS_COMPLETE_MAIN3908_DPTR_INLINE_PYTHON_SOURCE_PREFLIGHT_ONLY"',"actual new preflight status");
  e.one('report["complete_fixed_inputs"] == 207','report["complete_fixed_inputs"] == 294',"whole input count");
  e.one('report["actual_forwarder_composition_executed"]','report["actual_dptr_inline_composition_executed"]',"new actual composition");
 }
 if(name==="source.py"){
  const body=input.complete_new_composition_binding;
  e.section("def composition_binding(", "\ndef bind(",body+"\n","complete dptr composition binding");
  e.all("PASS_COMPLETE3908_CPYTHON_SOURCE_AND64_CHECK_ONLY","PASS_COMPLETE3908_DPTR_INLINE_CPYTHON_SOURCE_AND64_CHECK_ONLY","candidate preparation status");
  e.one('"heptatorch.main3884-call-forwarders.complete-CPython-preparation.v1"','"heptatorch.main3908.dptr-inline.complete-CPython-preparation.v1"',"candidate preparation schema");
  e.one('and prepared["parent_original_global_prediction_accepted"] is False','and prepared["parent_original_global_prediction_accepted"] is True',"candidate immediate parent accepted");
  const start='    need(parent_report == prepared["complete_original_parent_report"]';
  const end='    inputs.read(parent_dir / "source/aggregate.hepta", contract["composition_parent"])';
  e.section(start,end,input.complete_new_parent_report_binding,"whole parent3908 and nested3884 preservation");
  e.one('len(prepared["original_parent_inputs"]) == 118','len(prepared["original_parent_inputs"]) == 207',"complete parent input count");
  e.one('"all original parent source inputs"','"all207 original parent and ancestor source inputs"',"parent extent message");
  e.all('"original118-input physical custody and exact finally-restored parent CLI"','"original207-input physical custody and exact finally-restored parent CLI"',"parent custody message");
  e.one('len(before["complete_inputs"]) == 207','len(before["complete_inputs"]) == 294',"current preflight input count");
  e.one('"all207 complete physical preflight inputs before and after actual preparation"','"all294 complete physical preflight inputs before and after actual preparation"',"current custody message");
  e.one('"PASS_COMPLETE_MAIN3908_PYTHON_SOURCE_PREFLIGHT_ONLY"','"PASS_COMPLETE_MAIN3908_DPTR_INLINE_PYTHON_SOURCE_PREFLIGHT_ONLY"',"candidate preflight");
  e.one('verified["complete_fixed_inputs"] == 207','verified["complete_fixed_inputs"] == 294',"verified current input count");
  e.one('verified["actual_forwarder_composition_executed"]','verified["actual_dptr_inline_composition_executed"]',"verified actual inline construction");
  e.one('verified["old_global_prediction_accepted"] is False','verified["old_global_prediction_accepted"] is True',"immediate parent accepted");
  e.one('original_global_prediction_accepted=True, parent_original_global_prediction_accepted=False,','original_global_prediction_accepted=True, parent_original_global_prediction_accepted=True,\n        historical3884_original_global_prediction_accepted=False,',"distinct preserved prediction lineage");
  e.one('parent_original_global_prediction_accepted=False,\n        compiler_executed=False','parent_original_global_prediction_accepted=True,\n        historical3884_original_global_prediction_accepted=False,\n        compiler_executed=False',"admission lineage");
  e.one('"PASS_MAIN3908_FROZEN64_SOURCE_ADMISSION_ONLY"','"PASS_MAIN3908_DPTR_INLINE_FROZEN64_SOURCE_ADMISSION_ONLY"',"current source phase status");
 }
 if(name==="source_receipt.py"){
  e.one('"heptatorch.main3908.fixed-complete-actual-source-preflight-qualification.v1"','"heptatorch.main3908.dptr-inline.fixed-complete-actual-source-preflight-qualification.v1"',"new actual source qualification schema");
  e.all("PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_SOURCE_REPORTS_ONLY","PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_DPTR_INLINE_SOURCE_REPORTS_ONLY","new actual source qualification");
  e.one('".github/workflows/hia-main3884-call-forwarders-source-preflight.yml"','".github/workflows/hia-main3908-dptr-inline-source-preflight.yml"',"exact new source workflow");
  e.all("== 207","== 294","exact294 current inputs");
  e.all("PASS_COMPLETE_MAIN3908_PYTHON_SOURCE_PREFLIGHT_ONLY","PASS_COMPLETE_MAIN3908_DPTR_INLINE_PYTHON_SOURCE_PREFLIGHT_ONLY","new preflight result");
  e.all('["actual_forwarder_composition_executed"]','["actual_dptr_inline_composition_executed"]',"actual inline composition");
  e.one('result["old_global_prediction_accepted"] is False','result["old_global_prediction_accepted"] is True',"original3908 parent was accepted");
  e.all("== 32732","== 31671","current exact external prediction");
  e.section('    need(prepared["status"] == "PASS_COMPLETE3908_CPYTHON_SOURCE_AND64_CHECK_ONLY"', '    fields = ("functions",', input.complete_new_receipt_composition_binding,"entire actual17-report inline and parent lineage");
  e.one('schema="heptatorch.main3908.bound-complete-actual-source-receipt.v1"','schema="heptatorch.main3908.dptr-inline.bound-complete-actual-source-receipt.v1"',"independent bound receipt schema");
  e.one('status="PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_SOURCE_RECEIPT_ONLY"','status="PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_DPTR_INLINE_SOURCE_RECEIPT_ONLY"',"independent bound receipt status");
  e.one('candidate_global_prediction_accepted=True, parent_global_prediction_accepted=False,','candidate_global_prediction_accepted=True, parent_global_prediction_accepted=True,\n                historical3884_global_prediction_accepted=False,',"separate historical refusal");
 }
 e.done();
}
const verified=edit("source_preflight.py",input.current_preflight)
.one('    return {key: os.environ[key] for key in names}','    return {key: os.environ[key] for key in names if key in os.environ}',"original-supervisor optional context only")
.one('official_context=context(), source_publication=os.environ["GITHUB_SHA"],','official_context=context(), source_publication=os.environ.get("GITHUB_SHA"),',"original-supervisor optional publication only").done();
const context=ledgers["source_preflight.py"];
out["source-preflight-context-edits.json"]=JSON.stringify({schema:"heptatorch.main3908.dptr-inline.exact-text-derivation.v1",original:context.original,current:context.current,edits:context.edits.map(({label,coordinate_only,...x})=>x),global_inverse:true,coordinate_inverse:true},null,2)+"\n";
out["native-build-edits.json"]=input.native["native-build-edits.json"];
out["qualified-linker.json"]=input.native["qualified-linker.json"];
assert(input.current_preflight.includes('raise ValueError("main3908 dptr-inline source preflight: " + reason)'),"corrected full verifier source only");
return{schema:"heptatorch.main3908.dptr-inline.native-core-derivation.v1",complete_files:out,complete_derivations:ledgers,source:src,parent:input.parent,original_limits_preserved:true,actual_Python_executed:false,actual_native_executed:false,qualification:"HOLD"};
}