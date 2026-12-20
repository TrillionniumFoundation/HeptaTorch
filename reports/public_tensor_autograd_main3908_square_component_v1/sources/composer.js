function composeMain3908SquareComponent(input,U){
"use strict";
const checks=[],edits=[];
function need(v,label){if(!v)throw Error(label);checks.push({label,pass:true});}
const id=s=>U.identity(s),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function pretty(value){function out(x,d){if(x===null)return"null";if(typeof x==="number"){if(!Number.isFinite(x))throw Error("finite JSON");return Object.is(x,-0)?"-0.0":JSON.stringify(x);}if(typeof x==="string"||typeof x==="boolean")return JSON.stringify(x);if(Array.isArray(x))return x.length?"[\n"+x.map(v=>" ".repeat(d+2)+out(v,d+2)).join(",\n")+"\n"+" ".repeat(d)+"]":"[]";const es=Object.entries(x);return es.length?"{\n"+es.map(([k,v])=>" ".repeat(d+2)+JSON.stringify(k)+": "+out(v,d+2)).join(",\n")+"\n"+" ".repeat(d)+"}":"{}";}return out(value,0)+"\n";}
function edit(raw,file,label,before,after){const at=raw.indexOf(before);need(before.length>0&&before!==after&&at>=0&&raw.indexOf(before,at+before.length)<0,label+" unique complete before");return atEdit(raw,file,label,at,before,after);}
function atEdit(raw,file,label,at,before,after){need(raw.slice(at,at+before.length)===before,label+" exact offset");const out=raw.slice(0,at)+after+raw.slice(at+before.length);edits.push({file,label,offset:at,before,after,before_whole:id(raw),after_whole:id(out)});return out;}
const pins={
API:{bytes:47690,sha256:"b178aec5f88a6ee92dde793c4111300eefaaa5629f6fa3df020e41fb7c3827d4"},
profile:{bytes:18328,sha256:"61951dd28ff4e9466afb0269ff6830cb7184beb9407e7bc067b77ac7069c3dbd"},
fixture:{bytes:341263,sha256:"752400075582396161daad7f2ffedae734fa24fa2d7a3952cf10da079e4a9078"},
baseline:{bytes:3451,sha256:"8ab5893f5047ca20de2ec2a6a31833a700813981a23744a77e718ca585db879f"},
additions:{bytes:28160,sha256:"5e663b72360acd7bcc02ecaba23b9435f949f85dbdafea6db3c582358a1cf0ba"}};
for(const k of Object.keys(pins))need(same(id(input[k]),pins[k]),"complete fixed "+k);
need(input.logical_Div_ready==="b14fc408073ca56b5da9b80cf6c91045bae62d80"&&input.Div_publication===null,"frozen exact Div candidates with publication pending");
const parent=JSON.parse(input.profile),profile=JSON.parse(input.profile),old=JSON.parse(input.fixture),adds=JSON.parse(input.additions);
need(old.cases.length===64&&adds.cases.length===8&&old.host_rejections.length===32&&adds.host_rejections.length===3,"complete prior64 and new8 population");
need(same(profile.autograd_contract.created_node_operations,[0,1,3,5,7,25,6,54,2,4]),"complete original Div graph-kind list");
need(profile.source_only===true&&profile.full_frontend_qualified===false,"original source scope unchanged");
profile.domain.square="public3 operation16; shape-preserving native F32 square";
profile.autograd_contract.ordinary_operations.push("square");
profile.autograd_contract.created_node_operations.push(51);
profile.autograd_contract.metadata_dtype_origin=profile.autograd_contract.metadata_dtype_origin.replace("/div/gradient","/div/square/gradient");
need(profile.autograd_contract.metadata_dtype_origin!==parent.autograd_contract.metadata_dtype_origin,"explicit square metadata provenance");
profile.square_extension={
schema:"heptatorch.public.tensor-main3908.square-spec.v1",source_only:true,
public_methods:["Tensor.square"],runtime_method:"Runtime._square",request:[3,16],created_graph_kind:51,
operands:"one live same-Runtime F32 Tensor; no exponent, out keyword, in-place update, or Python arithmetic fallback",
forward_dispatch:"public3 -> native_parameterized_elu_unary -> unary wrappers -> half_sign_previous_unary -> opt_in_square_f32 -> mulf",
backward_dispatch:"partial_apply_node -> leaky_relu_previous_apply_node -> opt_in_square_f32_backward -> opt_in_square_strided_gradient_word -> opt_in_square_f32_gradient_word -> gadd",
finite_forward:"mulf(input,input)",
finite_backward:"mulf(upstream,mulf(0x40000000,input)); the original ordered two products are unchanged",
shape:"unchanged native shape; original integer_pointwise_layout chooses layout; no new public view or stride operation",
dtype:"F32",ranks:[0,1,2,3,4],first_order_only:true,
saved_input:"record_body kind51 -> saved_create of input; original node_retain and Saved Storage/Version ownership",
release:"unchanged release_backward_saved_body, saved_release, node_release and public41",
forward_zero_rule:"multiplying an input zero by itself produces positive zero; no host normalization",
gradient_zero_rule:"the two original multiplications preserve input/upstream signs; incoming_gadd writes the first contribution verbatim",
nonfinite_source_rule:"valid_f32 checks dtype, not finiteness; the original square forward quiets input NaN, and original gradient code preserves its explicit payload-priority and invalid-product branches",
nonfinite_runtime_or_Torch_equivalence_qualified:false,
existing_methods_unchanged:true,existing_grad_cache_unchanged:true,
square_results_not_matmul_operands:true,square_results_not_new_retain_grad_targets:true,
new_owner_or_session_implementation:false,Python_gradient_math:false,
actual_native_executed:false,actual_reference_executed:false,actual_lifecycle_qualified:false};
const profileRaw=pretty(profile);
edits.push({file:"profile",label:"complete source-owned profile extension",offset:0,before:input.profile,after:profileRaw,before_whole:id(input.profile),after_whole:id(profileRaw)});
let api=input.API;
api=edit(api,"API","add Tensor.square before unchanged abs","    def abs(self):\n",
"    def square(self):\n        \"\"\"Square each value through the native F32 unary operation.\"\"\"\n        return self._live()._square(self)\n\n    def abs(self):\n");
api=edit(api,"API","add Runtime._square before unchanged _abs","    def _abs(self, value):\n",
"    def _square(self, value):\n        with self._lock:\n            self._check_open()\n            self._drain_locked()\n            self._require_tensor(value)\n            record, = self._exchange_locked([(3, 16, value._handle)])\n            result = self._adopt_locked(record)\n            try:\n                self._metadata_locked(result)\n                return result\n            except BaseException as primary:\n                try:\n                    result.close()\n                except BaseException as cleanup:\n                    primary.add_note(\"square metadata failure cleanup: \" + type(cleanup).__name__ + \": \" + str(cleanup))\n                raise\n\n    def _abs(self, value):\n");
api=edit(api,"API","name square in module scope","creation, add, sum, mul, relu, neg, abs, sub, div, legacy matmul","creation, add, sum, mul, relu, neg, abs, sub, div, square, legacy matmul");
api=edit(api,"API","bind complete new profile","_SPEC = "+JSON.stringify(pins.profile)+"\n","_SPEC = "+JSON.stringify(id(profileRaw))+"\n");
function arrayEnd(raw,key){const marker="\n  "+JSON.stringify(key)+": [",at=raw.indexOf(marker);need(at>=0&&raw.indexOf(marker,at+marker.length)<0,"unique top array "+key);let level=0,quoted=false,escape=false;for(let i=at+marker.length-1;i<raw.length;i++){const c=raw[i];if(quoted){if(escape)escape=false;else if(c==="\\")escape=true;else if(c==='"')quoted=false;continue;}if(c==='"'){quoted=true;continue;}if(c==="[")level++;else if(c==="]"&&--level===0)return i;}throw Error("unterminated array "+key);}
function append(raw,key,x){const end=arrayEnd(raw,key),trail=raw.slice(0,end).match(/\s*$/)[0],at=end-trail.length;return atEdit(raw,"fixture","append whole "+key,at,trail+"]",",\n"+x.map(o=>pretty(o).trimEnd().split("\n").map(l=>"    "+l).join("\n")).join(",\n")+"\n  ]");}
let fixture=append(input.fixture,"cases",adds.cases);fixture=append(fixture,"host_rejections",adds.host_rejections);
function counts(f){const a=f.cases.flatMap(c=>c.actions);return{cases:f.cases.length,actions:a.length,captures:a.filter(x=>x.expected!==undefined&&x.expected!==null).length+2,grad_actions:a.filter(x=>x.op==="grad").length,same_grad_actions:a.filter(x=>x.op==="same_grad").length,backward_actions:a.filter(x=>x.op==="backward").length,native_refusals:a.filter(x=>x.native_status!==undefined).length,host_refusals:f.host_rejections.length};}
const oldCounts=counts(old),newCounts=counts(JSON.parse(fixture));
need(same(oldCounts,{cases:64,actions:859,captures:468,grad_actions:163,same_grad_actions:67,backward_actions:74,native_refusals:8,host_refusals:32}),"complete fixed parent population");
need(same(newCounts,{cases:72,actions:945,captures:512,grad_actions:176,same_grad_actions:75,backward_actions:82,native_refusals:8,host_refusals:35}),"complete square population");
const ext={
schema:"heptatorch.public.tensor-main3908.square-fixtures.v1",parent_fixture:pins.fixture,
complete_parent_cases:64,additional_cases:8,additional_actions:86,additional_captures:44,additional_grad_actions:13,additional_host_refusals:3,
complete_parent_population:oldCounts,complete_population:newCounts,
new_case_names:adds.cases.map(c=>c.name),new_host_refusal_names:adds.host_rejections.map(c=>c.name),
request:[3,16],native_kind:51,
original_baseline_eight_unchanged:true,original_eight_native_refusals_unchanged:true,
finite_expected_operation_order:"mulf(upstream,mulf(0x40000000,input))",
binary32:{complete_new_expected_hex:true,original_negative_zero_tokens_unchanged:true,new_input_negative_zero_tokens_preserved:true,actual_values_normalized:false},
ownership:{same_Runtime_required:true,existing_canonical_public91:true,release_held_gradient_after_clear:true,square_result_admitted_as_matmul_operand:false,new_retain_grad_target:false,existing_Session_and_Owner_implementation_unchanged:true},
warning_policy:"unchanged; all new None observations are leaves or untracked objects",
nonfinite_cases_executed:false,nonfinite_source_branches_separately_bound:true,
native_executed:false,Torch_executed:false,consumer_integration_complete:false,lifecycle_execution_qualified:false};
const suffix="\n}\n";need(fixture.endsWith(suffix),"complete fixture object end");const extText=pretty(ext).trimEnd().split("\n").map((l,i)=>i?"  "+l:l).join("\n");
fixture=atEdit(fixture,"fixture","append explicit square fixture provenance",fixture.length-suffix.length,suffix,",\n  \"square_extension\": "+extText+"\n}\n");
const after={API:api,profile:profileRaw,fixture,baseline:input.baseline};
for(const [file,raw]of Object.entries(after)){let c=raw;for(const e of edits.filter(x=>x.file===file).reverse()){need(same(id(c),e.after_whole),e.label+" inverse complete start");need(c.slice(e.offset,e.offset+e.after.length)===e.after,e.label+" inverse exact span");c=c.slice(0,e.offset)+e.before+c.slice(e.offset+e.after.length);need(same(id(c),e.before_whole),e.label+" inverse complete end");}need(c===input[file],"whole "+file+" restored");}
const parsed=JSON.parse(fixture);need(same(parsed.cases.slice(0,64),old.cases),"all64 complete prior cases unchanged");need(same(parsed.host_rejections.slice(0,32),old.host_rejections),"all32 prior host refusals unchanged");need((fixture.match(/-0\.0/g)||[]).length===(input.fixture.match(/-0\.0/g)||[]).length+(input.additions.match(/-0\.0/g)||[]).length,"original and appended negative-zero text preserved");
return{schema:"heptatorch.public.tensor-main3908.square-component-composition.v1",status:"PASS_SOURCE_COMPOSITION_ONLY",
logical_Div_ready:input.logical_Div_ready,Div_publication:null,
complete_before:{API:input.API,profile:input.profile,fixture:input.fixture,baseline:input.baseline},
complete_after:after,complete_edits:edits,complete_source_checks:checks,
parent_identities:pins,complete_population:newCounts,baseline_cases:8,
unchanged_execution_scope:{actual_native:false,actual_Torch:false,full_frontend_qualified:false,consumer_integration:false}};
}