function composeMain3908DivisionComponent(input,U) {
"use strict";
const checks=[],edits=[];
function need(v,label){if(!v)throw Error(label);checks.push({label,pass:true});}
function id(s){return U.identity(s);}
function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function edit(raw,file,label,before,after){need(typeof before==="string"&&before.length>0&&before!==after,label+" concrete edit");const at=raw.indexOf(before);need(at>=0&&raw.indexOf(before,at+before.length)<0,label+" unique before");const out=raw.slice(0,at)+after+raw.slice(at+before.length);need(out.slice(at,at+after.length)===after,label+" whole after");edits.push({file,label,offset:at,before,after,before_whole:id(raw),after_whole:id(out)});return out;}
function pretty(value){function out(x,d){if(x===null)return"null";if(typeof x==="number"){if(!Number.isFinite(x))throw Error("finite JSON datum");return Object.is(x,-0)?"-0.0":JSON.stringify(x);}if(typeof x==="string"||typeof x==="boolean")return JSON.stringify(x);if(Array.isArray(x))return x.length?"[\n"+x.map(v=>" ".repeat(d+2)+out(v,d+2)).join(",\n")+"\n"+" ".repeat(d)+"]":"[]";const es=Object.entries(x);return es.length?"{\n"+es.map(([k,v])=>" ".repeat(d+2)+JSON.stringify(k)+": "+out(v,d+2)).join(",\n")+"\n"+" ".repeat(d)+"}":"{}";}return out(value,0)+"\n";}
const pins={"API":{"bytes":46673,"sha256":"9dba29617da3fc6ed3f782af1103eb3cb5e35c14e16ef3562c0cdfa018cfcd42"},"profile":{"bytes":15477,"sha256":"efcef91f665b794df3aa6b1dce50c02c875d76b4f607157766e8907d70799252"},"fixture":{"bytes":298549,"sha256":"0ab021bca3f44cf6dc3dd594cb204dc8e2d7c8826c596aeba9fe5421efc9952b"},"baseline":{"bytes":3451,"sha256":"8ab5893f5047ca20de2ec2a6a31833a700813981a23744a77e718ca585db879f"},"additions":{"bytes":40773,"sha256":"2d3c56fa12b55b12734b324f19b78404bd7a23996ad9ccc384e2a7c768358b0a"}};
for(const key of Object.keys(pins))need(same(id(input[key]),pins[key]),"whole fixed "+key);
need(input.parent_publication==="abbf621eb5a8d0fa10e1902fbfc290340e93a879","actual published complete Sub parent");
const parentProfile=JSON.parse(input.profile),profile=JSON.parse(input.profile),oldFixture=JSON.parse(input.fixture),adds=JSON.parse(input.additions);
need(oldFixture.cases.length===56&&adds.cases.length===8,"56 preserved plus eight additions");
need(adds.host_rejections.length===6,"six explicit host-only refusal additions");
need(same(profile.autograd_contract.created_node_operations,[0,1,3,5,7,25,6,54,2]),"exact complete Sub parent graph kinds");
need(profile.source_only===true&&profile.full_frontend_qualified===false,"parent SOURCE-only scope");
profile.domain.div="public2 operation4; same-Owner F32 Tensor operands with native trailing-dimension broadcasting";
profile.autograd_contract.ordinary_operations.push("div");
profile.autograd_contract.created_node_operations.push(4);
profile.autograd_contract.metadata_dtype_origin=profile.autograd_contract.metadata_dtype_origin.replace("/sub/gradient","/sub/div/gradient");
need(profile.autograd_contract.metadata_dtype_origin!==parentProfile.autograd_contract.metadata_dtype_origin,"dtype origin explicitly adds division");
profile.division_extension={
schema:"heptatorch.public.tensor-main3908.division-spec.v1",source_only:true,
public_methods:["Tensor.div","Tensor.__truediv__"],request:[2,4],created_graph_kind:4,
operands:"two live Tensor objects in the same Runtime; no scalar, rounding_mode, reverse-scalar or Python numeric fallback",
forward_dispatch:"binary -> f64binaryad_previous_binary -> f64inplacead_previous_binary -> halfscalar2975_previous_binary -> public_f64_binary -> half_mul_previous_binary -> f64_previous_binary -> scalar_binary -> divf -> packf / shrjam",
backward_dispatch:"partial_apply_node_gradient -> back_binary -> scalar_previous_back_binary -> incoming_gadd_first / incoming_gadd_second",
left_gradient:"divf(upstream,right), reduced by the original bindex",
right_gradient:"negf(mulf(upstream,divf(divf(left,right),right))), in this exact native operation order, reduced by the original bindex",
shape:"native bshape/bindex, ranks zero through four; no host shape or derivative calculation",
dtype:"F32",ranks:[0,1,2,3,4],first_order_only:true,
saved_input:"kind4 saves left when right requires grad and right when either input requires grad; original Saved Storage/Version and binary_saved_bind parent node references",
release:"original release_backward_saved and dtype_mask_release -> binary_saved_release; public handle release does not replace private Saved ownership",
forward_zero_rule:"divf uses operand sign xor for finite zero, underflow, division by signed zero and infinity branches; zero/zero and infinity/infinity produce canonical 0x7fc00000",
nonfinite_rule:"original valid_f32 does not reject nonfinite words; divf canonicalizes all NaN operands to 0x7fc00000 and emits signed infinity/zero on its explicit branches",
nonfinite_runtime_or_Torch_equivalence_qualified:false,
rounding:"original integer quotient with sticky remainder and packf nearest-even; no host arithmetic in production",
initial_gradient_zero_rule:"original incoming_gadd stores the first contribution verbatim and adds subsequent contributions with addf",
signed_zero_comparison_unchanged:true,existing_methods_unchanged:true,existing_grad_cache_unchanged:true,
div_results_not_matmul_operands:true,div_results_not_new_retain_grad_targets:true,
new_owner_or_session_implementation:false,Python_gradient_math:false,
actual_native_executed:false,actual_reference_executed:false,actual_lifecycle_qualified:false};
const profileRaw=pretty(profile);
edits.push({file:"profile",label:"complete profile beforeimage with explicit division fields",offset:0,before:input.profile,after:profileRaw,before_whole:id(input.profile),after_whole:id(profileRaw)});
let api=input.API;
api=edit(api,"API","add Tensor.div before unchanged mul","    def mul(self, other):\n",
"    def div(self, other):\n        \"\"\"Divide Tensor operands through the native F32 broadcast operation.\"\"\"\n        return self._live()._div(self, other)\n\n    def mul(self, other):\n");
api=edit(api,"API","add Tensor.__truediv__ before unchanged __mul__","    def __mul__(self, other):\n",
"    def __truediv__(self, other):\n        if not isinstance(other, Tensor):\n            return NotImplemented\n        return self.div(other)\n\n    def __mul__(self, other):\n");
api=edit(api,"API","add Runtime._div before unchanged _mul","    def _mul(self, left, right):\n",
"    def _div(self, left, right):\n        with self._lock:\n            self._check_open()\n            self._drain_locked()\n            self._require_tensor(left)\n            self._require_tensor(right)\n            record, = self._exchange_locked([(2, 4, left._handle, right._handle)])\n            result = self._adopt_locked(record)\n            try:\n                self._metadata_locked(result)\n                return result\n            except BaseException as primary:\n                try:\n                    result.close()\n                except BaseException as cleanup:\n                    primary.add_note(\"div metadata failure cleanup: \" + type(cleanup).__name__ + \": \" + str(cleanup))\n                raise\n\n    def _mul(self, left, right):\n");
api=edit(api,"API","name division in module scope","creation, add, sum, mul, relu, neg, abs, sub, legacy matmul","creation, add, sum, mul, relu, neg, abs, sub, div, legacy matmul");
api=edit(api,"API","bind entire new source-owned profile","_SPEC = "+JSON.stringify(pins.profile)+"\n","_SPEC = "+JSON.stringify(id(profileRaw))+"\n");
function arrayEnd(raw,key){const marker="\n  "+JSON.stringify(key)+": [",at=raw.indexOf(marker);need(at>=0&&raw.indexOf(marker,at+marker.length)<0,"unique top array "+key);const start=at+marker.length-1;let level=0,inString=false,escape=false;for(let i=start;i<raw.length;i++){const ch=raw[i];if(inString){if(escape)escape=false;else if(ch==="\\")escape=true;else if(ch==='"')inString=false;continue;}if(ch==='"'){inString=true;continue;}if(ch==="[")level++;else if(ch==="]"){level--;if(level===0)return i;}}throw Error("unterminated top array "+key);}
function insertAt(raw,file,label,at,before,after){need(raw.slice(at,at+before.length)===before,label+" exact offset");const out=raw.slice(0,at)+after+raw.slice(at+before.length);edits.push({file,label,offset:at,before,after,before_whole:id(raw),after_whole:id(out)});return out;}
function appendArray(raw,key,extra){const end=arrayEnd(raw,key),trail=raw.slice(0,end).match(/\s*$/)[0],at=end-trail.length,old=trail+"]";const block=extra.map(x=>pretty(x).trimEnd().split("\n").map(l=>"    "+l).join("\n")).join(",\n");return insertAt(raw,"fixture","append complete "+key,at,old,",\n"+block+"\n  ]");}
let fixture=appendArray(input.fixture,"cases",adds.cases);
fixture=appendArray(fixture,"host_rejections",adds.host_rejections);
const populated=JSON.parse(fixture);
const oldCounts=counts(oldFixture),newCounts=counts(populated);
need(oldCounts.cases===56&&oldCounts.actions===734&&oldCounts.captures===402&&oldCounts.grad_actions===138,"entire parent56 population");
need(newCounts.cases===64&&newCounts.actions===859&&newCounts.captures===468&&newCounts.grad_actions===163,"entire added division population");
const extension={schema:"heptatorch.public.tensor-main3908.division-fixtures.v1",
parent_fixture:pins.fixture,complete_parent_cases:56,additional_cases:8,additional_actions:125,
additional_host_refusals:6,complete_parent_population:oldCounts,complete_population:newCounts,
new_case_names:adds.cases.map(c=>c.name),new_host_refusal_names:adds.host_rejections.map(r=>r.name),
request:[2,4],native_kind:4,operand_domain:"same-Owner Tensor only; native F32 and trailing broadcasting",
original_baseline_eight_unchanged:true,original_seven_native_refusals_unchanged:true,
native_shape_refusal_added:{status:2,complete_Owner_rollback_required:true,actual_result:null},
binary32:{complete_new_expected_hex:true,original_negative_zero_tokens_unchanged:true,new_input_negative_zero_tokens_preserved:true,actual_values_normalized:false},
ownership:{same_Runtime_required:true,existing_canonical_public91:true,release_held_gradient_after_clear:true,
div_result_admitted_as_matmul_operand:false,new_retain_grad_target:false,existing_Session_and_Owner_implementation_unchanged:true},
warning_policy:"unchanged; new None observations are untracked objects, with no new intentional nonleaf tracked warning",
nonfinite_cases_executed:false,nonfinite_source_branches_separately_bound:true,native_executed:false,Torch_executed:false,consumer_integration_complete:false,lifecycle_execution_qualified:false};
const suffix="\n}\n";need(fixture.endsWith(suffix),"whole fixture final object");
const extBlock=pretty(extension).trimEnd().split("\n").map((l,i)=>i?"  "+l:l).join("\n");
fixture=insertAt(fixture,"fixture","append explicit SOURCE-only division extension",fixture.length-suffix.length,suffix,",\n  \"division_extension\": "+extBlock+"\n}\n");
function counts(f){const actions=f.cases.flatMap(c=>c.actions);return{cases:f.cases.length,actions:actions.length,captures:actions.filter(a=>a.expected!==undefined&&a.expected!==null).length+2,
grad_actions:actions.filter(a=>a.op==="grad").length,same_grad_actions:actions.filter(a=>a.op==="same_grad").length,
backward_actions:actions.filter(a=>a.op==="backward").length,native_refusals:actions.filter(a=>a.native_status!==undefined).length,host_refusals:f.host_rejections.length};}
const after={API:api,profile:profileRaw,fixture,baseline:input.baseline};
for(const [file,raw]of Object.entries(after)){let current=raw;for(const e of edits.filter(e=>e.file===file).reverse()){need(same(id(current),e.after_whole),e.label+" reverse whole start");need(current.slice(e.offset,e.offset+e.after.length)===e.after,e.label+" reverse exact after");current=current.slice(0,e.offset)+e.before+current.slice(e.offset+e.after.length);need(same(id(current),e.before_whole),e.label+" reverse whole before");}need(current===input[file],"complete "+file+" inverse");}
const finalObject=JSON.parse(fixture);
need(finalObject.cases.length===64,"complete final fixture parses");
need(same(finalObject.cases.slice(0,56),oldFixture.cases),"all original case values retained");
need(same(finalObject.host_rejections.slice(0,26),oldFixture.host_rejections),"all original host refusals retained");
need((fixture.match(/-0\.0/g)||[]).length===(input.fixture.match(/-0\.0/g)||[]).length+(input.additions.match(/-0\.0/g)||[]).length,"raw negative-zero token population preserved and appended");
return {schema:"heptatorch.public.tensor-main3908.division-component-composition.v1",
status:"PASS_SOURCE_COMPOSITION_ONLY",complete_before:{API:input.API,profile:input.profile,fixture:input.fixture,baseline:input.baseline},
complete_after:after,complete_edits:edits,complete_source_checks:checks,
parent_identities:pins,complete_population:newCounts,baseline_cases:8,
unchanged_execution_scope:{actual_native:false,actual_Torch:false,full_frontend_qualified:false,consumer_integration:false},
complete_parent_source_publication:input.parent_publication??null,
parent_Sub_ready:"43b2b90919b149b6e6feca4e029ef59533c78650"};
}