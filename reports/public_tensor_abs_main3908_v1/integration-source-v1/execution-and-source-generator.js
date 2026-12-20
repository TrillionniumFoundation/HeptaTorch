function deriveAbsExecutionAndSourceLayers(input, U) {
  const N="tools/public_tensor_autograd_main3908_frontend_v1/";
  const T="tests/public_tensor_autograd_main3908_frontend_v1/";
  const R="tests/public_tensor_autograd_main3908_reference_v1/";
  const parent=input.complete_parent_files, files={}, ledgers={};
  function need(ok,label){if(!ok)throw Error(label);}
  function begin(path){need(typeof parent[path]==="string","complete parent "+path);files[path]=parent[path];ledgers[path]=[];}
  function edit(path,before,after,label){
    const raw=files[path],at=raw.indexOf(before);
    need(at>=0&&raw.indexOf(before,at+1)<0,"unique edit "+path+" "+label);
    files[path]=raw.slice(0,at)+after+raw.slice(at+before.length);
    ledgers[path].push({label,offset:at,before,after});
  }
  function whole(path,after,label){
    begin(path);const before=files[path];let a=0,b=0;
    while(a<before.length&&a<after.length&&before[a]===after[a])a++;
    while(b<before.length-a&&b<after.length-a&&before[before.length-1-b]===after[after.length-1-b])b++;
    const old=before.slice(a,b?before.length-b:before.length),next=after.slice(a,b?after.length-b:after.length);
    need(old!==next,"actual whole change "+path);
    files[path]=after;ledgers[path].push({label,offset:a,before:old,after:next});
  }
  for(const [path,raw] of Object.entries(input.complete_components)) whole(path,raw,"frozen complete abs component");
  for(const [path,raw] of Object.entries(input.complete_new_source_files)){
    need(!(path in parent),"new source path "+path);files[path]=raw;
  }
  let path=T+"observe.py";begin(path);
  edit(path,'            elif op == "relu":',
    '            elif op == "abs":\n'+
    '                c.need(action["method"] in ("operator", "method"), "fixed public abs interface")\n'+
    '                value = (abs(objects[action["input"]]) if action["method"] == "operator"\n'+
    '                         else objects[action["input"]].abs())\n'+
    '                objects[action["id"]] = value\n'+
    '                tokens[action["id"]] = value._handle\n'+
    '            elif op == "relu":',"append public method/operator observation");
  edit(path,'                host_refusal("closed_neg_operator", lambda: -seed, RuntimeError, (runtime,))\n',
    '                host_refusal("closed_neg_operator", lambda: -seed, RuntimeError, (runtime,))\n'+
    '                host_refusal("closed_abs_method", lambda: seed.abs(), RuntimeError, (runtime,))\n'+
    '                host_refusal("closed_abs_operator", lambda: abs(seed), RuntimeError, (runtime,))\n',
    "retain all old boundaries and add both closed abs surfaces");
  path=T+"readback.py";begin(path);
  edit(path,'words[1] in (5, 6)','words[1] in (5, 6, 26)',"actual unary operation26");
  edit(path,'"the exact native F32 ReLU or neg command"','"the exact native F32 ReLU, neg or abs command"',"explicit closed unary ABI");
  edit(path,'        elif op == "relu":',
    '        elif op == "abs":\n'+
    '            c.need(action["method"] in ("operator", "method"), "exact public abs interface")\n'+
    '            record = cursor.take((3, 26, roles[action["input"]]), label)\n'+
    '            handle = record["value"]\n'+
    '            cursor.query(handle, action["expected"], label + "/abs-metadata")\n'+
    '            roles[action["id"]] = tokens[action["id"]] = handle\n'+
    '            live.add(handle)\n'+
    '        elif op == "relu":',"all actual abs operation/metadata frames and owned tokens");
  edit(path,'len(host) == 18','len(host) == 20',"twenty exact source host boundaries");
  edit(path,'    secondary.take((41, foreign), "host/foreign-close")',
    '    for row in host[18:20]:\n'+
    '        c.need(row["native_frames_before"] == row["native_frames_after"] == [primary.at],\n'+
    '               "both closed abs interfaces send no native request")\n'+
    '    secondary.take((41, foreign), "host/foreign-close")',"two new exact zero-frame host refusals");
  edit(path,'len(captures) == len(expected_raw_captures) == 277','len(captures) == len(expected_raw_captures) == 334',"complete334 capture census");
  edit(path,'"all 277 whole observations, including every original capture"','"all 334 whole observations, including every original capture"',"capture census label");
  edit(path,'actual_complete_math_cases=80, actual_fixture_actions=1016','actual_complete_math_cases=96, actual_fixture_actions=1216',"two actual48-case trajectories");
  edit(path,'actual_native_refusals=12, actual_public_observations=554','actual_native_refusals=12, actual_public_observations=668',"two334 capture sets with all old refusals");
  path=R+"common.py";begin(path);
  edit(path,input.parent_fixture.sha256,input.current_fixture.sha256,"complete new48 source fixture pin");
  edit(path,'contract["fixture"]["bytes"] == '+input.parent_fixture.bytes,'contract["fixture"]["bytes"] == '+input.current_fixture.bytes,"complete source fixture byte count");
  const oldCommon=U.identity(parent[path]),newCommon=U.identity(files[path]);
  for(const name of ["reference.py","read.py","run.py"]){
    path=R+name;begin(path);
    edit(path,oldCommon.sha256,newCommon.sha256,"complete unchanged helper logic with new fixed fixture identity");
  }
  path=R+"reference.py";
  edit(path,'            elif op == "relu":',
    '            elif op == "abs":\n'+
    '                C.need(action["method"] in ("operator", "method"), "fixed reference abs interface")\n'+
    '                value = (abs(objects[action["input"]]) if action["method"] == "operator"\n'+
    '                         else objects[action["input"]].abs())\n'+
    '                objects[action["id"]] = value\n'+
    '            elif op == "relu":',"actual pinned Torch method/operator; warning functions unchanged");
  edit(path,'len(report["cases"]) == 40 and sum(len(row["actions"]) for row in report["cases"]) == 508',
    'len(report["cases"]) == 48 and sum(len(row["actions"]) for row in report["cases"]) == 608',"whole source-derived48/608 census");
  edit(path,'len(report["captures"]) == 277','len(report["captures"]) == 334',"all334 exact reference captures");
  edit(path,'complete_cases=40, complete_actions=508, complete_captures=277',
    'complete_cases=48, complete_actions=608, complete_captures=334',"complete actual reference counters");
  path=R+"read.py";
  edit(path,'len(report["cases"]) == len(fixture["cases"]) == 40','len(report["cases"]) == len(fixture["cases"]) == 48',"all48 complete reference cases");
  edit(path,'len(captures) == report["complete_captures"] == 277','len(captures) == report["complete_captures"] == 334',"all334 pure reference captures");
  edit(path,'report["complete_cases"] == 40 and report["complete_actions"] == 508','report["complete_cases"] == 48 and report["complete_actions"] == 608',"full reference report counters");
  edit(path,'sum(len(row["actions"]) for row in report["cases"]) == 508','sum(len(row["actions"]) for row in report["cases"]) == 608',"independent action sum");
  edit(path,'source_fixture=contract["fixture"], captures=captures, cases=40, actions=508',
    'source_fixture=contract["fixture"], captures=captures, cases=48, actions=608',"returned complete readback population");
  path=T+"qualify.py";begin(path);
  edit(path,'current["actual_complete_math_cases"] == 80 and current["actual_fixture_actions"] == 1016',
    'current["actual_complete_math_cases"] == 96 and current["actual_fixture_actions"] == 1216',"join both complete48-case runs");
  edit(path,'current["actual_public_observations"] == 554','current["actual_public_observations"] == 668',"join both334 native captures");
  edit(path,'len(refs) == 277','len(refs) == 334',"complete reference population");
  edit(path,'len(captures) == 277','len(captures) == 334',"complete per-side native population");
  edit(path,'actual_native_observations=554, actual_reference_observations=277',
    'actual_native_observations=668, actual_reference_observations=334',"result counts from complete population");
  edit(path,'original_baseline_cases=16, autograd_cases=80','original_baseline_cases=16, autograd_cases=96',"baseline unchanged; both48 autograd");
  path=T+"neg_source.py";begin(path);
  edit(path,'def bind(c, root, native, package, contract, abi, api, spec, modules, inputs):',
    'def bind(c, root, native, package, contract, abi, api, spec, modules, inputs, *, absolute=None):',
    "explicit verified abs beforeimage parameter");
  edit(path,
    '        extension["current_profile_identity"])\n    inputs[profile_fact["path"]] = profile_fact\n',
    '        extension["current_profile_identity"] if absolute is None else absolute["current_profile_identity"])\n'+
    '    inputs[profile_fact["path"]] = profile_fact\n'+
    '    if absolute is not None:\n'+
    '        c.need(absolute["schema"] == "heptatorch.public.abs-verified-beforeimages.v1"\n'+
    '               and absolute["source_extension_identity"] == contract["absolute_value_extension"]["source_extension"]\n'+
    '               and c.identity(api) == absolute["current_API_identity"]\n'+
    '               and c.identity(current_profile) == absolute["current_profile_identity"]\n'+
    '               and c.decode(current_profile) == spec\n'+
    '               and absolute["parent_API_identity"] == extension["current_API_identity"]\n'+
    '               and absolute["parent_profile_identity"] == extension["current_profile_identity"],\n'+
    '               "abs source layer proves exact current bytes and the complete Neg beforeimages")\n'+
    '        api = absolute["complete_parent_API"].encode("utf-8")\n'+
    '        current_api = api.decode("utf-8", "strict")\n'+
    '        current_profile = absolute["complete_parent_profile"].encode("utf-8")\n'+
    '        spec = c.decode(current_profile)\n',
    "actual disk custody before complete verified Neg API/profile replay");
  edit(path,
    '        extension["current_fixture_identity"])\n    inputs[fixture_fact["path"]] = fixture_fact\n',
    '        extension["current_fixture_identity"] if absolute is None else absolute["current_fixture_identity"])\n'+
    '    inputs[fixture_fact["path"]] = fixture_fact\n'+
    '    if absolute is not None:\n'+
    '        c.need(absolute["parent_fixture_identity"] == extension["current_fixture_identity"]\n'+
    '               and c.identity(fixture_raw) == absolute["current_fixture_identity"],\n'+
    '               "actual complete abs fixture bound before original forty-case Neg replay")\n'+
    '        fixture_raw = absolute["complete_parent_fixture"].encode("utf-8")\n'+
    '        c.need(c.identity(fixture_raw) == extension["current_fixture_identity"],\n'+
    '               "complete verified Neg fixture beforeimage identity")\n',
    "whole original40 fixture is independently bound, never a weakened48 assertion");
  path=T+"source_lineage.py";begin(path);
  edit(path,'native, source_plan, inputs, *, negation=None):',
    'native, source_plan, inputs, *, negation=None, absolute=None):',"explicit stacked source layers");
  edit(path,'    if negation is not None:\n',
    '    if absolute is not None:\n'+
    '        c.need(absolute["schema"] == "heptatorch.public.abs-verified-beforeimages.v1"\n'+
    '               and absolute["source_extension_identity"] == contract["absolute_value_extension"]["source_extension"]\n'+
    '               and c.identity(current_api) == absolute["current_API_identity"]\n'+
    '               and c.identity(current_profile) == absolute["current_profile_identity"]\n'+
    '               and c.decode(current_profile) == current_spec,\n'+
    '               "abs source layer binds exact physical API/profile before both historical layers")\n'+
    '        current_api = absolute["complete_parent_API"].encode("utf-8")\n'+
    '        current_profile = absolute["complete_parent_profile"].encode("utf-8")\n'+
    '        c.need(c.identity(current_api) == absolute["parent_API_identity"]\n'+
    '               and c.identity(current_profile) == absolute["parent_profile_identity"],\n'+
    '               "entire independently verified Neg API/profile beforeimages")\n'+
    '        current_spec = c.decode(current_profile)\n'+
    '    if negation is not None:\n',"preserve whole Neg and original221/getw gates after explicit abs binding");
  path=T+"check.py";begin(path);
  edit(path,'           and b"(3, 6, value._handle)" in api\n',
    '           and b"(3, 6, value._handle)" in api\n           and b"(3, 26, value._handle)" in api\n',"bind actual new public3 operation");
  edit(path,'len(autograd["cases"]) == 40','len(autograd["cases"]) == 48',"complete current48 fixture");
  edit(path,'sum(len(row["actions"]) for row in autograd["cases"]) == 508',
    'sum(len(row["actions"]) for row in autograd["cases"]) == 608',"all608 actual source actions");
  edit(path,'len(autograd["host_rejections"]) == 18','len(autograd["host_rejections"]) == 20',"complete20 current boundaries");
  edit(path,'    negation = neg_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs)\n',
    '    abs_guard = c.module(HERE / "abs_source.py", "public_autograd3908_complete_abs_source",\n'+
    '        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/abs_source.py"])\n'+
    '    absolute = abs_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard)\n'+
    '    negation = neg_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs,\n'+
    '        absolute=absolute)\n',"exact native abs proof before unchanged Neg source predicates");
  edit(path,'native, source_plan, inputs, negation=negation)',
    'native, source_plan, inputs, negation=negation, absolute=absolute)',"original lineage receives both verified layers");
  edit(path,'        complete_negation_source_admission=negation["admission"],\n',
    '        complete_negation_source_admission=negation["admission"],\n'+
    '        complete_absolute_value_source_admission=absolute["admission"],\n',"retain both complete bounded source admissions");
  path=T+"getw_source_controls.py";begin(path);
  edit(path,'    negation = neg_guard.bind(c, ROOT, native, package, contract, abi, api, spec, {}, inputs)\n',
    '    abs_guard = c.module(HERE / "abs_source.py", "public_autograd3908_getw_abs_source",\n'+
    '        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/abs_source.py"])\n'+
    '    modules = {}\n'+
    '    absolute = abs_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard)\n'+
    '    negation = neg_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs,\n'+
    '        absolute=absolute)\n',"same full current source binding in original eleven controls");
  edit(path,'        negation=negation)\n','        negation=negation, absolute=absolute)\n',
    "original positive lineage receives complete abs layer");
  edit(path,'            negation=negation),\n','            negation=negation, absolute=absolute),\n',
    "325-site rejection reaches its original326 predicate");
  const complete_file_derivations={};
  for(const [path,edits] of Object.entries(ledgers)){
    let forward=parent[path];for(const row of edits){
      need(forward.slice(row.offset,row.offset+row.before.length)===row.before,"whole forward "+path);
      forward=forward.slice(0,row.offset)+row.after+forward.slice(row.offset+row.before.length);
    }
    let inverse=files[path];for(const row of [...edits].reverse()){
      need(inverse.slice(row.offset,row.offset+row.after.length)===row.after,"whole inverse "+path);
      inverse=inverse.slice(0,row.offset)+row.before+inverse.slice(row.offset+row.after.length);
    }
    need(forward===files[path]&&inverse===parent[path],"complete reversible source "+path);
    complete_file_derivations[path]={complete_parent:parent[path],parent_identity:U.identity(parent[path]),
      complete_current:files[path],current_identity:U.identity(files[path]),complete_edits:edits,
      whole_forward_and_inverse:true};
  }
  return {schema:"heptatorch.public.abs-execution-and-source-layers.v1",
    status:"SOURCE_ONLY_NO_EXECUTION",files,complete_file_derivations,
    current_population:input.complete_fixture_counts,warning_policy_and_functions_changed:false,
    original_getw_controls_and326_predicate_retained:true,
    native_executed:false,Torch_executed:false,CPython_executed:false,refs_written:false};
}