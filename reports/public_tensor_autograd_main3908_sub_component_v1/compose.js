function composeMain3908SubtractionComponent(input,U) {
"use strict";
const checks=[],edits=[];
function need(v,label){if(!v)throw Error(label);checks.push({label,pass:true});}
function id(s){return U.identity(s);}
function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function edit(raw,file,label,before,after){need(typeof before==="string"&&before.length>0&&before!==after,label+" concrete edit");const at=raw.indexOf(before);need(at>=0&&raw.indexOf(before,at+before.length)<0,label+" unique before");const out=raw.slice(0,at)+after+raw.slice(at+before.length);need(out.slice(at,at+after.length)===after,label+" whole after");edits.push({file,label,offset:at,before,after,before_whole:id(raw),after_whole:id(out)});return out;}
function pretty(value){function out(x,d){if(x===null)return"null";if(typeof x==="number"){if(!Number.isFinite(x))throw Error("finite JSON datum");return Object.is(x,-0)?"-0.0":JSON.stringify(x);}if(typeof x==="string"||typeof x==="boolean")return JSON.stringify(x);if(Array.isArray(x))return x.length?"[\n"+x.map(v=>" ".repeat(d+2)+out(v,d+2)).join(",\n")+"\n"+" ".repeat(d)+"]":"[]";const es=Object.entries(x);return es.length?"{\n"+es.map(([k,v])=>" ".repeat(d+2)+JSON.stringify(k)+": "+out(v,d+2)).join(",\n")+"\n"+" ".repeat(d)+"}":"{}";}return out(value,0)+"\n";}
const pins={
API:{bytes:45658,sha256:"730111b2be199ac33558b12bda41a90356574d8d9bf2e2a25196b8e4ae477038"},
profile:{bytes:13390,sha256:"88249c2215399dbab7a2ea14dd407569150af7e1b31dca1987e6b557276b0c07"},
fixture:{bytes:254813,sha256:"c45ec699d8c005a55c368707d0d9e69810c0b71991aa5cbd23d205eb42806556"},
baseline:{bytes:3451,sha256:"8ab5893f5047ca20de2ec2a6a31833a700813981a23744a77e718ca585db879f"},
additions:{bytes:41784,sha256:"d00d3ade0f991e035aa4d8b1f667dc5720fdcf51566777bf523a36da30aab5da"}};
for(const key of Object.keys(pins))need(same(id(input[key]),pins[key]),"whole fixed "+key);
const parentProfile=JSON.parse(input.profile),profile=JSON.parse(input.profile),oldFixture=JSON.parse(input.fixture),adds=JSON.parse(input.additions);
need(oldFixture.cases.length===48&&adds.cases.length===8,"48 preserved plus eight additions");
need(adds.host_rejections.length===6,"six explicit host-only refusal additions");
need(same(profile.autograd_contract.created_node_operations,[0,1,3,5,7,25,6,54]),"exact parent graph kind population");
need(profile.source_only===true&&profile.full_frontend_qualified===false,"parent SOURCE-only scope");
profile.domain.sub="public2 operation2; same-Owner F32 Tensor operands with native trailing-dimension broadcasting";
profile.autograd_contract.ordinary_operations.push("sub");
profile.autograd_contract.created_node_operations.push(2);
profile.autograd_contract.metadata_dtype_origin=profile.autograd_contract.metadata_dtype_origin.replace("/abs/gradient","/abs/sub/gradient");
need(profile.autograd_contract.metadata_dtype_origin!==parentProfile.autograd_contract.metadata_dtype_origin,"dtype origin names new subtraction route");
profile.subtraction_extension={
schema:"heptatorch.public.tensor-main3908.subtraction-spec.v1",source_only:true,
public_methods:["Tensor.sub","Tensor.__sub__"],request:[2,2],created_graph_kind:2,
operands:"two live Tensor objects in the same Runtime; no Python scalar, alpha, reverse-scalar, or numeric fallback",
forward_dispatch:"binary -> f64binaryad_previous_binary -> f64inplacead_previous_binary -> halfscalar2975_previous_binary -> public_f64_binary -> half_mul_previous_binary -> f64_previous_binary -> scalar_binary -> subf",
backward_dispatch:"partial_apply_node_gradient -> back_binary -> scalar_previous_back_binary -> incoming_gadd_first / incoming_gadd_second",
left_gradient:"unchanged upstream contribution, reduced by original trailing broadcast indices",
right_gradient:"negf sign-bit inversion of upstream contribution, reduced by original trailing broadcast indices",
shape:"native bshape/bindex with ranks zero through four; no host shape or derivative calculation",
dtype:"F32",ranks:[0,1,2,3,4],first_order_only:true,
forward_zero_rule:"subf(a,b) calls addf(a,b xor 0x80000000); native addf determines both-zero and exact-cancellation signs",
initial_gradient_zero_rule:"original incoming_gadd writes the first contribution directly when its presence byte is zero; no forced addition to positive zero",
signed_zero_comparison_unchanged:true,existing_methods_unchanged:true,existing_grad_cache_unchanged:true,
sub_results_not_matmul_operands:true,sub_results_not_new_retain_grad_targets:true,
new_owner_or_session_implementation:false,Python_gradient_math:false,
actual_native_executed:false,actual_reference_executed:false,actual_lifecycle_qualified:false};
const profileRaw=pretty(profile);
edits.push({file:"profile",label:"complete profile beforeimage with explicit subtraction-only fields",offset:0,before:input.profile,after:profileRaw,before_whole:id(input.profile),after_whole:id(profileRaw)});
let api=input.API;
api=edit(api,"API","add Tensor.sub before unchanged mul",
"    def mul(self, other):\n",
"    def sub(self, other):\n        \"\"\"Subtract Tensor operands through the native F32 broadcast operation.\"\"\"\n        return self._live()._sub(self, other)\n\n    def mul(self, other):\n");
api=edit(api,"API","add Tensor.__sub__ before unchanged __mul__",
"    def __mul__(self, other):\n",
"    def __sub__(self, other):\n        if not isinstance(other, Tensor):\n            return NotImplemented\n        return self.sub(other)\n\n    def __mul__(self, other):\n");
api=edit(api,"API","add Runtime._sub before unchanged _mul",
"    def _mul(self, left, right):\n",
"    def _sub(self, left, right):\n        with self._lock:\n            self._check_open()\n            self._drain_locked()\n            self._require_tensor(left)\n            self._require_tensor(right)\n            record, = self._exchange_locked([(2, 2, left._handle, right._handle)])\n            result = self._adopt_locked(record)\n            try:\n                self._metadata_locked(result)\n                return result\n            except BaseException as primary:\n                try:\n                    result.close()\n                except BaseException as cleanup:\n                    primary.add_note(\"sub metadata failure cleanup: \" + type(cleanup).__name__ + \": \" + str(cleanup))\n                raise\n\n    def _mul(self, left, right):\n");
api=edit(api,"API","name subtraction in module scope",
"creation, add, sum, mul, relu, neg, abs, legacy matmul",
"creation, add, sum, mul, relu, neg, abs, sub, legacy matmul");
const oldSpec="_SPEC = "+JSON.stringify(pins.profile)+"\n",newSpec="_SPEC = "+JSON.stringify(id(profileRaw))+"\n";
api=edit(api,"API","bind entire new source-owned profile",oldSpec,newSpec);
function arrayEnd(raw,key){const marker="\n  "+JSON.stringify(key)+": [",at=raw.indexOf(marker);need(at>=0&&raw.indexOf(marker,at+marker.length)<0,"unique top array "+key);const start=at+marker.length-1;let level=0,inString=false,escape=false;for(let i=start;i<raw.length;i++){const ch=raw[i];if(inString){if(escape)escape=false;else if(ch==="\\")escape=true;else if(ch==='"')inString=false;continue;}if(ch==='"'){inString=true;continue;}if(ch==="[")level++;else if(ch==="]"){level--;if(level===0)return i;}}throw Error("unterminated top array "+key);}
function insertAt(raw,file,label,at,before,after){need(raw.slice(at,at+before.length)===before,label+" exact offset");const out=raw.slice(0,at)+after+raw.slice(at+before.length);edits.push({file,label,offset:at,before,after,before_whole:id(raw),after_whole:id(out)});return out;}
function appendArray(raw,key,extra){const end=arrayEnd(raw,key),trail=raw.slice(0,end).match(/\s*$/)[0],at=end-trail.length,old=trail+"]";const block=extra.map(x=>pretty(x).trimEnd().split("\n").map(l=>"    "+l).join("\n")).join(",\n");return insertAt(raw,"fixture","append complete "+key,at,old,",\n"+block+"\n  ]");}
let fixture=appendArray(input.fixture,"cases",adds.cases);
fixture=appendArray(fixture,"host_rejections",adds.host_rejections);
const populated=JSON.parse(fixture);
const oldCounts=counts(oldFixture),newCounts=counts(populated);
need(oldCounts.cases===48&&oldCounts.actions===608&&oldCounts.captures===334&&oldCounts.grad_actions===113,"entire parent48 population");
need(newCounts.cases===56&&newCounts.actions===734,"entire added subtraction population");
const extension={schema:"heptatorch.public.tensor-main3908.subtraction-fixtures.v1",
parent_fixture:pins.fixture,complete_parent_cases:48,additional_cases:8,additional_actions:126,
additional_host_refusals:6,complete_parent_population:oldCounts,complete_population:newCounts,
new_case_names:adds.cases.map(c=>c.name),new_host_refusal_names:adds.host_rejections.map(r=>r.name),
request:[2,2],native_kind:2,operand_domain:"same-Owner Tensor only; native F32 and trailing broadcasting",
original_baseline_eight_unchanged:true,original_six_native_refusals_unchanged:true,
native_shape_refusal_added:{status:2,complete_Owner_rollback_required:true,actual_result:null},
binary32:{complete_new_expected_hex:true,original_negative_zero_tokens_unchanged:true,new_input_negative_zero_tokens_preserved:true,actual_values_normalized:false},
ownership:{same_Runtime_required:true,existing_canonical_public91:true,release_held_gradient_after_clear:true,
sub_result_admitted_as_matmul_operand:false,new_retain_grad_target:false,existing_Session_and_Owner_implementation_unchanged:true},
warning_policy:"unchanged; new None observations are untracked objects, with no new intentional nonleaf tracked warning",
native_executed:false,Torch_executed:false,consumer_integration_complete:false,lifecycle_execution_qualified:false};
const suffix="\n}\n";need(fixture.endsWith(suffix),"whole fixture final object");
const extBlock=pretty(extension).trimEnd().split("\n").map((l,i)=>i?"  "+l:l).join("\n");
fixture=insertAt(fixture,"fixture","append explicit SOURCE-only subtraction extension",fixture.length-suffix.length,suffix,",\n  \"subtraction_extension\": "+extBlock+"\n}\n");
function counts(f){const actions=f.cases.flatMap(c=>c.actions);return{cases:f.cases.length,actions:actions.length,captures:actions.filter(a=>a.expected!==undefined&&a.expected!==null).length+2,
grad_actions:actions.filter(a=>a.op==="grad").length,same_grad_actions:actions.filter(a=>a.op==="same_grad").length,
backward_actions:actions.filter(a=>a.op==="backward").length,native_refusals:actions.filter(a=>a.native_status!==undefined).length,host_refusals:f.host_rejections.length};}
const after={API:api,profile:profileRaw,fixture,baseline:input.baseline};
for(const [file,raw]of Object.entries(after)){let current=raw;for(const e of edits.filter(e=>e.file===file).reverse()){need(same(id(current),e.after_whole),e.label+" reverse whole start");need(current.slice(e.offset,e.offset+e.after.length)===e.after,e.label+" reverse exact after");current=current.slice(0,e.offset)+e.before+current.slice(e.offset+e.after.length);need(same(id(current),e.before_whole),e.label+" reverse whole before");}need(current===input[file],"complete "+file+" inverse");}
const finalObject=JSON.parse(fixture);
need(finalObject.cases.length===56,"complete final fixture parses");
need(same(finalObject.cases.slice(0,48),oldFixture.cases),"all original case values retained");
need(same(finalObject.host_rejections.slice(0,20),oldFixture.host_rejections),"all original host refusals retained");
need((fixture.match(/-0\.0/g)||[]).length===(input.fixture.match(/-0\.0/g)||[]).length+(input.additions.match(/-0\.0/g)||[]).length,"raw negative-zero token population preserved and appended");
return {schema:"heptatorch.public.tensor-main3908.subtraction-component-composition.v1",
status:"PASS_SOURCE_COMPOSITION_ONLY",complete_before:{API:input.API,profile:input.profile,fixture:input.fixture,baseline:input.baseline},
complete_after:after,complete_edits:edits,complete_source_checks:checks,
parent_identities:pins,complete_population:newCounts,baseline_cases:8,
unchanged_execution_scope:{actual_native:false,actual_Torch:false,full_frontend_qualified:false,consumer_integration:false},
complete_parent_source_publication:input.parent_publication??null,
parent_abs_ready:"1bfc389b6d7af97ba5ed083ffd2607b729a2d2c3"};
}