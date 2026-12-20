function composeDivisionSourceGuard(input,U){
"use strict";
let raw=input.complete_Sub_guard;const before=raw,edits=[],checks=[];
const need=(v,l)=>{checks.push({label:l,pass:!!v});if(!v)throw Error(l);};
function one(b,a,label){need(raw.split(b).length===2,"one exact guard edit "+label);const offset=raw.indexOf(b);edits.push({label,offset,before:b,after:a});raw=raw.slice(0,offset)+a+raw.slice(offset+b.length);}
function every(b,a,label){let count=0,pos=0;while((pos=raw.indexOf(b,pos))>=0){edits.push({label:label+" "+count,offset:pos,before:b,after:a});raw=raw.slice(0,pos)+a+raw.slice(pos+b.length);pos+=a.length;count++;}need(count>0,"explicit repeated guard edit "+label);return count;}
every("subtraction","division","name division layer");every("sub-extension.json","div-extension.json","new extension file");every("tensor-sub-main3908","tensor-div-main3908","division extension schema");every("public.sub-","public.div-","division admission schema");every("parent_abs_publication","parent_Sub_publication","whole parent identity field");every("083f40522eb8d0913e22e1f9e035ec594739596e","abbf621eb5a8d0fa10e1902fbfc290340e93a879","fixed complete Sub parent");
every("Abs","Sub","source beforeimage layer");every('"sub"','"div"',"method names");every('"__sub__"','"__truediv__"',"operator name");every('("_sub", 0)','("_div", 0)',"private method lookup");every("sub_output_","div_output_","unchanged lifecycle domain");every('request=[2, 2]','request=[2, 4]',"native request");every("created_graph_kind=2","created_graph_kind=4","native graph kind");every("public2/2, kind2","public2/4, kind4","source label");
one("retained == dict(Tensor=30, Runtime=40, NativeError=1)","retained == dict(Tensor=32, Runtime=41, NativeError=1)","retain all74 original ClassDef.body methods");
one("all seventy-one original ClassDef.body methods","all seventy-four original ClassDef.body methods","honest original class method label");
one("current_class_methods=dict(Tensor=32, Runtime=41, NativeError=1)","current_class_methods=dict(Tensor=34, Runtime=42, NativeError=1)","actual current class method population");
one("current_class_method_count=74","current_class_method_count=77","actual current class method total");
one("original_indented_definitions_including_local_pairs=72","original_indented_definitions_including_local_pairs=75","separate retained original local decoder function");
one("current_indented_definitions_including_local_pairs=75","current_indented_definitions_including_local_pairs=78","separate current local decoder function");
const api=input.complete_current_API;
function method(name,next){const start=api.indexOf("    def "+name+"("),end=api.indexOf("    def "+next+"(",start+1);need(start>=0&&end>start,"complete candidate method "+name);return api.slice(start,end).trim();}
const methodBlockStart='    c.need(tensor[("div", 0)] ==',methodBlockEnd='    expected_method = """';
const a=raw.indexOf(methodBlockStart),b=raw.indexOf(methodBlockEnd,a);need(a>=0&&b>a,"whole two-method expectation block");
one(raw.slice(a,b),'    c.need(tensor[("div", 0)] == '+JSON.stringify(method("div","mul"))+'\n           and tensor[("__truediv__", 0)] == '+JSON.stringify(method("__truediv__","__mul__"))+',\n           "two ordinary Tensor methods preserve Python dispatch and original live boundary")\n',"exact two complete new Tensor methods");
const c=raw.indexOf('    expected_method = """'),d=raw.indexOf('"""\n',c+27);need(c>=0&&d>c,"whole private method expectation");
one(raw.slice(c,d+4),'    expected_method = """'+method("_div","_mul")+'"""\n',"exact entire private Runtime Div method");
const extension=JSON.parse(input.complete_extension),profile=JSON.parse(input.complete_current_profile);
const specStart=raw.indexOf('    expected_spec["domain"]["div"]'),specEnd=raw.indexOf('    c.need(spec == expected_spec',specStart);need(specStart>=0&&specEnd>specStart,"complete source-owned profile delta block");
const profileBlock='    expected_spec["domain"]["div"] = '+JSON.stringify(profile.domain.div)+'\n'+
'    expected_spec["autograd_contract"]["ordinary_operations"].append("div")\n'+
'    expected_spec["autograd_contract"]["created_node_operations"].append(4)\n'+
'    expected_spec["autograd_contract"]["metadata_dtype_origin"] = '+JSON.stringify(profile.autograd_contract.metadata_dtype_origin)+'\n'+
'    expected_extension = c.decode(r\'\'\''+JSON.stringify(profile.division_extension,null,2)+'\'\'\'.encode("ascii"))\n'+
'    expected_spec["division_extension"] = expected_extension\n';
one(raw.slice(specStart,specEnd),profileBlock,"whole exact source profile fields and nonfinite HOLD");
for(const[b,a,label]of [
 ['len(parent_fixture["cases"]) == 48 and len(parent_fixture["host_rejections"]) == 20','len(parent_fixture["cases"]) == 56 and len(parent_fixture["host_rejections"]) == 26',"whole original fixture population"],
 ['fixture["cases"][:48]','fixture["cases"][:56]',"old56 cases"],['fixture["host_rejections"][:20]','fixture["host_rejections"][:26]',"old26 host boundaries"],
 ['len(fixture["cases"]) == 56 and len(fixture["host_rejections"]) == 26','len(fixture["cases"]) == 64 and len(fixture["host_rejections"]) == 32',"whole new fixture population"],
 ['fixture["host_rejections"][20:]','fixture["host_rejections"][26:]',"six exact new hosts"],
 ['all48 original cases','all56 original cases',"original case label"],
 ['dict(cases=56, actions=734, captures=402, host_rejections=26,\n                   native_refusals=7, new_cases=8, new_actions=126, new_captures=68, grad_actions=138)','dict(cases=64, actions=859, captures=468, host_rejections=32,\n                   native_refusals=8, new_cases=8, new_actions=125, new_captures=66, grad_actions=163)',"complete actual source census"],
 ['== [5, 2, 5, 2, 2, 10, 2]','== [5, 2, 5, 2, 2, 10, 2, 2]',"original seven prefix plus Div refusal"],
 ['hia["request"] == [2, 2]','hia["request"] == [2, 4]',"full HIA source command"],
 ['hia["created_kind"] == 2','hia["created_kind"] == 4',"full HIA source kind"]
])one(b,a,label);
every('fixture["cases"][48:]','fixture["cases"][56:]',"new eight case boundary");every('"sub_refusal"','"div_refusal"',"new fixed Div refusal");
every('== 180','== 219',"all complete typed definitions");every('== 34','== 39',"all complete source modules");every('all34','all39',"whole module label");every('all180','all219',"whole body label");every('"subf"','"divf"',"final actual forward kernel");
const reqStart=raw.indexOf('    required = [\n'),reqEnd=raw.indexOf('    admission = dict(',reqStart);need(reqStart>=0&&reqEnd>reqStart,"entire old operation-specific source predicate block");
one(raw.slice(reqStart,reqEnd),input.complete_division_predicates,"all actual Div arithmetic, saved ownership and source selector predicates");
one("original_cases=48, appended_cases=8","original_cases=56, appended_cases=8","admission old and added cases");
one("complete_HIA_bodies=180, complete_module_bindings=34","complete_HIA_bodies=219, complete_module_bindings=39","complete source admission census");
one("Torch_executed=False, numeric_qualified=False,","Torch_executed=False, numeric_qualified=False, nonfinite_runtime_or_Torch_equivalence_qualified=False,","nonfinite actual qualification remains false");
let reverse=raw;for(const e of [...edits].reverse()){need(reverse.slice(e.offset,e.offset+e.after.length)===e.after,"complete guard inverse "+e.label);reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);}need(reverse===before,"entire original Sub guard recovered");
need(raw.includes('request=[2, 4]')&&raw.includes('created_graph_kind=4')&&raw.includes('native_refusals=8')&&raw.includes('complete_HIA_bodies=219'),"final distinct Division source interface");
return {complete_before:before,complete_after:raw,complete_edits:edits,complete_source_checks:checks,complete_before_identity:U.identity(before),complete_after_identity:U.identity(raw),scope:{source_only:true,native_executed:false,Torch_executed:false,CPython_executed:false,original_Sub_guard_unmodified_as_production_here:true}};
}