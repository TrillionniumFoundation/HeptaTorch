function reviewMain3908SubtractionIntegration(input, U) {
"use strict";
const N="tools/public_tensor_autograd_main3908_frontend_v1/", T="tests/public_tensor_autograd_main3908_frontend_v1/", R="tests/public_tensor_autograd_main3908_reference_v1/";
const API=N+"package/heptatorch/tensors.py", PROFILE=N+"package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json";
const W=".github/workflows/hia-public-tensor-autograd-main3908-frontend.yml", S=".github/workflows/hia-public-autograd-gradient-warning-source.yml";
const before=input.complete_parent_sources, after=input.complete_current_sources;
const ledger=JSON.parse(input.complete_source_ledger), meta=JSON.parse(input.complete_metadata), component=JSON.parse(input.complete_component);
const checks=[], id=x=>U.identity(x), same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function need(ok,label,detail){if(!ok)throw Error("Sub integration SOURCE: "+label);checks.push(detail===undefined?{label,pass:true}:{label,pass:true,detail});}
function equal(a,b,label){need(same(a,b),label);}
function text(p){need(typeof after[p]==="string","complete current source "+p);return after[p];}
function previous(p){need(typeof before[p]==="string","complete parent source "+p);return before[p];}
function includes(p,fragments){const raw=text(p);for(const value of fragments)need(raw.includes(value),"actual source interface "+p,{complete_fragment:value});}
function wholeFunction(raw,name){
const re=new RegExp("^def "+name+"\\(","m"), m=re.exec(raw);if(!m)throw Error("full Python function absent "+name);
const tail=raw.slice(m.index), next=/\n(?=def |class |if __name__)/.exec(tail);
return next?tail.slice(0,next.index):tail;
}
function policies(raw){const start=raw.indexOf("GRADIENT_ACCESS_SCHEMA ="),end=raw.indexOf("\ndef verify_gradient_access",start);if(start<0||end<=start)throw Error("whole warning policy");return raw.slice(start,end);}
function unchangedFunction(p,name){equal(wholeFunction(previous(p),name),wholeFunction(text(p),name),"complete unchanged Python function "+p+":"+name);}
function setEqual(a,b,label){equal([...a].sort(),[...b].sort(),label);}
const rows=ledger.complete_file_derivations, currentPaths=Object.keys(after), newPaths=[N+"sub-extension.json",T+"sub_source.py"];
need(currentPaths.length===26&&Object.keys(rows).length===24,"complete26 current files and24 exact parent transformations");
setEqual(currentPaths,[...Object.keys(rows),...newPaths],"complete current26 path population");
need(meta.schema==="heptatorch.public.sub-complete-integration-source.v1"&&ledger.source_only===true,"explicit complete SOURCE schemas");
let editCount=0;
for(const [path,row] of Object.entries(rows)){
const old=previous(path), now=text(path);equal(id(old),row.parent_identity,"whole parent identity "+path);equal(id(now),row.current_identity,"whole current identity "+path);
let result=old;
need(Array.isArray(row.complete_edits)&&row.complete_edits.length>0,"nonempty complete edit sequence "+path);
for(const [i,e] of row.complete_edits.entries()){
need(Number.isSafeInteger(e.offset)&&e.offset>=0&&typeof e.before==="string"&&typeof e.after==="string"&&result.slice(e.offset,e.offset+e.before.length)===e.before,"exact forward span "+path+":"+i);
result=result.slice(0,e.offset)+e.after+result.slice(e.offset+e.before.length);editCount++;
}
need(result===now,"entire forward source "+path);result=now;
for(let i=row.complete_edits.length-1;i>=0;i--){const e=row.complete_edits[i];need(result.slice(e.offset,e.offset+e.after.length)===e.after,"exact reverse span "+path+":"+i);result=result.slice(0,e.offset)+e.before+result.slice(e.offset+e.after.length);}
need(result===old&&row.whole_forward_and_inverse===true,"entire inverse source "+path);
}
need(editCount===88,"all88 complete source edits retained");
for(const path of newPaths)need(!Object.prototype.hasOwnProperty.call(before,path),"only explicitly new source "+path);
setEqual(meta.complete_production_roster.map(r=>r.path),currentPaths,"metadata enumerates every current source");
for(const row of meta.complete_production_roster)equal(id(text(row.path)),{bytes:row.bytes,sha256:row.sha256},"complete final roster identity "+row.path);
need(text(API)===component.complete_after.API&&text(PROFILE)===component.complete_after.profile&&text(T+"autograd-fixtures.json")===component.complete_after.fixture,"three immutable independently reviewed component candidates");
need(previous(API)===component.complete_before.API&&previous(PROFILE)===component.complete_before.profile&&previous(T+"autograd-fixtures.json")===component.complete_before.fixture,"whole published Abs component beforeimages");
need(text(R+"fixtures.json")===text(T+"autograd-fixtures.json"),"same complete native and reference fixture, including zero tokens");
need(component.complete_before.baseline===component.complete_after.baseline&&input.complete_baseline===component.complete_before.baseline,"all eight original baseline cases unchanged as full bytes");
const fixture=JSON.parse(text(T+"autograd-fixtures.json")), oldFixture=JSON.parse(previous(T+"autograd-fixtures.json"));
const actions=fixture.cases.flatMap(x=>x.actions), newCases=fixture.cases.slice(48), freshActions=newCases.flatMap(x=>x.actions);
const population={cases:fixture.cases.length,actions:actions.length,captures:actions.filter(a=>a.expected!==undefined&&a.expected!==null).length+2,grad_actions:actions.filter(a=>a.op==="grad").length,same_grad_actions:actions.filter(a=>a.op==="same_grad").length,backward_actions:actions.filter(a=>a.op==="backward").length,native_refusals:actions.filter(a=>"native_status" in a).length,host_refusals:fixture.host_rejections.length};
equal(population,{cases:56,actions:734,captures:402,grad_actions:138,same_grad_actions:54,backward_actions:65,native_refusals:7,host_refusals:26},"entire56-case finite population from complete fixture");
equal(fixture.cases.slice(0,48),oldFixture.cases,"all original48 complete case values");equal(fixture.host_rejections.slice(0,20),oldFixture.host_rejections,"all original20 host boundaries");
equal(actions.filter(a=>"native_status" in a).map(a=>a.native_status),[5,2,5,2,2,10,2],"all original six refusals plus exact Sub shape2 refusal");
need(newCases.length===8&&freshActions.length===126&&freshActions.filter(a=>a.expected!=null).length===68&&freshActions.filter(a=>a.op==="grad").length===25,"complete8 added cases126 actions68 captures25 gradient reads");
need(JSON.parse(input.complete_baseline).cases.length===8,"separate original baseline8 population");
for(const e of component.complete_edits){if(e.file==="fixture")need(typeof e.before==="string"&&typeof e.after==="string","fixture inverse retains raw lexical zero signs");}
need((text(T+"autograd-fixtures.json").match(/-0\.0/g)||[]).length>=(previous(T+"autograd-fixtures.json").match(/-0\.0/g)||[]).length,"negative-zero lexical tokens not normalized");
const extension=JSON.parse(text(N+"sub-extension.json")), profile=JSON.parse(text(PROFILE)), contract=JSON.parse(text(N+"contract.json")), packageContract=JSON.parse(text(N+"package-contract.json")), refContract=JSON.parse(text(R+"source-contract.json"));
need(extension.complete_parent_API===previous(API)&&extension.complete_parent_profile===previous(PROFILE)&&extension.complete_parent_fixture===previous(T+"autograd-fixtures.json"),"complete Sub extension carries exact whole Abs beforeimages");
for(const [key,path] of [["API",API],["profile",PROFILE],["fixture",T+"autograd-fixtures.json"]]){equal(extension["current_"+key+"_identity"],id(text(path)),"extension current whole "+key);equal(extension["parent_"+key+"_identity"],id(previous(path)),"extension parent whole "+key);}
equal(extension.baseline_fixture_identity,id(input.complete_baseline),"whole baseline pin");
need(extension.parent_abs_publication==="083f40522eb8d0913e22e1f9e035ec594739596e","real published Abs parent");
equal(extension.domain.request,[2,2],"real native subtraction request");
need(extension.domain.created_graph_kind===2&&!extension.domain.Python_numerical_or_gradient_fallback&&!extension.domain.sub_output_becomes_matmul_operand&&!extension.domain.sub_output_becomes_retain_grad_target,"canonical kind2 and no added selected-gradient eligibility");
for(const key of ["native_executed","Torch_executed","CPython_executed","numeric_qualified","full_frontend_qualified"])need(extension[key]===false,"extension explicitly pending "+key);

for(const [p,names] of [
[R+"reference.py",["binary","expected_binary","verify_gradient_access","observed_gradient","full_tensor"]],
[R+"read.py",["binary","expected_binary","verify_gradient_access","read_gradient_access","observation"]],
[T+"neg_source.py",["transform","methods","signature","expected_words"]],
[T+"source_lineage.py",["transform","methods","historical_interfaces","getw_definition","verify_getw_providers","bind_getw_providers"]]
])for(const name of names)unchangedFunction(p,name);
for(const p of [R+"reference.py",R+"read.py"])equal(policies(previous(p)),policies(text(p)),"entire original warning policy "+p);
equal(id(input.complete_warning_controls),{bytes:14030,sha256:"a79a4bb4795db8023298ac47e2b95aceef9644002e471722c4cc740215fc4748"},"unchanged14030-byte warning controls");
need(!text(R+"reference.py").includes('warnings.simplefilter("ignore"')&&!text(R+"reference.py").includes("warnings.filterwarnings("),"no introduced blanket warning suppression");
for(const path of [T+"observe.py",R+"reference.py"]){
includes(path,['elif op == "sub":','action["method"] in ("operator", "method")','objects[action["left"]] - objects[action["right"]]','objects[action["left"]].sub(objects[action["right"]])','elif op == "sub_refusal":']);
need(text(path).indexOf('elif op == "sub":')<text(path).indexOf('elif op == "mul":'),"new ordinary branch without replacing original mul "+path);
}
includes(T+"observe.py",[
'action["native_status"] == 2 and action["complete_Owner_rollback"] is True',
'before = runtime._session.owner()','before_path.write_bytes(before["bytes"])',
'error.status == 2 and error.opcodes == (2,)','after = runtime._session.owner()',
'after_path.write_bytes(after["bytes"])','c.need(before == after, "whole committed Owner is unchanged by the shape refusal")',
'host_refusal("non_tensor_sub", lambda: x.sub([1]), TypeError, (runtime,))',
'host_refusal("non_tensor_sub_operator", lambda: x - [1], TypeError, (runtime,))',
'host_refusal("closed_sub_left", lambda: seed.sub(x), RuntimeError, (runtime,))',
'host_refusal("closed_sub_right", lambda: x.sub(seed), RuntimeError, (runtime,))',
'host_refusal("cross_Owner_sub", lambda: x.sub(foreign), ValueError, (runtime, other))',
'host_refusal("closed_sub_operator", lambda: seed - x, RuntimeError, (runtime,))']);
includes(T+"readback.py",[
'words[1] in (1, 2, 3)','(opcode == 2 and words[1] in (2, 3) and status == 2)',
'cursor.take((2, 2, roles[action["left"]], roles[action["right"]]), label)',
'cursor.take((2, 2, roles[action["left"]], roles[action["right"]]), label, status=2)',
'first == event["Owner_before"]["complete_file"]','second == event["Owner_after"]["complete_file"]',
'descriptor == event["Owner_after"]["descriptor"]','descriptor["length"] == len(before) and descriptor["live"] == 1',
'event["complete_Owner_equal"] is True','len(host) == 26','for row in host[20:24]:',
'host[24]["native_frames_before"] == host[24]["native_frames_after"] == [primary.at, secondary.at]',
'host[25]["native_frames_before"] == host[25]["native_frames_after"] == [primary.at]',
'len(expected_raw_captures) == 402','actual_native_refusals=7',
'actual_complete_math_cases=112, actual_fixture_actions=1468','actual_native_refusals=14, actual_public_observations=804']);
includes(R+"reference.py",[
'before = leaf_bindings(objects)','after = leaf_bindings(objects)',
'C.need(type(error).__name__ == "RuntimeError", "original Torch shape refusal class")',
'C.need(before == after, "shape refusal preserves every complete reference leaf binding")',
'len(report["cases"]) == 56','sum(len(row["actions"]) for row in report["cases"]) == 734',
'len(report["captures"]) == 402 and len(exceptions) == 7',
'complete_cases=56, complete_actions=734, complete_captures=402']);
includes(R+"read.py",[
'elif action["op"] == "sub_refusal":','error["type"] == action["torch_exception"] == "RuntimeError"',
'event["complete_leaf_bindings_before"] == event["complete_leaf_bindings_after"]',
'len(fixture["cases"]) == 56','report["complete_captures"] == 402',
'report["complete_cases"] == 56 and report["complete_actions"] == 734','len(exceptions) == 7']);
includes(T+"qualify.py",[
'current["actual_complete_math_cases"] == 112 and current["actual_fixture_actions"] == 1468',
'current["actual_public_observations"] == 804 and current["actual_native_refusals"] == 14',
'len(refs) == 402','len(captures) == 402 and received["actual_native_refusals"] == 7',
'actual_native_observations=804, actual_reference_observations=402',
'original_baseline_cases=16, autograd_cases=112']);
for(const path of [R+"reference.py",R+"read.py",R+"run.py"])need(text(path).includes(id(text(R+"common.py")).sha256),"whole reference common import pin "+path);
includes(R+"common.py",['contract["fixture"]["sha256"] == "'+id(text(R+"fixtures.json")).sha256+'"','contract["fixture"]["bytes"] == 298549']);
includes(T+"check.py",[
'len(autograd["cases"]) == 56','sum(len(row["actions"]) for row in autograd["cases"]) == 734',
'len(autograd["host_rejections"]) == 26','if "native_status" in action] == [5, 2, 5, 2, 2, 10, 2]',
'subtraction = sub_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard)',
'absolute=absolute, subtraction=subtraction','negation=negation, absolute=absolute, subtraction=subtraction',
'complete_subtraction_source_admission=subtraction["admission"]']);
for(const path of [T+"check.py",T+"getw_source_controls.py"]){
const s=text(path);
need(s.indexOf("subtraction = sub_guard.bind(")<s.indexOf("absolute = abs_guard.bind(")&&s.indexOf("absolute = abs_guard.bind(")<s.indexOf("negation = neg_guard.bind("),"explicit source proof ordering Sub -> Abs -> Neg "+path);
includes(path,['"tests/public_tensor_autograd_main3908_frontend_v1/sub_source.py"','subtraction=subtraction']);
}
includes(T+"getw_source_controls.py",["325","subtraction=subtraction),"]);
for(const p of [T+"abs_source.py",T+"neg_source.py",T+"source_lineage.py"]){
includes(p,[
'subtraction["schema"] == "heptatorch.public.sub-verified-beforeimages.v1"',
'subtraction["source_extension_identity"] == contract["subtraction_extension"]["source_extension"]',
'subtraction["parent_API_identity"]','subtraction["parent_profile_identity"]',
'subtraction["complete_parent_API"].encode("ascii", "strict")',
'subtraction["complete_parent_profile"].encode("ascii", "strict")']);
}
for(const p of [T+"abs_source.py",T+"neg_source.py"]){
includes(p,[
'subtraction["current_profile_identity"]','subtraction["current_fixture_identity"]',
'subtraction["complete_parent_fixture"]','subtraction["parent_fixture_identity"]']);
}
includes(T+"source_lineage.py",[
'sites == 326','getw = bind_getw_providers(',
'complete_parent_source_derivations','len(parent["complete_file_derivations"]) == 21',
'current_api = subtraction["complete_parent_API"].encode("ascii", "strict")']);
const sub=text(T+"sub_source.py");
includes(T+"sub_source.py",[
'def bind(c, root, native, package, contract, abi, api, spec, modules, inputs, previous):',
'previous.transform(c, parent_api, current_api, extension["complete_API_edits"])',
'previous.transform(c, parent_profile, current_profile.decode("ascii"),',
'retained == dict(Tensor=30, Runtime=40, NativeError=2)',
'previous.transform(c, parent_fixture_raw.decode("ascii"), fixture_raw.decode("ascii", "strict"),',
'len(fixture["cases"]) == 56 and len(fixture["host_rejections"]) == 26',
'grad_actions=138','plan["predicted_external_call_sites"] < 32768',
'len(plan["unit_roster"]) == len(plan["unit_storage_receipts"]) == 64',
'len(origins) == len({row["path"] for row in origins}) == 34',
'len(bodies) == len(rows) == 180','row["callees"] == sorted(set(old["callees"]))',
'whole[row["offset"]:row["offset"] + len(body)] == body',
'previous.signature(c, row["name"], row["body"]) == row["ABI"]',
'("node_release", "gradient_gc_enqueue")',
'complete_transitive_closure_reproved=False','new_matmul_or_retain_grad_qualification=False']);
need(!sub.includes('("node_release", "graph_parent_at")'),"correct direct Owner release edge, old source draft preserved separately");

const oldContract=JSON.parse(previous(N+"contract.json")), oldPackage=JSON.parse(previous(N+"package-contract.json")), oldRef=JSON.parse(previous(R+"source-contract.json"));
for(const key of Object.keys(oldContract)){
if(!["production_files","installed_package","planned_finite_application","autograd_fixture","reference_contract","source_derivations","planned_reference","canonical_publication_scope","negation_extension","local_gradient_warning_observation","absolute_value_extension"].includes(key))equal(contract[key],oldContract[key],"complete unchanged main contract field "+key);
}
setEqual(Object.keys(contract),[...Object.keys(oldContract),"subtraction_extension"],"only explicit new main contract extension");
setEqual(Object.keys(contract.production_files),[...Object.keys(oldContract.production_files),...newPaths],"complete old source inventory plus exact two sources");
for(const [path,pin] of Object.entries(contract.production_files)){
equal(pin,Object.prototype.hasOwnProperty.call(after,path)?id(text(path)):oldContract.production_files[path],"complete main production pin "+path);
}
for(const key of Object.keys(oldPackage)){
if(!["installed_package","planned_captures_per_image","application_gate_status","planned_total_cases","planned_total_actions","absolute_value_extension"].includes(key))equal(packageContract[key],oldPackage[key],"complete unchanged package contract field "+key);
}
setEqual(Object.keys(packageContract),[...Object.keys(oldPackage),"subtraction_extension"],"only explicit new package extension");
setEqual(Object.keys(contract.installed_package),Object.keys(oldContract.installed_package),"all original11 installed paths");
need(Object.keys(contract.installed_package).length===11&&packageContract.installed_files===11,"same11 installed files");
for(const [path,pin] of Object.entries(contract.installed_package)){
const source=N+"package/"+path;
equal(pin,source in after?id(text(source)):oldContract.installed_package[path],"installed whole source "+path);
equal(packageContract.installed_package[path],pin,"same package/main installed pin "+path);
}
equal(profile.helper_sources,JSON.parse(previous(PROFILE)).helper_sources,"all nine installed helper sources and original runtime interfaces");
need(Object.keys(profile.helper_sources).length===9,"exact9 helper sources");
for(const key of Object.keys(oldRef)){
if(!["fixture","complete_reference_files","finite_population","absolute_value_extension"].includes(key))equal(refContract[key],oldRef[key],"complete unchanged fixed reference contract field "+key);
}
setEqual(Object.keys(refContract),[...Object.keys(oldRef),"subtraction_extension"],"only explicit new reference extension");
setEqual(Object.keys(refContract.complete_reference_files),Object.keys(oldRef.complete_reference_files),"same6 complete reference files");
for(const [path,pin] of Object.entries(refContract.complete_reference_files))equal(pin,path in after?id(text(path)):oldRef.complete_reference_files[path],"all reference current source pins "+path);
equal(refContract.fixture,id(text(R+"fixtures.json")),"whole reference fixture identity");
equal(refContract.finite_population,{cases:56,actions:734,captures:402,semantic_refusals:7,native_host_only_boundaries:26},"reference exact full finite population");
equal(contract.autograd_fixture,refContract.fixture,"same whole fixture all contracts");equal(contract.reference_contract,id(text(R+"source-contract.json")),"main-to-reference whole contract pin");
equal(contract.source_derivations,id(text(N+"source-derivations.json")),"entire current lineage identity");
equal(contract.planned_reference.reference_contract,id(text(R+"source-contract.json")),"planned reference exact contract");
equal(contract.local_gradient_warning_observation.reference_contract,id(text(R+"source-contract.json")),"local warning exact new reference contract");
const oldLocal={...oldContract.local_gradient_warning_observation}, newLocal={...contract.local_gradient_warning_observation};
delete oldLocal.reference_contract;delete newLocal.reference_contract;equal(newLocal,oldLocal,"all warning policy metadata except necessary whole contract pin");
for(const [now,old,label] of [[contract,oldContract,"main"],[packageContract,oldPackage,"package"],[refContract,oldRef,"reference"]]){
const e=now.subtraction_extension;equal(e.source_extension,id(text(N+"sub-extension.json")),label+" exact source extension");equal(e.source_checker,id(text(T+"sub_source.py")),label+" exact checker");need(e.source_only&&e.parent_abs_publication==="083f40522eb8d0913e22e1f9e035ec594739596e"&&e.complete_original48_cases_preserved&&e.complete_original8_baseline_preserved&&!e.numeric_qualified&&!e.native_executed&&!e.Torch_executed&&!e.CPython_executed,label+" planned source domain");
for(const [field,path] of [["absolute_value_extension",T+"abs_source.py"],["negation_extension",T+"neg_source.py"]]){
if(!old[field]?.source_checker)continue;
const a={...now[field]},b={...old[field]};
equal(a.source_checker,id(text(path)),label+" updated exact layered checker "+field);equal(a.subtraction_parent_source_checker,b.source_checker,label+" full earlier checker identity retained "+field);need(a.subtraction_beforeimage_adapter===true,label+" explicit checker projection "+field);
delete a.subtraction_parent_source_checker;delete a.subtraction_beforeimage_adapter;a.source_checker=b.source_checker;equal(a,b,label+" every earlier extension field retained "+field);
}
}
const planned=contract.planned_finite_application, oldPlanned=oldContract.planned_finite_application;
const expectedPlan={...oldPlanned,autograd_cases_per_side:56,fixture_actions_per_side:734,public_captures_per_side:402,native_validation_refusals_per_side:[5,2,5,2,2,10,2],host_only_rejections_per_side:26,appended_cases_per_side:40,source_scope:oldPlanned.source_scope.replace("creation/add/sum","creation/add/sub/sum"),additional_sub_shape_Owner_rollback_required:true};
equal(planned,expectedPlan,"complete planned native obligations, original Owner/resource and case scope");
const expectedRef={...oldContract.planned_reference,complete_cases:56,complete_actions:734,complete_captures:402,actual_exception_classes:Array(7).fill("RuntimeError"),reference_contract:id(text(R+"source-contract.json"))};
equal(contract.planned_reference,expectedRef,"whole planned same-wheel original reference obligations");
equal(contract.canonical_publication_scope,{...oldContract.canonical_publication_scope,created_node_operations:[...oldContract.canonical_publication_scope.created_node_operations,2]},"only kind2 added to canonical node list, original selected domain unchanged");
const oldLineage=JSON.parse(previous(N+"source-derivations.json")), lineage=JSON.parse(text(N+"source-derivations.json"));
need(lineage.complete_parent_source_derivations===oldLineage.complete_parent_source_derivations,"entire earliest historical source-derivations text unchanged");
equal(lineage.parent_source_derivations_identity,oldLineage.parent_source_derivations_identity,"entire historical text identity");
const oldRebindings=oldLineage.current3908_integration.complete_file_rebindings, rebindings=lineage.current3908_integration.complete_file_rebindings;
setEqual(Object.keys(rebindings),Object.keys(oldRebindings),"all21 historical derivation paths retained");need(Object.keys(rebindings).length===21,"exact21 full original derivations");
let changedRows=0;
for(const [path,row] of Object.entries(rebindings)){
const old=oldRebindings[path];need(row.path===old.path&&row.complete_parent===old.complete_parent,"whole historical parent body "+path);equal(row.parent_identity,old.parent_identity,"whole historical parent identity "+path);
equal(row.complete_edits.slice(0,old.complete_edits.length),old.complete_edits,"every previous source transformation retained "+path);
need(row.complete_current===(after[row.path]??old.complete_current),"entire current lineage row matches production "+path);
equal(row.current_identity,id(row.complete_current),"entire current lineage row identity "+path);
let value=row.complete_parent;
for(const edit of row.complete_edits){need(Number.isSafeInteger(edit.offset)&&value.slice(edit.offset,edit.offset+edit.before.length)===edit.before,"exact composed historical forward coordinate "+path);value=value.slice(0,edit.offset)+edit.after+value.slice(edit.offset+edit.before.length);}
need(value===row.complete_current,"entire composed historical forward "+path);
for(let i=row.complete_edits.length-1;i>=0;i--){const e=row.complete_edits[i];need(value.slice(e.offset,e.offset+e.after.length)===e.after,"exact composed historical inverse coordinate "+path);value=value.slice(0,e.offset)+e.before+value.slice(e.offset+e.after.length);}
need(value===row.complete_parent,"entire composed historical inverse "+path);
if(row.complete_current!==old.complete_current)changedRows++;
}
need(changedRows===12,"exact12 changed historical current rows");
for(const key of Object.keys(oldLineage.current3908_integration))if(key!=="complete_file_rebindings")equal(lineage.current3908_integration[key],oldLineage.current3908_integration[key],"whole current3908 provenance retained "+key);
equal(lineage.local_gradient_warning_observation,oldLineage.local_gradient_warning_observation,"historical warning repair and exact original failure retained");
need(lineage.subtraction_extension.actual_native_or_Torch_execution===false||lineage.subtraction_extension.native_executed===false,"new lineage not actual numerical qualification");

const cut=extension.complete_current_HIA_source, plan=JSON.parse(input.complete_source_plan), oldABI=JSON.parse(input.complete_current_ABI);
equal(cut.source,contract.source,"native current source unchanged");equal(cut.native_image,contract.native,"native current image unchanged");equal(cut.Owner,contract.Owner,"original whole Owner identity unchanged");
equal(cut.original_fixed_plan,id(input.complete_source_plan),"entire original64 source plan");equal(cut.original_current_ABI,id(input.complete_current_ABI),"entire current221 ABI input");
need(plan.units_planned===64&&plan.unit_roster.length===64&&plan.unit_storage_receipts.length===64&&plan.total_call_sites===43583&&plan.predicted_external_call_sites===32732&&plan.predicted_external_call_sites<32768,"unchanged original object/call limits and actual source plan");
equal(cut.original_builder_limits,plan.unchanged_original_builder_limits,"complete original builder budgets");equal(cut.original_packing_limits,plan.unchanged_original_packing_limits,"complete original packing budgets");
need(cut.complete_module_origins.length===34&&cut.complete_selected_functions.length===180&&!cut.scope.whole_transitive_closure_claimed,"complete declared34 module180-body cut, explicit limited closure");
const oldBodies=new Map(oldABI.complete_selected_functions.map(r=>[r.name,r]));
for(const origin of cut.complete_module_origins){
const row=plan.unit_roster[origin.ordinal], storage=plan.unit_storage_receipts[origin.ordinal];
need(row&&storage&&row.path===origin.path&&storage.path===origin.path&&row.name===origin.name&&storage.name===origin.name&&storage.blob_sha===origin.blob_sha&&storage.ordinal===origin.ordinal,"real original plan/module locator "+origin.path);
equal(row.source,{bytes:origin.bytes,sha256:origin.sha256},"original full module source pin "+origin.path);
equal({bytes:storage.bytes,sha256:storage.sha256},row.source,"whole storage identity "+origin.path);
}
for(const row of cut.complete_selected_functions){
equal(id(row.body),{bytes:row.bytes,sha256:row.sha256},"complete fixed HIA body identity "+row.name);
const old=oldBodies.get(row.name);
if(old){for(const key of ["name","module","offset","body","bytes","sha256","ABI"])equal(row[key],old[key],"whole existing221 body/interface "+row.name+":"+key);setEqual(row.callees,new Set(old.callees),"same direct calls with declared ordering "+row.name);}
}
equal(id(cut.complete_support_module),contract.Owner,"entire original ten-definition Owner");
need(plan.unit_roster[63].name==="owners"&&plan.unit_roster[63].functions===10,"original last Owner unit remains separate and unchanged");
const bodyMap=new Map(cut.complete_selected_functions.map(r=>[r.name,r]));
need(bodyMap.get("node_release").callees.includes("gradient_gc_enqueue")&&!sub.includes('("node_release", "graph_parent_at")'),"production checker uses real direct ownership edge");
function assignedJSON(raw,key,contains){
const lines=raw.split("\n").filter(line=>line.trim().startsWith(key+" =")&&line.includes("{")&&(!contains||line.includes(contains)));
need(lines.length===1,"one exact whole Python JSON assignment "+key+":"+(contains||""));return JSON.parse(lines[0].slice(lines[0].indexOf("{")));
}
const wold=assignedJSON(previous(W),"pins",API),wnew=assignedJSON(text(W),"pins",API);
need(Object.keys(wold).length===48&&Object.keys(wnew).length===50,"main workflow all48 original pins plus2 sources");
setEqual(Object.keys(wnew),[...Object.keys(wold),...newPaths],"exact50 workflow source paths");
for(const [path,pin] of Object.entries(wnew))equal(pin,path in after?id(text(path)):wold[path],"whole workflow dependency pin "+path);
const vold=assignedJSON(previous(S),"variants"),vnew=assignedJSON(text(S),"variants");
equal(vnew.main3777,vold.main3777,"entire shared warning main3777 variant unchanged");
equal(vnew.main3908.directory,vold.main3908.directory,"correct main3908 reference directory");
setEqual(Object.keys(vnew.main3908.pins),Object.keys(vold.main3908.pins),"same complete warning control source population");
for(const [path,pin] of Object.entries(vnew.main3908.pins))equal(pin,path in after?id(text(path)):vold.main3908.pins[path],"whole warning workflow pin "+path);
function stripAssignment(raw,key,contains){
let hit=0;const result=raw.split("\n").map(line=>{if(line.trim().startsWith(key+" =")&&line.includes("{")&&(!contains||line.includes(contains))){hit++;return "<UNCHANGED_POSITION_COMPLETE_SOURCE_PIN_DICTIONARY>";}return line;}).join("\n");need(hit===1,"one pin assignment replaced for workflow comparison");return result;
}
need(stripAssignment(text(W),"pins",API)===stripAssignment(previous(W),"pins",API),"all main workflow commands, order, archive, permissions and budgets unchanged");
need(stripAssignment(text(S),"variants")===stripAssignment(previous(S),"variants"),"all short warning commands, order, resources and artifact unchanged");
need(text(W).split("\n").filter(line=>/^      - (name:|uses:|run:)/.test(line)).length===46&&text(S).split("\n").filter(line=>/^      - (name:|uses:|run:)/.test(line)).length===3,"actual46 main and3 warning workflow steps");
need(rows[W].complete_edits.length===1&&rows[S].complete_edits.length===1,"single complete pin-only edit per workflow");
for(const key of ["native_executed","Torch_executed","CPython_executed","workflow_dispatched","refs_written"])need(meta[key]===false,"metadata scope not actual execution "+key);
for(const object of [contract,packageContract,refContract,profile,fixture])need(object.full_frontend_qualified===false&&object.global_coverage_counts_changed===false,"current source objects retain pending full/global qualification");
return {
schema:"heptatorch.public.sub-complete-integration-source-review.v1",
status:"PASS_FINITE_SOURCE_INTERFACES_AND_COMPLETE_INVERSIONS_ONLY",
complete_parent_publication:"083f40522eb8d0913e22e1f9e035ec594739596e",
check_count:checks.length,complete_checks:checks,
complete_current_source_identities:currentPaths.map(path=>({path,...id(after[path])})),
complete_parent_source_identities:Object.keys(rows).map(path=>({path,...id(before[path])})),
complete_source_ledger:id(input.complete_source_ledger),complete_generator_metadata:id(input.complete_metadata),
complete_component:id(input.complete_component),complete_source_plan:id(input.complete_source_plan),complete_current_ABI:id(input.complete_current_ABI),
complete_fixture_population:population,original_baseline_cases:8,original_cases:48,additional_cases:8,
captures_from_actions:400,original_lifetime_captures:2,explicit_grad_actions:138,
exact_source_edits:editCount,changed_existing_files:24,new_files:2,current_files:26,changed_historical_rows:changedRows,
workflow:{main_steps:46,warning_steps:3,main_old_pins:48,main_current_pins:50,commands_changed:false,main3777_warning_variant_changed:false},
preservation:{original_warning_policy:true,complete_warning_functions:true,warning_controls:id(input.complete_warning_controls),strict_empty_stderr:true,source326_getw11:true,original_Session_Owner_resources:true,source_HIA_and_current_image:true,kind2_canonical_getter:true,no_new_selected_matmul_or_retain_domain:true,raw_negative_zero_and_actual_bits:true,all_before_and_after_text_reversible:true},
native_executed:false,Torch_executed:false,CPython_executed:false,original_log_or_archive_read:false,numeric_qualified:false,full_frontend_qualified:false,refs_written:false,
boundary:"SOURCE construction and exact current input interfaces only. Native, pinned Torch, numerical, lifetime and complete application qualification remain pending the unchanged workflows."
};
}