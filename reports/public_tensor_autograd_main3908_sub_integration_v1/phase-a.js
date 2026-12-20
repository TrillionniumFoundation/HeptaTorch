function deriveSubtractionExecutionAndSourceLayers(input,U){
"use strict";
const N="tools/public_tensor_autograd_main3908_frontend_v1/",T="tests/public_tensor_autograd_main3908_frontend_v1/",R="tests/public_tensor_autograd_main3908_reference_v1/";
const parent=input.complete_parent_files,files={},ledgers={};
function need(ok,label){if(!ok)throw Error(label);}
function begin(path){need(typeof parent[path]==="string","whole parent "+path);need(!(path in files),"one begin "+path);files[path]=parent[path];ledgers[path]=[];}
function edit(path,before,after,label){const raw=files[path],at=raw.indexOf(before);need(at>=0&&raw.indexOf(before,at+1)<0,"unique edit "+path+" "+label);files[path]=raw.slice(0,at)+after+raw.slice(at+before.length);ledgers[path].push({label,offset:at,before,after});}
function whole(path,after,label){begin(path);const before=files[path];let a=0,b=0;while(a<before.length&&a<after.length&&before[a]===after[a])a++;while(b<before.length-a&&b<after.length-a&&before[before.length-1-b]===after[after.length-1-b])b++;const old=before.slice(a,b?before.length-b:before.length),next=after.slice(a,b?after.length-b:after.length);need(old!==next,"whole change "+path);files[path]=after;ledgers[path].push({label,offset:a,before:old,after:next});}
function duplicateBranch(path,first,next,changes,label){const raw=files[path],a=raw.indexOf(first),b=raw.indexOf(next,a+first.length);need(a>=0&&b>a&&raw.indexOf(first,a+1)<0,"unique original branch "+label);const original=raw.slice(a,b);let added=original;for(const [old,after,count]of changes){const found=added.split(old).length-1;need(found===(count??1),"exact derived branch token "+label+" "+old);added=added.split(old).join(after);}edit(path,first,added+first,label);}
const component=JSON.parse(input.complete_component),extension=JSON.parse(input.complete_sub_extension);
need(component.complete_parent_source_publication==="083f40522eb8d0913e22e1f9e035ec594739596e","published whole Abs parent");
for(const [path,key]of [[N+"package/heptatorch/tensors.py","API"],[N+"package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json","profile"],[T+"autograd-fixtures.json","fixture"],[R+"fixtures.json","fixture"]]){need(parent[path]===component.complete_before[key],"exact original component parent "+path);whole(path,component.complete_after[key],"frozen complete subtraction component");}
files[N+"sub-extension.json"]=input.complete_sub_extension;files[T+"sub_source.py"]=input.complete_sub_source;
need(!(N+"sub-extension.json" in parent)&&!(T+"sub_source.py" in parent),"exact two new source paths");
let path=T+"observe.py";begin(path);
duplicateBranch(path,'            elif op == "mul":\n','            elif op == "neg":\n',
 [['"mul"','"sub"'],["public mul interface","public sub interface"],[" * objects", " - objects"],["].mul(", "].sub("]],
 "append subtraction method/operator; preserve complete multiplication branch");
duplicateBranch(path,'            elif op == "mul_refusal":\n','            elif op == "matmul":\n',
 [['"mul_refusal"','"sub_refusal"'],["multiplication","subtraction",2],["].mul(", "].sub("],["native multiply shape error","native subtract shape error"]],
 "append native status2 subtraction with complete original Owner rollback");
edit(path,'                host_refusal("closed_abs_operator", lambda: abs(seed), RuntimeError, (runtime,))\n',
 '                host_refusal("closed_abs_operator", lambda: abs(seed), RuntimeError, (runtime,))\n'+
 '                host_refusal("non_tensor_sub", lambda: x.sub([1]), TypeError, (runtime,))\n'+
 '                host_refusal("non_tensor_sub_operator", lambda: x - [1], TypeError, (runtime,))\n'+
 '                host_refusal("closed_sub_left", lambda: seed.sub(x), RuntimeError, (runtime,))\n'+
 '                host_refusal("closed_sub_right", lambda: x.sub(seed), RuntimeError, (runtime,))\n'+
 '                host_refusal("cross_Owner_sub", lambda: x.sub(foreign), ValueError, (runtime, other))\n'+
 '                host_refusal("closed_sub_operator", lambda: seed - x, RuntimeError, (runtime,))\n',
 "append six complete host-only subtraction refusals in immutable fixture order");
path=T+"readback.py";begin(path);
edit(path,'words[1] in (1, 3)','words[1] in (1, 2, 3)',"explicit native binary operation2");
edit(path,'(opcode == 2 and words[1] == 3 and status == 2)',
 '(opcode == 2 and words[1] in (2, 3) and status == 2)',"only exact binary shape refusal for added operation");
duplicateBranch(path,'        elif op == "mul":\n','        elif op == "neg":\n',
 [['"mul"','"sub"'],["public multiplication interface","public subtraction interface"],["(2, 3, roles","(2, 2, roles"],['"/mul-metadata"','"/sub-metadata"']],
 "complete subtraction frame, publication and metadata receipt");
duplicateBranch(path,'        elif op == "mul_refusal":\n','        elif op == "matmul":\n',
 [['"mul_refusal"','"sub_refusal"'],["multiplication","subtraction",2],["(2, 3, roles","(2, 2, roles"]],
 "subtraction status2 uses entire physical Owner before/after equality");
edit(path,'c.need(len(host) == 20,','c.need(len(host) == 26,',"all old20 plus six host refusals");
edit(path,'    secondary.take((41, foreign), "host/foreign-close")\n',
 '    for row in host[20:24]:\n'+
 '        c.need(row["native_frames_before"] == row["native_frames_after"] == [primary.at],\n'+
 '               "local subtraction type/closed boundaries send no native request")\n'+
 '    c.need(host[24]["native_frames_before"] == host[24]["native_frames_after"] == [primary.at, secondary.at],\n'+
 '           "cross-Owner subtraction sends no request to either process")\n'+
 '    c.need(host[25]["native_frames_before"] == host[25]["native_frames_after"] == [primary.at],\n'+
 '           "closed subtraction operator sends no native request")\n'+
 '    secondary.take((41, foreign), "host/foreign-close")\n',
 "all six added zero-frame boundaries retain full two-Owner journal order");
for(const [a,b]of [
 ['len(expected_raw_captures) == 334','len(expected_raw_captures) == 402'],
 ['"all 334 whole observations, including every original capture"','"all 402 whole observations, including every original capture"'],
 ['actual_public_observations=len(captures), actual_native_sessions=3, actual_native_refusals=6,','actual_public_observations=len(captures), actual_native_sessions=3, actual_native_refusals=7,'],
 ['native_sessions=6, actual_complete_math_cases=96, actual_fixture_actions=1216,','native_sessions=6, actual_complete_math_cases=112, actual_fixture_actions=1468,'],
 ['actual_native_refusals=12, actual_public_observations=668,','actual_native_refusals=14, actual_public_observations=804,']
])edit(path,a,b,"exact full native population");
path=R+"common.py";begin(path);
edit(path,'contract["fixture"]["sha256"] == "c45ec699d8c005a55c368707d0d9e69810c0b71991aa5cbd23d205eb42806556"',
 'contract["fixture"]["sha256"] == "'+U.identity(component.complete_after.fixture).sha256+'"',"whole new same native/reference fixture");
edit(path,'contract["fixture"]["bytes"] == 254813','contract["fixture"]["bytes"] == 298549',"whole fixture byte count");
const oldCommon=U.identity(parent[path]),newCommon=U.identity(files[path]);
for(path of [R+"reference.py",R+"read.py",R+"run.py"]){begin(path);edit(path,oldCommon.sha256,newCommon.sha256,"whole unchanged-API reference helper pin");}
path=R+"reference.py";
duplicateBranch(path,'            elif op == "mul":\n','            elif op == "neg":\n',
 [['"mul"','"sub"'],["reference mul interface","reference sub interface"],[" * objects"," - objects"],["].mul(", "].sub("]],
 "ordinary fixed Torch Tensor subtraction with no fallback");
duplicateBranch(path,'            elif op == "mul_refusal":\n','            elif op == "matmul":\n',
 [['"mul_refusal"','"sub_refusal"'],["multiply shape boundary","subtract shape boundary"],["].mul(", "].sub("],["multiplication","subtraction"]],
 "same complete reference leaf-binding rollback and actual RuntimeError");
for(const [a,b]of [
 ['len(report["cases"]) == 48 and sum(len(row["actions"]) for row in report["cases"]) == 608','len(report["cases"]) == 56 and sum(len(row["actions"]) for row in report["cases"]) == 734'],
 ['len(report["captures"]) == 334 and len(exceptions) == 6','len(report["captures"]) == 402 and len(exceptions) == 7'],
 ['complete_cases=48, complete_actions=608, complete_captures=334,','complete_cases=56, complete_actions=734, complete_captures=402,']
])edit(path,a,b,"complete56 fixed reference population");
path=R+"read.py";
duplicateBranch(path,'            elif action["op"] == "mul_refusal":\n','            elif action["op"] == "retain_grad":\n',
 [['"mul_refusal"','"sub_refusal"'],["multiplication shape refusal","subtraction shape refusal"]],
 "independent full reference subtraction refusal class/message/leaf bindings");
for(const [a,b]of [
 ['len(fixture["cases"]) == 48, "complete case population"','len(fixture["cases"]) == 56, "complete case population"'],
 ['report["complete_captures"] == 334','report["complete_captures"] == 402'],
 ['report["complete_cases"] == 48 and report["complete_actions"] == 608','report["complete_cases"] == 56 and report["complete_actions"] == 734'],
 ['sum(len(row["actions"]) for row in report["cases"]) == 608','sum(len(row["actions"]) for row in report["cases"]) == 734'],
 ['report["actual_semantic_refusals"] == exceptions and len(exceptions) == 6,','report["actual_semantic_refusals"] == exceptions and len(exceptions) == 7,'],
 ['captures=captures, cases=48, actions=608,','captures=captures, cases=56, actions=734,']
])edit(path,a,b,"same complete reference and readback population");
path=T+"qualify.py";begin(path);
for(const [a,b]of [
 ['current["actual_complete_math_cases"] == 96 and current["actual_fixture_actions"] == 1216','current["actual_complete_math_cases"] == 112 and current["actual_fixture_actions"] == 1468'],
 ['current["actual_public_observations"] == 668 and current["actual_native_refusals"] == 12','current["actual_public_observations"] == 804 and current["actual_native_refusals"] == 14'],
 ['len(refs) == 334','len(refs) == 402'],
 ['len(captures) == 334 and received["actual_native_refusals"] == 6','len(captures) == 402 and received["actual_native_refusals"] == 7'],
 ['actual_native_observations=668, actual_reference_observations=334,','actual_native_observations=804, actual_reference_observations=402,'],
 ['original_baseline_cases=16, autograd_cases=96,','original_baseline_cases=16, autograd_cases=112,']
])edit(path,a,b,"exact same-image two-side full population; all original comparisons retained");
path=T+"abs_source.py";begin(path);
edit(path,'def bind(c, root, native, package, contract, abi, api, spec, modules, inputs, previous):',
 'def bind(c, root, native, package, contract, abi, api, spec, modules, inputs, previous, *, subtraction=None):',
 "explicit verified subtraction layer before complete Abs gates");
edit(path,'        extension["current_profile_identity"])\n',
 '        extension["current_profile_identity"] if subtraction is None else subtraction["current_profile_identity"])\n',
 "bind actual whole installed profile before projecting earlier source");
edit(path,'    current_api = api.decode("utf-8", "strict")\n',
 '    current_api = api.decode("utf-8", "strict")\n'+
 '    if subtraction is not None:\n'+
 '        c.need(subtraction["schema"] == "heptatorch.public.sub-verified-beforeimages.v1"\n'+
 '               and subtraction["source_extension_identity"] == contract["subtraction_extension"]["source_extension"]\n'+
 '               and c.identity(api) == subtraction["current_API_identity"]\n'+
 '               and c.identity(current_profile) == subtraction["current_profile_identity"]\n'+
 '               and c.decode(current_profile) == spec\n'+
 '               and subtraction["parent_API_identity"] == extension["current_API_identity"]\n'+
 '               and subtraction["parent_profile_identity"] == extension["current_profile_identity"],\n'+
 '               "subtraction layer binds actual bytes and exact complete Abs API/profile beforeimages")\n'+
 '        api = subtraction["complete_parent_API"].encode("ascii", "strict")\n'+
 '        current_api = api.decode("ascii")\n'+
 '        current_profile = subtraction["complete_parent_profile"].encode("ascii", "strict")\n'+
 '        spec = c.decode(current_profile)\n',
 "all original Abs checks run on whole independently verified beforeimages");
edit(path,'        extension["current_fixture_identity"])\n',
 '        extension["current_fixture_identity"] if subtraction is None else subtraction["current_fixture_identity"])\n',
 "actual current56 fixture is read under its whole source pin");
edit(path,'    inputs[fixture_fact["path"]] = fixture_fact\n    fixture = c.decode(fixture_raw)\n',
 '    inputs[fixture_fact["path"]] = fixture_fact\n'+
 '    if subtraction is not None:\n'+
 '        c.need(c.identity(fixture_raw) == subtraction["current_fixture_identity"]\n'+
 '               and subtraction["parent_fixture_identity"] == extension["current_fixture_identity"],\n'+
 '               "actual subtraction fixture and original complete Abs fixture identity")\n'+
 '        fixture_raw = subtraction["complete_parent_fixture"].encode("ascii", "strict")\n'+
 '        c.need(c.identity(fixture_raw) == extension["current_fixture_identity"],\n'+
 '               "whole verified48-case fixture without normalizing signed zero")\n'+
 '    fixture = c.decode(fixture_raw)\n',
 "preserve physical current receipt and all original48 source predicates");
path=T+"neg_source.py";begin(path);
edit(path,'inputs, *, absolute=None):','inputs, *, absolute=None, subtraction=None):',
 "explicit complete subtraction plus Abs projection");
edit(path,'        extension["current_profile_identity"] if absolute is None else absolute["current_profile_identity"])\n',
 '        subtraction["current_profile_identity"] if subtraction is not None else\n'+
 '        (extension["current_profile_identity"] if absolute is None else absolute["current_profile_identity"]))\n',
 "whole actual installed profile pin independent of older layer");
edit(path,'    inputs[profile_fact["path"]] = profile_fact\n    if absolute is not None:\n',
 '    inputs[profile_fact["path"]] = profile_fact\n'+
 '    if subtraction is not None:\n'+
 '        c.need(absolute is not None\n'+
 '               and subtraction["schema"] == "heptatorch.public.sub-verified-beforeimages.v1"\n'+
 '               and subtraction["source_extension_identity"] == contract["subtraction_extension"]["source_extension"]\n'+
 '               and c.identity(api) == subtraction["current_API_identity"]\n'+
 '               and c.identity(current_profile) == subtraction["current_profile_identity"]\n'+
 '               and c.decode(current_profile) == spec\n'+
 '               and subtraction["parent_API_identity"] == absolute["current_API_identity"]\n'+
 '               and subtraction["parent_profile_identity"] == absolute["current_profile_identity"],\n'+
 '               "whole actual Sub layer precedes the complete verified Abs and Neg layers")\n'+
 '        api = subtraction["complete_parent_API"].encode("ascii", "strict")\n'+
 '        current_api = api.decode("ascii")\n'+
 '        current_profile = subtraction["complete_parent_profile"].encode("ascii", "strict")\n'+
 '        spec = c.decode(current_profile)\n'+
 '    if absolute is not None:\n',
 "retain original Abs-to-Neg transformation after exact Sub beforeimages");
edit(path,'        extension["current_fixture_identity"] if absolute is None else absolute["current_fixture_identity"])\n',
 '        subtraction["current_fixture_identity"] if subtraction is not None else\n'+
 '        (extension["current_fixture_identity"] if absolute is None else absolute["current_fixture_identity"]))\n',
 "same physical56 fixture before exact48 then40 projections");
edit(path,'    inputs[fixture_fact["path"]] = fixture_fact\n    if absolute is not None:\n',
 '    inputs[fixture_fact["path"]] = fixture_fact\n'+
 '    if subtraction is not None:\n'+
 '        c.need(c.identity(fixture_raw) == subtraction["current_fixture_identity"]\n'+
 '               and subtraction["parent_fixture_identity"] == absolute["current_fixture_identity"],\n'+
 '               "whole physical Sub fixture joined to exact Abs beforeimage")\n'+
 '        fixture_raw = subtraction["complete_parent_fixture"].encode("ascii", "strict")\n'+
 '        c.need(c.identity(fixture_raw) == absolute["current_fixture_identity"],\n'+
 '               "entire independently verified48-case beforeimage")\n'+
 '    if absolute is not None:\n',
 "all prior original fixture checks retain their complete raw beforeimages");
path=T+"source_lineage.py";begin(path);
edit(path,'native, source_plan, inputs, *, negation=None, absolute=None):',
 'native, source_plan, inputs, *, negation=None, absolute=None, subtraction=None):',
 "explicit complete subtraction lineage input");
edit(path,'    if absolute is not None:\n',
 '    if subtraction is not None:\n'+
 '        c.need(absolute is not None and negation is not None\n'+
 '               and subtraction["schema"] == "heptatorch.public.sub-verified-beforeimages.v1"\n'+
 '               and subtraction["source_extension_identity"] == contract["subtraction_extension"]["source_extension"]\n'+
 '               and c.identity(current_api) == subtraction["current_API_identity"]\n'+
 '               and c.identity(current_profile) == subtraction["current_profile_identity"]\n'+
 '               and c.decode(current_profile) == current_spec\n'+
 '               and subtraction["parent_API_identity"] == absolute["current_API_identity"]\n'+
 '               and subtraction["parent_profile_identity"] == absolute["current_profile_identity"],\n'+
 '               "actual Sub production bytes precede all complete historical source layers")\n'+
 '        current_api = subtraction["complete_parent_API"].encode("ascii", "strict")\n'+
 '        current_profile = subtraction["complete_parent_profile"].encode("ascii", "strict")\n'+
 '        c.need(c.identity(current_api) == subtraction["parent_API_identity"]\n'+
 '               and c.identity(current_profile) == subtraction["parent_profile_identity"],\n'+
 '               "whole exact Abs beforeimages, including original source and Owner bindings")\n'+
 '        current_spec = c.decode(current_profile)\n'+
 '    if absolute is not None:\n',
 "complete Sub-to-Abs projection; original326/getw and all earlier lineage unchanged");
path=T+"check.py";begin(path);
edit(path,'           and b"(2, 3, left._handle, right._handle)" in api\n',
 '           and b"(2, 2, left._handle, right._handle)" in api\n'+
 '           and b"(2, 3, left._handle, right._handle)" in api\n',
 "explicit source-owned native subtraction request");
for(const [a,b]of [
 ['len(autograd["cases"]) == 48','len(autograd["cases"]) == 56'],
 ['sum(len(row["actions"]) for row in autograd["cases"]) == 608','sum(len(row["actions"]) for row in autograd["cases"]) == 734'],
 ['len(autograd["host_rejections"]) == 20','len(autograd["host_rejections"]) == 26'],
 ['if "native_status" in action] == [5, 2, 5, 2, 2, 10],','if "native_status" in action] == [5, 2, 5, 2, 2, 10, 2],']
])edit(path,a,b,"all original source fixtures and added subtraction population");
edit(path,'    absolute = abs_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard)\n',
 '    sub_guard = c.module(HERE / "sub_source.py", "public_autograd3908_complete_sub_source",\n'+
 '        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/sub_source.py"])\n'+
 '    subtraction = sub_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard)\n'+
 '    absolute = abs_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard,\n'+
 '        subtraction=subtraction)\n',
 "complete actual subtraction binding before both original source layers");
edit(path,'        absolute=absolute)\n','        absolute=absolute, subtraction=subtraction)\n',
 "Neg receives exact Sub beforeimages without relaxing original predicates");
edit(path,'native, source_plan, inputs, negation=negation, absolute=absolute)',
 'native, source_plan, inputs, negation=negation, absolute=absolute, subtraction=subtraction)',
 "entire original source and326/getw receive every explicit current layer");
edit(path,'        complete_absolute_value_source_admission=absolute["admission"],\n',
 '        complete_absolute_value_source_admission=absolute["admission"],\n'+
 '        complete_subtraction_source_admission=subtraction["admission"],\n',
 "save complete source-only subtraction admission with all older evidence");
path=T+"getw_source_controls.py";begin(path);
edit(path,'    absolute = abs_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard)\n',
 '    sub_guard = c.module(HERE / "sub_source.py", "public_autograd3908_getw_sub_source",\n'+
 '        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/sub_source.py"])\n'+
 '    subtraction = sub_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard)\n'+
 '    absolute = abs_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard,\n'+
 '        subtraction=subtraction)\n',
 "same complete Sub source binding in original11 controls");
edit(path,'        absolute=absolute)\n','        absolute=absolute, subtraction=subtraction)\n',
 "Neg whole binding in actual positive control");
edit(path,'        negation=negation, absolute=absolute)\n',
 '        negation=negation, absolute=absolute, subtraction=subtraction)\n',
 "unchanged original326 positive proof with exact current beforeimages");
edit(path,'            negation=negation, absolute=absolute),\n',
 '            negation=negation, absolute=absolute, subtraction=subtraction),\n',
 "325-site negative still reaches original326 refusal");
const complete_file_derivations={};
for(const [path,edits]of Object.entries(ledgers)){
 let forward=parent[path];for(const row of edits){need(forward.slice(row.offset,row.offset+row.before.length)===row.before,"complete forward "+path);forward=forward.slice(0,row.offset)+row.after+forward.slice(row.offset+row.before.length);}
 let inverse=files[path];for(const row of [...edits].reverse()){need(inverse.slice(row.offset,row.offset+row.after.length)===row.after,"complete inverse "+path);inverse=inverse.slice(0,row.offset)+row.before+inverse.slice(row.offset+row.after.length);}
 need(forward===files[path]&&inverse===parent[path],"full reversible source "+path);
 complete_file_derivations[path]={complete_parent:parent[path],parent_identity:U.identity(parent[path]),complete_current:files[path],current_identity:U.identity(files[path]),complete_edits:edits,whole_forward_and_inverse:true};
}
return {schema:"heptatorch.public.sub-execution-and-source-layers.v1",status:"SOURCE_ONLY_NO_EXECUTION",
 files,complete_file_derivations,current_population:extension.complete_fixture_counts,
 warning_policy_and_functions_changed:false,original_getw_controls_and326_predicate_retained:true,
 native_executed:false,Torch_executed:false,CPython_executed:false,refs_written:false};
}