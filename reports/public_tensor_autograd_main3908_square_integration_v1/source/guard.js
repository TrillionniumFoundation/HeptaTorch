function composeSquareSourceGuard(input,U){
"use strict";
const before=input.complete_Div_guard;let raw=before;const edits=[],checks=[],need=(v,l)=>{checks.push({label:l,pass:!!v});if(!v)throw Error(l);};
function one(b,a,label){need(raw.split(b).length===2,"single whole guard edit "+label);const offset=raw.indexOf(b);edits.push({label,offset,before:b,after:a});raw=raw.slice(0,offset)+a+raw.slice(offset+b.length);}
function every(b,a,label){let at=0,n=0;while((at=raw.indexOf(b,at))>=0){edits.push({label:label+" "+n++,offset:at,before:b,after:a});raw=raw.slice(0,at)+a+raw.slice(at+b.length);at+=a.length;}need(n>0,"known complete naming edit "+label);}
every("division","square","operation layer");every("div-extension.json","square-extension.json","source extension path");every("tensor-div-main3908","tensor-square-main3908","source extension schema");every("public.div-","public.square-","admission schema");every("parent_Sub_publication","parent_Div_publication","real parent field");every("abbf621eb5a8d0fa10e1902fbfc290340e93a879","1352eeebb347f6c07702da5f58e6b6779ceb57b9","real Div27 publication");every("Sub","Div","complete parent labels");
one('public_methods=["div", "__truediv__"], request=[2, 4], created_graph_kind=4,','public_methods=["square"], request=[3, 16], created_graph_kind=51,',"one exact native unary method");
one('first_order_only=True, operands="two same-Runtime Tensor objects",\n               native_broadcast_and_shape_refusal=True,','first_order_only=True, operands="one live same-Runtime Tensor object",\n               native_shape_and_layout=True,',"unchanged native unary geometry domain");
every("div_output_","square_output_","no new lifecycle domain");one("public2/4, kind4","public3/16, kind51","native source label");
one('added = {"Tensor": {("div", 0), ("__truediv__", 0)}, "Runtime": {("_div", 0)},','added = {"Tensor": {("square", 0)}, "Runtime": {("_square", 0)},',"two direct ClassDef methods");
one("retained == dict(Tensor=32, Runtime=41, NativeError=1)","retained == dict(Tensor=34, Runtime=42, NativeError=1)","all77 original actual class methods");
one("all seventy-four original ClassDef.body methods","all seventy-seven original ClassDef.body methods","actual AST count label");
one("current_class_methods=dict(Tensor=34, Runtime=42, NativeError=1)","current_class_methods=dict(Tensor=35, Runtime=43, NativeError=1)","all79 current actual class methods");
one("current_class_method_count=77","current_class_method_count=79","actual class total");
one("original_indented_definitions_including_local_pairs=75","original_indented_definitions_including_local_pairs=78","original nested pairs counted separately");
one("current_indented_definitions_including_local_pairs=78","current_indented_definitions_including_local_pairs=80","current nested pairs counted separately");
const api=input.complete_current_API;
function method(name,next){const a=api.indexOf("    def "+name+"("),b=api.indexOf("    def "+next+"(",a+1);need(a>=0&&b>a,"complete frozen method "+name);return api.slice(a,b).trim();}
const mStart=raw.indexOf('    c.need(tensor[("div", 0)] =='),mEnd=raw.indexOf('    expected_spec = ',mStart);need(mStart>=0&&mEnd>mStart,"whole new method and runtime expectation");
one(raw.slice(mStart,mEnd),'    c.need(tensor[("square", 0)] == '+JSON.stringify(method("square","abs"))+',\n           "one native Square Tensor method and original live boundary")\n'+
'    expected_method = '+JSON.stringify(method("_square","_abs"))+'\n'+
'    c.need(runtime[("_square", 0)] == expected_method,\n           "single native request, same-Owner input, adoption, metadata and honest cleanup")\n',"entire two frozen Square method bodies");
const profile=JSON.parse(input.complete_current_profile),pStart=raw.indexOf('    expected_spec["domain"]["div"]'),pEnd=raw.indexOf('    c.need(spec == expected_spec',pStart);need(pStart>=0&&pEnd>pStart,"whole source-owned profile delta");
one(raw.slice(pStart,pEnd),'    expected_spec["domain"]["square"] = '+JSON.stringify(profile.domain.square)+'\n'+
'    expected_spec["autograd_contract"]["ordinary_operations"].append("square")\n'+
'    expected_spec["autograd_contract"]["created_node_operations"].append(51)\n'+
'    expected_spec["autograd_contract"]["metadata_dtype_origin"] = '+JSON.stringify(profile.autograd_contract.metadata_dtype_origin)+'\n'+
'    expected_extension = c.decode(r\'\'\''+JSON.stringify(profile.square_extension,null,2)+'\'\'\'.encode("ascii"))\n'+
'    expected_spec["square_extension"] = expected_extension\n',"exact whole profile extension and unchanged prior fields");
for(const[b,a,label]of[
['len(parent_fixture["cases"]) == 56 and len(parent_fixture["host_rejections"]) == 26','len(parent_fixture["cases"]) == 64 and len(parent_fixture["host_rejections"]) == 32',"complete Div fixture census"],
['fixture["cases"][:56]','fixture["cases"][:64]',"all64 prefix cases"],
['fixture["host_rejections"][:26]','fixture["host_rejections"][:32]',"all32 prefix host refusals"],
['len(fixture["cases"]) == 64 and len(fixture["host_rejections"]) == 32','len(fixture["cases"]) == 72 and len(fixture["host_rejections"]) == 35',"complete Square population"],
['fixture["host_rejections"][26:]','fixture["host_rejections"][32:]',"three new host boundaries"],
['all56 original cases','all64 original cases',"precise case label"],
['dict(cases=64, actions=859, captures=468, host_rejections=32,\n                   native_refusals=8, new_cases=8, new_actions=125, new_captures=66, grad_actions=163)','dict(cases=72, actions=945, captures=512, host_rejections=35,\n                   native_refusals=8, new_cases=8, new_actions=86, new_captures=44, grad_actions=176)',"all current fixture counts"],
['hia["request"] == [2, 4]','hia["request"] == [3, 16]',"source request"],
['hia["created_kind"] == 4','hia["created_kind"] == 51',"source graph kind"]
])one(b,a,label);
every('fixture["cases"][56:]','fixture["cases"][64:]',"new eight only");
const aStart=raw.indexOf('    c.need(all(action["method"] in'),aEnd=raw.indexOf('    hia = ',aStart);need(aStart>=0&&aEnd>aStart,"whole operation-specific fixture domain");
one(raw.slice(aStart,aEnd),'    square_actions = [action for action in new_actions if action["op"] == "square"]\n'+
'    c.need(len(square_actions) == 10\n               and all(set(action) == {"op", "id", "input", "expected"} for action in square_actions)\n               and not any("native_status" in action for action in new_actions),\n'+
'           "ten explicit method-only native Square requests and no invented new native refusal")\n',"exact new method-only fixture actions");
every("== 219","== 234","all selected bodies");every("== 39","== 38","all selected modules");every("all39","all38","module label");every("all219","all234","body label");
const start=raw.indexOf('    routes = hia["complete_explicit_routes"]'),end=raw.indexOf("    admission = dict(",start);need(start>=0&&end>start,"complete replaced operation-specific source predicates");
one(raw.slice(start,end),input.complete_square_predicates,"complete original unary/Saved/finite/nonfinite source routes");
one("appended_public_methods=2","appended_public_methods=1","one new Tensor method");
one("original_cases=56, appended_cases=8","original_cases=64, appended_cases=8","all64 cases retained");
one("complete_HIA_bodies=219, complete_module_bindings=39","complete_HIA_bodies=234, complete_module_bindings=38","all234 bodies and38 modules");
let reverse=raw;for(const e of [...edits].reverse()){need(reverse.slice(e.offset,e.offset+e.after.length)===e.after,"whole guard inverse "+e.label);reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);}need(reverse===before,"whole original Div guard recovered");
need(raw.includes('retained == dict(Tensor=34, Runtime=42, NativeError=1)')&&raw.includes('current_class_method_count=79')&&raw.includes('sites == 326')===false,"separate Square method gate; original getw stays in its own unchanged gate");
return {complete_before:before,complete_after:raw,complete_edits:edits,complete_source_checks:checks,complete_before_identity:U.identity(before),complete_after_identity:U.identity(raw),scope:{source_only:true,native_executed:false,Torch_executed:false,CPython_executed:false,original_Div_guard_retained_in_its_separate_layer:true}};
}