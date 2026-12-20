function composeSqrtSourceGuard(input,U){
"use strict";
const before=input.complete_Square_guard;let raw=before;const edits=[],checks=[],need=(v,l)=>{checks.push({label:l,pass:!!v});if(!v)throw Error(l);};
function one(b,a,label){need(raw.split(b).length===2,"single complete guard edit "+label);const offset=raw.indexOf(b);edits.push({label,offset,before:b,after:a});raw=raw.slice(0,offset)+a+raw.slice(offset+b.length);}
function every(b,a,label){let at=0,n=0;while((at=raw.indexOf(b,at))>=0){edits.push({label:label+" "+n++,offset:at,before:b,after:a});raw=raw.slice(0,at)+a+raw.slice(at+b.length);at+=a.length;}need(n>0,"complete naming change "+label);}
every("Square","Sqrt","new operation title");every("Div","Square","published parent title");every("square","sqrt","new independent operation layer");
every("1352eeebb347f6c07702da5f58e6b6779ceb57b9","60f9b939a655307a00fe84bac2ac17e4fd583602","actual Square production publication");
one('public_methods=["sqrt"], request=[3, 16], created_graph_kind=51,','public_methods=["sqrt"], request=[3, 11], created_graph_kind=11,',"exact native sqrt opcode and graph kind");
one("public3/16, kind51","public3/11, kind11","explicit native route label");
one("retained == dict(Tensor=34, Runtime=42, NativeError=1)","retained == dict(Tensor=35, Runtime=43, NativeError=1)","all79 original actual class methods");
one("all seventy-seven original ClassDef.body methods","all seventy-nine original ClassDef.body methods","actual AST count label");
one("current_class_methods=dict(Tensor=35, Runtime=43, NativeError=1)","current_class_methods=dict(Tensor=36, Runtime=44, NativeError=1)","all81 current actual class methods");
one("current_class_method_count=79","current_class_method_count=81","current class total");
one("original_indented_definitions_including_local_pairs=78","original_indented_definitions_including_local_pairs=80","original nested pairs separately counted");
one("current_indented_definitions_including_local_pairs=80","current_indented_definitions_including_local_pairs=82","current nested pairs separately counted");
const api=input.complete_current_API;
function method(name,next){const a=api.indexOf("    def "+name+"("),b=api.indexOf("    def "+next+"(",a+1);need(a>=0&&b>a,"complete frozen method "+name);return api.slice(a,b).trim();}
const mStart=raw.indexOf('    c.need(tensor[("sqrt", 0)] =='),mEnd=raw.indexOf('    expected_spec = ',mStart);need(mStart>=0&&mEnd>mStart,"complete exact Sqrt methods boundary");
one(raw.slice(mStart,mEnd),'    c.need(tensor[("sqrt", 0)] == '+JSON.stringify(method("sqrt","square"))+',\n           "one native Sqrt Tensor method and original live boundary")\n'+
'    expected_method = '+JSON.stringify(method("_sqrt","_square"))+'\n'+
'    c.need(runtime[("_sqrt", 0)] == expected_method,\n           "single native request, same-Owner input, adoption, metadata and honest cleanup")\n',"two complete frozen Sqrt method bodies");
const profile=JSON.parse(input.complete_current_profile),pStart=raw.indexOf('    expected_spec["domain"]["sqrt"]'),pEnd=raw.indexOf('    c.need(spec == expected_spec',pStart);need(pStart>=0&&pEnd>pStart,"whole source-owned profile delta");
one(raw.slice(pStart,pEnd),'    expected_spec["domain"]["sqrt"] = '+JSON.stringify(profile.domain.sqrt)+'\n'+
'    expected_spec["autograd_contract"]["ordinary_operations"].append("sqrt")\n'+
'    expected_spec["autograd_contract"]["created_node_operations"].append(11)\n'+
'    expected_spec["autograd_contract"]["metadata_dtype_origin"] = '+JSON.stringify(profile.autograd_contract.metadata_dtype_origin)+'\n'+
'    expected_extension = c.decode(r\'\'\''+JSON.stringify(profile.sqrt_extension,null,2)+'\'\'\'.encode("ascii"))\n'+
'    expected_spec["sqrt_extension"] = expected_extension\n',"exact whole Sqrt profile extension");
for(const[b,a,label]of[
['len(parent_fixture["cases"]) == 64 and len(parent_fixture["host_rejections"]) == 32','len(parent_fixture["cases"]) == 72 and len(parent_fixture["host_rejections"]) == 35',"whole Square fixture census"],
['fixture["cases"][:64]','fixture["cases"][:72]',"all72 original cases"],
['fixture["host_rejections"][:32]','fixture["host_rejections"][:35]',"all35 original host boundaries"],
['len(fixture["cases"]) == 72 and len(fixture["host_rejections"]) == 35','len(fixture["cases"]) == 80 and len(fixture["host_rejections"]) == 38',"complete Sqrt population"],
['fixture["host_rejections"][32:]','fixture["host_rejections"][35:]',"three added host boundaries"],
['all64 original cases','all72 original cases',"precise original population label"],
['dict(cases=72, actions=945, captures=512, host_rejections=35,\n                   native_refusals=8, new_cases=8, new_actions=86, new_captures=44, grad_actions=176)','dict(cases=80, actions=1036, captures=558, host_rejections=38,\n                   native_refusals=8, new_cases=8, new_actions=91, new_captures=46, grad_actions=191)',"all fixture counts"],
['hia["request"] == [3, 16]','hia["request"] == [3, 11]',"original command"],
['hia["created_kind"] == 51','hia["created_kind"] == 11',"original graph kind"],
['len(sqrt_actions) == 10','len(sqrt_actions) == 9',"all nine explicit sqrt action requests"],
['ten explicit method-only native Sqrt requests','nine explicit method-only native Sqrt requests',"exact method-only fixture label"]
])one(b,a,label);
every('fixture["cases"][64:]','fixture["cases"][72:]',"eight new cases only");
every("== 234","== 279","all selected bodies");one('hia["scope"]["whole_source_modules"] == 38','hia["scope"]["whole_source_modules"] == 42',"all42 selected module scope");one('len(origins) == len({row["path"] for row in origins}) == 38','len(origins) == len({row["path"] for row in origins}) == 42',"all42 exact module origins");every("all38","all42","module label");every("all234","all279","body label");
const start=raw.indexOf('    routes = hia["complete_explicit_routes"]'),end=raw.indexOf("    admission = dict(",start);need(start>=0&&end>start,"complete replaced operation-specific source predicates");
one(raw.slice(start,end),input.complete_sqrt_predicates,"exact source forward/backward/Saved/zero and refusal facts");
one("original_cases=64, appended_cases=8","original_cases=72, appended_cases=8","all72 original cases retained");
one("complete_HIA_bodies=234, complete_module_bindings=38","complete_HIA_bodies=279, complete_module_bindings=42","all279 bodies and42 modules");
one("Torch_executed=False, numeric_qualified=False, nonfinite_runtime_or_Torch_equivalence_qualified=False,","Torch_executed=False, numeric_qualified=False, nonfinite_runtime_or_Torch_equivalence_qualified=False,\n        zero_input_backward_qualified=False,","explicit zero-input backward scope");
let reverse=raw;for(const e of [...edits].reverse()){need(reverse.slice(e.offset,e.offset+e.after.length)===e.after,"whole guard inverse "+e.label);reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);}need(reverse===before,"whole original Square guard recovered");
need(raw.includes('retained == dict(Tensor=35, Runtime=43, NativeError=1)')&&raw.includes('current_class_method_count=81')&&!raw.includes("sites == 326"),"Sqrt class gate; unchanged getw remains separate");
return {complete_before:before,complete_after:raw,complete_edits:edits,complete_source_checks:checks,complete_before_identity:U.identity(before),complete_after_identity:U.identity(raw),scope:{source_only:true,native_executed:false,Torch_executed:false,CPython_executed:false,original_Square_guard_retained_in_its_separate_layer:true}};
}