function composeMain3908SqrtComponent(input,U){
"use strict";
const checks=[],edits=[];
function need(v,label){if(!v)throw Error(label);checks.push({label,pass:true});}
const id=s=>U.identity(s),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function pretty(value){function out(x,d){if(x===null)return"null";if(typeof x==="number"){if(!Number.isFinite(x))throw Error("finite JSON");return Object.is(x,-0)?"-0.0":JSON.stringify(x);}if(typeof x==="string"||typeof x==="boolean")return JSON.stringify(x);if(Array.isArray(x))return x.length?"[\n"+x.map(v=>" ".repeat(d+2)+out(v,d+2)).join(",\n")+"\n"+" ".repeat(d)+"]":"[]";const es=Object.entries(x);return es.length?"{\n"+es.map(([k,v])=>" ".repeat(d+2)+JSON.stringify(k)+": "+out(v,d+2)).join(",\n")+"\n"+" ".repeat(d)+"}":"{}";}return out(value,0)+"\n";}
function atEdit(raw,file,label,at,before,after){need(raw.slice(at,at+before.length)===before,label+" exact coordinate");const out=raw.slice(0,at)+after+raw.slice(at+before.length);edits.push({file,label,offset:at,before,after,before_whole:id(raw),after_whole:id(out)});return out;}
function edit(raw,file,label,before,after){const at=raw.indexOf(before);need(before.length>0&&before!==after&&at>=0&&raw.indexOf(before,at+before.length)<0,label+" unique full before");return atEdit(raw,file,label,at,before,after);}
const pins={
 API:{bytes:48499,sha256:"e09705b55fbff22f397d4b3d8d959e4cb8b311e3db8e3d631d1d36d012d13454"},
 profile:{bytes:20728,sha256:"522600b7c01f652cd8f7950e4cc6842bdbf2bd38106154117f0afb02ea3072bc"},
 fixture:{bytes:371425,sha256:"fd1da2c2eb9c349e0896c0384af8d6e64c9df46662c47ed404b001dc3e36c7a6"},
 baseline:{bytes:3451,sha256:"8ab5893f5047ca20de2ec2a6a31833a700813981a23744a77e718ca585db879f"},
 additions:{bytes:29452,sha256:"91ae6e1b5159376a5f665dee47651ac49cca66107ca76298cb8ff9caceeb204b"}};
for(const k of Object.keys(pins))need(same(id(input[k]),pins[k]),"complete fixed "+k);
need(input.Square_publication==="60f9b939a655307a00fe84bac2ac17e4fd583602"&&input.logical_Square_Ready==="c9e98ef1871b97e073ceed090569eb81d6003988","real frozen Square28 parent");
const old=JSON.parse(input.fixture),adds=JSON.parse(input.additions),parentProfile=JSON.parse(input.profile),profile=JSON.parse(input.profile);
need(old.cases.length===72&&old.host_rejections.length===35&&adds.cases.length===8&&adds.host_rejections.length===3,"whole72 parent cases and exact new8");
need(same(profile.autograd_contract.created_node_operations,[0,1,3,5,7,25,6,54,2,4,51]),"original exact graph-kind closure");
need(profile.source_only===true&&profile.full_frontend_qualified===false,"SOURCE parent scope");
profile.domain.sqrt="public3 operation11; shape-preserving native F32 square root";
profile.autograd_contract.ordinary_operations.push("sqrt");
profile.autograd_contract.created_node_operations.push(11);
profile.autograd_contract.metadata_dtype_origin=profile.autograd_contract.metadata_dtype_origin.replace("/square/gradient","/square/sqrt/gradient");
need(profile.autograd_contract.metadata_dtype_origin!==parentProfile.autograd_contract.metadata_dtype_origin,"new closed F32 metadata provenance");
profile.sqrt_extension={
 schema:"heptatorch.public.tensor-main3908.sqrt-spec.v1",source_only:true,
 public_methods:["Tensor.sqrt"],runtime_method:"Runtime._sqrt",request:[3,11],created_graph_kind:11,
 operands:"one live same-Runtime F32 Tensor; no arguments, out keyword, in-place update, host positivity filter, or Python arithmetic fallback",
 forward_dispatch:"public3 -> native_parameterized_elu_unary -> original unary wrappers -> half_sign_previous_unary -> wide_neg_previous_unary -> half_neg_previous_unary -> unary_value -> sqrtf",
 backward_dispatch:"partial_apply_node -> original apply-node wrappers -> partial_apply_node_gradient -> back_unary -> divf(upstream,mulf(0x40000000,outputword)) -> gadd",
 finite_forward:"sqrtf(input) uses the original isqrt64 integer root and packf round-to-nearest-even pipeline",
 finite_backward:"divf(upstream,mulf(0x40000000,output)); output is already rounded by the forward operation and both arithmetic calls keep their original order",
 shape:"unchanged native rank and shape; existing tnew/tget layout; no new public stride or view operation",
 dtype:"F32",ranks:[0,1,2,3,4],first_order_only:true,
 saved_output:"record_body kind11 saves output Storage/Version at descriptor+296; original parent node_retain and Saved references remain unchanged",
 saved_preflight:"mark_graph -> history_preflight_saved -> history_original_partial_check_node -> graph_saved_check -> so_saved_check; released Saved and version errors are not intercepted or normalized",
 release:"unchanged release_backward_saved_body, saved_release, node_release and public41",
 forward_zero_rule:"sqrtf returns the original positive or negative zero word before sign rejection",
 forward_nonfinite_source_rule:"all NaN input words and every negative nonzero input including negative infinity return 0x7fc00000; positive infinity returns itself",
 gradient_zero_rule:"unchanged mulf/divf sign and zero-denominator branches, followed by incoming_gadd first-write word preservation; zero-input backward is not qualified by the new finite fixture",
 source_word_model:"bounded NON_NATIVE arithmetic evidence only, never imported by the public API",
 nonfinite_runtime_or_Torch_equivalence_qualified:false,zero_input_backward_qualified:false,
 existing_methods_unchanged:true,existing_grad_cache_unchanged:true,
 sqrt_results_not_matmul_operands:true,sqrt_results_not_new_retain_grad_targets:true,
 new_owner_or_session_implementation:false,Python_gradient_math:false,
 actual_native_executed:false,actual_reference_executed:false,actual_lifecycle_qualified:false};
const profileRaw=pretty(profile);
edits.push({file:"profile",label:"complete source-owned sqrt profile extension",offset:0,before:input.profile,after:profileRaw,before_whole:id(input.profile),after_whole:id(profileRaw)});
let api=input.API;
api=edit(api,"API","add Tensor.sqrt before unchanged square","    def square(self):\n",
"    def sqrt(self):\n        \"\"\"Compute the square root through the native F32 unary operation.\"\"\"\n        return self._live()._sqrt(self)\n\n    def square(self):\n");
api=edit(api,"API","add Runtime._sqrt before unchanged _square","    def _square(self, value):\n",
"    def _sqrt(self, value):\n        with self._lock:\n            self._check_open()\n            self._drain_locked()\n            self._require_tensor(value)\n            record, = self._exchange_locked([(3, 11, value._handle)])\n            result = self._adopt_locked(record)\n            try:\n                self._metadata_locked(result)\n                return result\n            except BaseException as primary:\n                try:\n                    result.close()\n                except BaseException as cleanup:\n                    primary.add_note(\"sqrt metadata failure cleanup: \" + type(cleanup).__name__ + \": \" + str(cleanup))\n                raise\n\n    def _square(self, value):\n");
api=edit(api,"API","name sqrt in module scope","creation, add, sum, mul, relu, neg, abs, sub, div, square, legacy matmul","creation, add, sum, mul, relu, neg, abs, sub, div, square, sqrt, legacy matmul");
api=edit(api,"API","bind complete sqrt profile","_SPEC = "+JSON.stringify(pins.profile)+"\n","_SPEC = "+JSON.stringify(id(profileRaw))+"\n");
function arrayEnd(raw,key){const marker="\n  "+JSON.stringify(key)+": [",at=raw.indexOf(marker);need(at>=0&&raw.indexOf(marker,at+marker.length)<0,"unique top array "+key);let level=0,quoted=false,escape=false;for(let i=at+marker.length-1;i<raw.length;i++){const c=raw[i];if(quoted){if(escape)escape=false;else if(c==="\\")escape=true;else if(c==='"')quoted=false;continue;}if(c==='"'){quoted=true;continue;}if(c==="[")level++;else if(c==="]"&&--level===0)return i;}throw Error("unterminated "+key);}
function append(raw,key,x){const end=arrayEnd(raw,key),trail=raw.slice(0,end).match(/\s*$/)[0],at=end-trail.length;return atEdit(raw,"fixture","append complete "+key,at,trail+"]",",\n"+x.map(o=>pretty(o).trimEnd().split("\n").map(l=>"    "+l).join("\n")).join(",\n")+"\n  ]");}
let fixture=append(input.fixture,"cases",adds.cases);fixture=append(fixture,"host_rejections",adds.host_rejections);
function counts(f){const a=f.cases.flatMap(c=>c.actions);return{cases:f.cases.length,actions:a.length,captures:a.filter(x=>x.expected!==undefined&&x.expected!==null).length+2,grad_actions:a.filter(x=>x.op==="grad").length,same_grad_actions:a.filter(x=>x.op==="same_grad").length,backward_actions:a.filter(x=>x.op==="backward").length,native_refusals:a.filter(x=>x.native_status!==undefined).length,host_refusals:f.host_rejections.length};}
const parentCounts=counts(old),currentCounts=counts(JSON.parse(fixture));
need(same(parentCounts,{cases:72,actions:945,captures:512,grad_actions:176,same_grad_actions:75,backward_actions:82,native_refusals:8,host_refusals:35}),"complete fixed Square population");
need(same(currentCounts,{cases:80,actions:1036,captures:558,grad_actions:191,same_grad_actions:83,backward_actions:91,native_refusals:8,host_refusals:38}),"complete sqrt population");
const extension={
 schema:"heptatorch.public.tensor-main3908.sqrt-fixtures.v1",parent_fixture:pins.fixture,
 complete_parent_cases:72,additional_cases:8,additional_actions:91,additional_captures:46,additional_grad_actions:15,additional_host_refusals:3,
 complete_parent_population:parentCounts,complete_population:currentCounts,
 new_case_names:adds.cases.map(c=>c.name),new_host_refusal_names:adds.host_rejections.map(c=>c.name),
 request:[3,11],native_kind:11,original_baseline_eight_unchanged:true,original_eight_native_refusals_unchanged:true,
 finite_expected_operation_order:"divf(upstream,mulf(0x40000000,rounded_forward_output))",
 binary32:{complete_new_expected_hex:true,original_negative_zero_tokens_unchanged:true,new_input_negative_zero_tokens_preserved:true,actual_values_normalized:false},
 ownership:{same_Runtime_required:true,existing_canonical_public91:true,release_held_gradient_after_clear:true,sqrt_result_admitted_as_matmul_operand:false,new_retain_grad_target:false,original_Session_and_Owner_unchanged:true,output_Saved_and_Version_checks_unchanged:true},
 warning_policy:"unchanged; new None observations are leaves or untracked objects",
 zero_input_backward_cases:0,nonfinite_cases_executed:false,nonfinite_source_branches_separately_bound:true,
 native_executed:false,Torch_executed:false,consumer_integration_complete:false,lifecycle_execution_qualified:false};
const suffix="\n}\n";need(fixture.endsWith(suffix),"complete fixture end");
const extText=pretty(extension).trimEnd().split("\n").map((l,i)=>i?"  "+l:l).join("\n");
fixture=atEdit(fixture,"fixture","append explicit sqrt fixture provenance",fixture.length-suffix.length,suffix,",\n  \"sqrt_extension\": "+extText+"\n}\n");
const after={API:api,profile:profileRaw,fixture,baseline:input.baseline};
for(const [file,raw]of Object.entries(after)){let c=raw;for(const e of edits.filter(x=>x.file===file).reverse()){need(same(id(c),e.after_whole),e.label+" inverse whole start");need(c.slice(e.offset,e.offset+e.after.length)===e.after,e.label+" inverse full span");c=c.slice(0,e.offset)+e.before+c.slice(e.offset+e.after.length);need(same(id(c),e.before_whole),e.label+" inverse whole end");}need(c===input[file],"whole "+file+" restored");}
const f=JSON.parse(fixture);
need(same(f.cases.slice(0,72),old.cases),"all72 original complete cases unchanged");
need(same(f.host_rejections.slice(0,35),old.host_rejections),"all35 original host refusals unchanged");
need((fixture.match(/-0\.0/g)||[]).length===(input.fixture.match(/-0\.0/g)||[]).length+(input.additions.match(/-0\.0/g)||[]).length,"all original and appended negative-zero literal text retained");
return{schema:"heptatorch.public.tensor-main3908.sqrt-component-composition.v1",status:"PASS_SOURCE_COMPOSITION_ONLY",
 logical_Square_Ready:input.logical_Square_Ready,Square_publication:input.Square_publication,
 complete_before:{API:input.API,profile:input.profile,fixture:input.fixture,baseline:input.baseline},
 complete_after:after,complete_edits:edits,complete_source_checks:checks,parent_identities:pins,
 complete_population:currentCounts,baseline_cases:8,
 unchanged_execution_scope:{actual_native:false,actual_Torch:false,full_frontend_qualified:false,consumer_integration:false}};
}
