function reviewMain3908ExpNativeRepair(raws,pins,U,G){
"use strict";
const checks=[];
function need(ok,label){if(!ok)throw Error(label);checks.push({label,pass:true});}
function stable(v){if(v===null||typeof v!=="object")return JSON.stringify(v);if(Array.isArray(v))return"["+v.map(stable).join(",")+"]";return"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+stable(v[k])).join(",")+"}";}
const same=(a,b)=>stable(a)===stable(b);
function check(raw,p,label){need(typeof raw==="string"&&same(U.identity(raw),{bytes:p.bytes,sha256:p.sha256})&&G(raw,U)===p.blob_sha,"whole identity "+label);}
for(const [name,p]of Object.entries(pins.roles))check(raws.roles[name],p,name);
for(const p of pins.modules)check(raws.modules[p.name],p,p.name);
const parse=n=>JSON.parse(raws.roles[n]),plan=parse("original-plan"),draft=parse("draft"),inputMap=parse("module-input-map"),oldControls=parse("original-controls"),controlInput=parse("controls-input"),expectedControls=parse("controls-result"),expectedModule=parse("module-proof"),callers=parse("caller-closure"),component=parse("component-Ready");
need(pins.schema==="heptatorch.main3908.exp-native-repair-review-input.v1"&&pins.actual===false,"fixed source-only review input");
need(component.parent.production_commit==="ee957d172ada79260f503fca8b7ae1f97c4cdc72"&&component.scope.full_frontend_qualified===false&&component.numerical_source_evidence.complete_mathematical_differences.length===3,"original component full qualification HOLD preserved");
need(draft.complete_expf_after===raws.roles["candidate-body"]&&draft.complete_evaluator_after===raws.roles.evaluator&&draft.complete_evaluator_before===raws.roles["original-evaluator"],"entire candidate body and evaluator before/after");
let restored=draft.complete_evaluator_after;
for(const e of draft.complete_evaluator_edits.slice().reverse()){need(restored.slice(e.offset,e.offset+e.after.length)===e.after,"exact evaluator inverse "+e.label);restored=restored.slice(0,e.offset)+e.before+restored.slice(e.offset+e.after.length);}
need(restored===draft.complete_evaluator_before,"whole original bounded source evaluator restored");
const functions=new Map();
function wholeFunction(name,module){
 const raw=raws.modules[module],hits=[...raw.matchAll(new RegExp("^fn "+name+"\\([^\\n]* entry\\([^\\n]*\\)\\n","gm"))];
 need(hits.length===1,"unique complete definition "+name+"/"+module);const start=hits[0].index,end=raw.indexOf("\nend\n",start)+5;need(end>start,"whole end boundary "+name);return raw.slice(start,end);
}
let unsafeConstants=0;
for(const f of draft.complete_original_helpers){
 const module=pins.modules.find(p=>p.name===f.module.name);need(module&&same(module,f.module),"exact helper original module pin "+f.name);
 const body=wholeFunction(f.name,f.module.name);need(body===f.body,"entire original helper bytes "+f.name);need(!functions.has(f.name),"distinct original helper "+f.name);functions.set(f.name,body);
 for(const m of body.matchAll(/\{"value":([0-9]+)\}/g)){const x=BigInt(m[1]);need(x>=0n&&x<=0xffffffffffffffffn,"original exact u64 literal "+f.name+"/"+m.index);if(x>9007199254740991n)unsafeConstants++;}
}
need(functions.size===17,"seventeen unchanged complete native helpers");
for(const [name,body]of functions)for(const call of body.matchAll(/"function":"([^"]+)"/g))need(functions.has(call[1]),"all original helper direct edges closed "+name+"->"+call[1]);
functions.set("expf",draft.complete_expf_after);
for(const c of draft.complete_expf_after.matchAll(/"function":"([^"]+)"/g))need(functions.has(c[1]),"all candidate expf edges closed "+c[1]);
for(const [name,body]of Object.entries(controlInput.original_complete_arithmetic_bodies)){
 const matches=plan.unit_roster.filter(u=>u.complete_defined_function_order.includes(name));need(matches.length===1,"unique original F32 helper module "+name);need(wholeFunction(name,matches[0].name)===body,"whole original F32 helper input "+name);
}
need(Object.keys(controlInput.original_complete_arithmetic_bodies).length===11,"all original eleven F32 arithmetic bodies");
const originalBody=controlInput.original_complete_arithmetic_bodies.expf,change=draft.complete_expf_edit;
need(originalBody===draft.complete_expf_before&&draft.complete_expf_after.slice(0,change.offset)===originalBody.slice(0,change.offset),"entire original mask/NaN/cutoff guard prefix");
need(originalBody===draft.complete_expf_after.slice(0,change.offset)+change.before,"whole expf body inverse");
need(draft.complete_expf_after===originalBody.slice(0,change.offset)+change.after,"whole expf body forward");
const pretty=new Function("return ("+raws.roles.pretty+");")(),A=new Function("return ("+raws.roles.evaluator+");")()(Object.fromEntries(functions)),Original=new Function("return ("+raws.roles["original-evaluator"]+");")()(controlInput.original_complete_arithmetic_bodies),M=new Function("return ("+raws.roles["word-model"]+");")()();
const control=new Function("return ("+raws.roles.controls+");")()(A,Original,M,oldControls),controlRaw=pretty(control);
need(controlRaw===raws.roles["controls-result"],"entire646 controls result byte-equal");
need(control.complete_forward_rows.length===70&&control.complete_conversion_rows.length===65&&control.complete_gradient_rows.length===280&&control.complete_mathematical_misses.length===0,"exact bounded word/representation/gradient population");
need(control.complete_changed_words.length===3&&same(control.complete_changed_words.map(x=>x.input_word),[864026624,1082130432,1115684864]),"exact three original source regression words retained and repaired");
need(control.full_binary32_domain_proved===false&&control.source_double_rounding_risk_eliminated_for_all_inputs===false&&control.scope.actual_reference_equivalence_qualified===false,"all-domain and actual native/reference qualifications remain ungranted");
const moduleInput={complete_original_plan:raws.roles["original-plan"],original_plan_pin:inputMap.original_plan,complete_source_draft:raws.roles.draft,source_draft_pin:inputMap.source_draft,complete_original_module:raws.modules[inputMap.original_module.name],original_module_pin:inputMap.original_module};
const moduleResult=new Function("return ("+raws.roles["module-compose"]+");")()(moduleInput,U,G),moduleRaw=pretty(moduleResult);
need(moduleRaw===raws.roles["module-proof"],"entire286 module construction and inverse result byte-equal");
need(moduleResult.complete_module_after===raws.roles["candidate-module"]&&same(moduleResult.after_identity,{blob_sha:pins.roles["candidate-module"].blob_sha,bytes:pins.roles["candidate-module"].bytes,sha256:pins.roles["candidate-module"].sha256}),"whole candidate module matches source proof");
need(moduleResult.unchanged_original_definitions===64&&moduleResult.unchanged_other_original_units===63&&moduleResult.complete_source_prediction.external_call_sites===32710,"unchanged64 local bodies/63 units and original strict call budget");
const callerUnits=plan.unit_roster.filter(u=>Object.hasOwn(u.imports,"expf")||u.complete_defined_function_order.includes("expf")),observed=[];
let totalSites=0;
for(const unit of callerUnits){
 const raw=raws.modules[unit.name],pin=pins.modules.find(p=>p.name===unit.name);need(typeof raw==="string"&&pin,"all importing or defining expf units provided "+unit.name);
 for(const name of unit.complete_defined_function_order){
  const start=[...raw.matchAll(new RegExp("^fn "+name+"\\([^\\n]* entry\\([^\\n]*\\)\\n","gm"))];need(start.length===1,"whole potential caller "+name);const end=raw.indexOf("\nend\n",start[0].index)+5;need(end>start[0].index,"caller end "+name);const body=raw.slice(start[0].index,end),calls=[...body.matchAll(/call\(([^)]*)\) \{"function":"expf"\}/g)].map(c=>({offset:c.index,source:c[0],args:c[1]}));
  if(calls.length){observed.push({name,module:pin,body,calls});totalSites+=calls.length;}
 }
}
need(callerUnits.length===7&&observed.length===16&&totalSites===17,"complete original seven-unit/sixteen-function/seventeen-site impact population");
need(same(observed,callers.complete_callers)&&callers.complete_call_sites===17,"entire original affected caller bodies and sites match");
need(observed.some(x=>x.name==="unary_value")&&observed.some(x=>x.name==="ranknf32nonleafmath_forward_word")&&observed.some(x=>x.name==="native_half_exp_word"),"public/nonleaf/half effects explicitly retained");
need(moduleResult.ELF_relocations_received===false&&moduleResult.machine_stack_qualified===false&&moduleResult.global_exp_callers_regression_qualified===false,"real native build and all affected regression gates still HOLD");
return{schema:"heptatorch.main3908.exp-native-arithmetic-repair-source-review.v1",status:"PASS_COMPLETE_BOUNDED_SOURCE_REPAIR_REVIEW_ACTUAL_NATIVE_REGRESSIONS_HOLD",complete_checks:checks,complete_original_module_roster:pins.modules,complete_original_helper_names:[...functions.keys()].filter(x=>x!=="expf").sort(),complete_unsafe_u64_literal_count:unsafeConstants,complete_source_closure_functions:functions.size,whole_generated_result_identities:{controls:U.identity(controlRaw),module_composition:U.identity(moduleRaw)},candidate_module:moduleResult.after_identity,candidate_body:pins.roles["candidate-body"],source_prediction:moduleResult.complete_source_prediction,complete_bounded_changed_words:control.complete_changed_words,exact_word_checks:control.complete_checks.length,module_checks:moduleResult.complete_checks.length,affected_callers:observed.map(x=>({name:x.name,module:x.module.name,sites:x.calls.length,body:U.identity(x.body)})),scope:{SOURCE_only:true,exact_u64_interpretation:true,Math_exp_used:false,original_HIA_compiler_invoked:false,native_or_Torch_executed:false,full_binary32_domain_proved:false,actual_reference_equivalence_qualified:false,Owner_lifecycle_qualified:false,ELF_or_machine_stack_qualified:false,performance_claimed:false,production_or_refs_changed:false,full_frontend_qualified:false}};
}