function deriveNegationIntegration(input,U) {
 const N="tools/public_tensor_autograd_main3908_frontend_v1/",T="tests/public_tensor_autograd_main3908_frontend_v1/",R="tests/public_tensor_autograd_main3908_reference_v1/",W=".github/workflows/hia-public-tensor-autograd-main3908-frontend.yml";
 const files={...input.complete_component_files},ledger={},parent=input.complete_parent_sources;
 function need(x,label){if(!x)throw Error(label);}
 function equal(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 function begin(path){need(typeof parent[path]==="string","whole parent "+path);return{path,raw:parent[path],edits:[]};}
 function edit(s,before,after,label){const at=s.raw.indexOf(before);need(at>=0&&s.raw.indexOf(before,at+1)<0,"unique source edit "+s.path+" "+label);s.edits.push({label,offset:at,before,after});s.raw=s.raw.slice(0,at)+after+s.raw.slice(at+before.length);}
 function record(path,raw,edits){
  need(typeof parent[path]==="string","beforeimage "+path);let f=parent[path];
  for(const e of edits){need(f.slice(e.offset,e.offset+e.before.length)===e.before,"forward "+path);f=f.slice(0,e.offset)+e.after+f.slice(e.offset+e.before.length);}
  let r=raw;for(const e of [...edits].reverse()){need(r.slice(e.offset,e.offset+e.after.length)===e.after,"inverse "+path);r=r.slice(0,e.offset)+e.before+r.slice(e.offset+e.after.length);}
  need(f===raw&&r===parent[path],"whole two-way "+path);files[path]=raw;ledger[path]={parent_identity:U.identity(parent[path]),current_identity:U.identity(raw),complete_edits:edits,whole_forward_and_inverse:true};
 }
 function end(s){record(s.path,s.raw,s.edits);}
 function whole(path,raw,label){const old=parent[path];let at=0;while(at<old.length&&at<raw.length&&old[at]===raw[at])at++;let tail=0;while(tail<old.length-at&&tail<raw.length-at&&old[old.length-1-tail]===raw[raw.length-1-tail])tail++;record(path,raw,old===raw?[]:[{label,offset:at,before:old.slice(at,old.length-tail),after:raw.slice(at,raw.length-tail)}]);}
 function json(x){return JSON.stringify(x,null,2)+"\n";}
 for(const [path,raw]of Object.entries(input.complete_component_files)){
  if(path in parent){const d=input.complete_component_edits[path];need(d&&equal(d.parent_identity,U.identity(parent[path]))&&equal(d.current_identity,U.identity(raw)),"component identities "+path);record(path,raw,d.complete_edits);}
 }
 need(files[N+"neg-extension.json"]===input.complete_neg_extension&&files[T+"neg_source.py"]===input.complete_neg_source,"whole new source layer");
 const extension=JSON.parse(input.complete_neg_extension),fixture=JSON.parse(files[T+"autograd-fixtures.json"]),newSpec=JSON.parse(files[N+"package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json"]);
 need(fixture.cases.length===40&&fixture.host_rejections.length===18&&fixture.cases.reduce((n,c)=>n+c.actions.length,0)===508,"complete new fixture census");
 let s=begin(T+"source_lineage.py");
 edit(s,"def bind(c, root, package, contract, current_abi, current_api, current_spec,\n         native, source_plan, inputs):","def bind(c, root, package, contract, current_abi, current_api, current_spec,\n         native, source_plan, inputs, *, negation=None):","explicit verified beforeimage argument");
 edit(s,'    current_profile = c.whole(package / "heptatorch/profiles/tensor_f32_autograd_main3908_v1.json")[0]\n',
 '    current_profile = c.whole(package / "heptatorch/profiles/tensor_f32_autograd_main3908_v1.json")[0]\n'+
 '    if negation is not None:\n'+
 '        c.need(negation["schema"] == "heptatorch.public.neg-verified-beforeimages.v1"\n'+
 '               and negation["source_extension_identity"] == contract["negation_extension"]["source_extension"]\n'+
 '               and c.identity(current_api) == negation["current_API_identity"]\n'+
 '               and c.identity(current_profile) == negation["current_profile_identity"]\n'+
 '               and c.decode(current_profile) == current_spec,\n'+
 '               "neg source layer is bound to these exact current production bytes")\n'+
 '        current_api = negation["complete_parent_API"].encode("utf-8")\n'+
 '        current_profile = negation["complete_parent_profile"].encode("utf-8")\n',
 "retain every historical core predicate on the independently verified complete beforeimages");
 end(s);
 s=begin(T+"check.py");
 edit(s,'           and b"(3, 5, value._handle)" in api\n','           and b"(3, 5, value._handle)" in api\n           and b"(3, 6, value._handle)" in api\n',"actual additional native request");
 edit(s,'           and len(autograd["cases"]) == 32\n           and sum(len(row["actions"]) for row in autograd["cases"]) == 408\n           and len(autograd["host_rejections"]) == 16\n','           and len(autograd["cases"]) == 40\n           and sum(len(row["actions"]) for row in autograd["cases"]) == 508\n           and len(autograd["host_rejections"]) == 18\n',"complete extended fixture population");
 edit(s,'    lineage_proof = binder.bind(c, ROOT, package, contract, abi, api, spec,\n        native, source_plan, inputs)\n',
 '    neg_guard = c.module(HERE / "neg_source.py", "public_autograd3908_complete_neg_source",\n'+
 '        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/neg_source.py"])\n'+
 '    negation = neg_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs)\n'+
 '    lineage_proof = binder.bind(c, ROOT, package, contract, abi, api, spec,\n'+
 '        native, source_plan, inputs, negation=negation)\n',
 "verify current neg bytes and source before historical admission");
 edit(s,'    signed_zero = derivations["signed_zero_extension"]\n',
 '    # The new layer proved all original cases and profiles complete; replay the old\n'+
 '    # historical assertions on those exact before-images, retaining each old gate.\n'+
 '    autograd = c.decode(negation["complete_parent_fixture"].encode("utf-8"))\n'+
 '    spec = c.decode(negation["complete_parent_profile"].encode("utf-8"))\n'+
 '    signed_zero = derivations["signed_zero_extension"]\n',
 "preserve full historical fixture and scope predicates without applying old census to new cases");
 edit(s,'        complete_original_lineage_and_current3908_binding=lineage_proof["admission"],\n',
 '        complete_original_lineage_and_current3908_binding=lineage_proof["admission"],\n'+
 '        complete_negation_source_admission=negation["admission"],\n',
 "explicit extra source admission without native qualification");
 end(s);
 s=begin(T+"getw_source_controls.py");
 edit(s,'    before_input = c.identity(c.canonical(inputs))\n',
 '    neg_guard = c.module(HERE / "neg_source.py", "public_autograd3908_getw_neg_source",\n'+
 '        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/neg_source.py"])\n'+
 '    negation = neg_guard.bind(c, ROOT, native, package, contract, abi, api, spec, {}, inputs)\n'+
 '    before_input = c.identity(c.canonical(inputs))\n',
 "bind the same full neg source layer before original getw controls");
 edit(s,'    proof = lineage.bind(c, ROOT, package, contract, abi, api, spec, native, plan, inputs)\n',
 '    proof = lineage.bind(c, ROOT, package, contract, abi, api, spec, native, plan, inputs,\n'+
 '        negation=negation)\n', "retain complete positive getw lineage with verified exact API beforeimages");
 edit(s,'        lambda: lineage.bind(c, ROOT, package, contract, shortened, api, spec, native, plan, inputs),\n',
 '        lambda: lineage.bind(c, ROOT, package, contract, shortened, api, spec, native, plan, inputs,\n'+
 '            negation=negation),\n', "retain precise325-site refusal after the same complete neg source admission");
 end(s);
 const ref=JSON.parse(parent[R+"source-contract.json"]),originalRef=JSON.parse(parent[R+"source-contract.json"]);
 ref.fixture=U.identity(files[T+"autograd-fixtures.json"]);
 for(const path of Object.keys(ref.complete_reference_files)){need(typeof files[path]==="string","complete reference output "+path);ref.complete_reference_files[path]=U.identity(files[path]);}
 ref.finite_population={...ref.finite_population,cases:40,actions:508,captures:277,native_host_only_boundaries:18};
 ref.negation_extension={source_only:true,complete_original32_cases_unchanged:true,additional_cases:8,additional_actions:100,additional_captures:57,exact_same_fixture:ref.fixture,
   actual_values_normalized:false,same_pinned_Torch_and_original_eleven_predicates:true,original_process_budgets_unchanged:true,native_executed:false,Torch_executed:false};
 need(equal(ref.complete_original_sources,originalRef.complete_original_sources)&&equal(ref.pinned_Torch,originalRef.pinned_Torch)&&equal(ref.reference_execution,originalRef.reference_execution)&&equal(ref.public_fields,originalRef.public_fields),"all original Torch provenance, fields and process rules");
 whole(R+"source-contract.json",json(ref),"complete reference fixture/importer pin cascade and finite population");
 const pkg=JSON.parse(parent[N+"package-contract.json"]);
 for(const rel of Object.keys(pkg.installed_package)){const path=N+"package/"+rel;if(path in files)pkg.installed_package[rel]=U.identity(files[path]);}
 pkg.planned_captures_per_image=277;pkg.planned_total_cases=40;pkg.planned_total_actions=508;
 pkg.application_gate_status="PENDING_ORIGINAL32_PLUS_NEG8_AND_BASELINE8_COMPLETE_CURRENT3908_GATE";
 pkg.negation_extension={source_extension:U.identity(input.complete_neg_extension),original32_cases_and8_baseline_retained:true,
   all_existing_Tensor_and_Runtime_methods_retained:true,additional_methods:["Tensor.neg","Tensor.__neg__","Runtime._neg"],
   exact_binary32_values_including_zero_signs:true,actual_native_or_reference_execution:false};
 whole(N+"package-contract.json",json(pkg),"complete installed API/profile pins and explicitly extended plan");
 whole(N+"README.md",input.complete_README,"document ordinary neg methods and actual pending qualification");
 whole(N+"INTEGRATION.md",input.complete_INTEGRATION,"document explicit neg and historical source layers");
 const lineage=JSON.parse(parent[N+"source-derivations.json"]);
 const priorKeys=Object.keys(lineage.current3908_integration.complete_file_rebindings);
 let changedRows=0;
 for(const [historic,row]of Object.entries(lineage.current3908_integration.complete_file_rebindings)){
  const path=row.path;
  if(path in files&&files[path]!==row.complete_current){
    need(row.complete_current===parent[path]&&equal(row.current_identity,U.identity(parent[path])),"new lineage begins at current exact file "+path);
    need(ledger[path],"whole edit ledger for lineage "+path);
    row.complete_edits.push(...ledger[path].complete_edits);
    row.complete_current=files[path];row.current_identity=U.identity(files[path]);changedRows++;
  }
 }
 need(equal(priorKeys,Object.keys(lineage.current3908_integration.complete_file_rebindings))&&priorKeys.length===21,"all original21 histories retained");
 lineage.negation_extension={source_extension:U.identity(input.complete_neg_extension),source_checker:U.identity(input.complete_neg_source),
   explicit_verified_beforeimages:true,complete_original32_and8_baseline_preserved:true,changed_current_history_rows:changedRows,actual_native_or_Torch_execution:false};
 whole(N+"source-derivations.json",json(lineage),"append exact neg stage to existing21 histories without replacing historical parent");
 const contract=JSON.parse(parent[N+"contract.json"]),oldContract=JSON.parse(parent[N+"contract.json"]);
 for(const path of Object.keys(contract.production_files))if(path in files)contract.production_files[path]=U.identity(files[path]);
 contract.production_files[N+"neg-extension.json"]=U.identity(input.complete_neg_extension);
 contract.production_files[T+"neg_source.py"]=U.identity(input.complete_neg_source);
 for(const rel of Object.keys(contract.installed_package)){const path=N+"package/"+rel;if(path in files)contract.installed_package[rel]=U.identity(files[path]);}
 contract.autograd_fixture=ref.fixture;contract.reference_contract=U.identity(files[R+"source-contract.json"]);contract.source_derivations=U.identity(files[N+"source-derivations.json"]);
 Object.assign(contract.planned_finite_application,{autograd_cases_per_side:40,fixture_actions_per_side:508,public_captures_per_side:277,host_only_rejections_per_side:18,appended_cases_per_side:24,
   source_scope:"CPU F32 rank0..4 creation/add/sum/mul/relu/neg and source-owned tracked public32 matmul; unchanged original public57/91/92/93 and canonical publication"});
 Object.assign(contract.planned_reference,{complete_cases:40,complete_actions:508,complete_captures:277,reference_contract:contract.reference_contract});
 contract.canonical_publication_scope.created_node_operations=newSpec.autograd_contract.created_node_operations;
 contract.negation_extension={source_only:true,source_extension:U.identity(input.complete_neg_extension),source_checker:U.identity(input.complete_neg_source),
   complete_original32_cases_preserved:true,complete_original8_baseline_preserved:true,additional_cases:8,additional_actions:100,additional_captures:57,additional_host_refusals:2,
   native_command:[3,6],actual_forward:"trans64_2448_previous_unary -> native_f32_negative_preserve",
   first_order_F32_only:true,unchanged_Owner_and_HIA:true,all_existing_methods_unchanged:true,cache_matmul_and_retain_grad_domain_unchanged:true,
   original_native_refusals_and_resource_limits_unchanged:true,actual_raw_values_and_zero_signs_preserved:true,
   metadata_failure_releases_new_result_without_replacing_primary_exception:true,native_executed:false,Torch_executed:false,numeric_qualified:false};
 for(const k of ["unchanged_native_limits","unchanged_public_frame_limits","planned_original_baseline","planned_original_builds","planned_complete_execution","complete_original_dtype_files","dependency_checkouts"])
  need(equal(contract[k],oldContract[k]),"all original obligation retained: "+k);
 whole(N+"contract.json",json(contract),"complete production pin cascade and only extended finite neg plan");
 s=begin(W);
 const matches=[...s.raw.matchAll(/^(\s*)pins = (\{.*\})$/gm)].filter(m=>N+"contract.json" in JSON.parse(m[2]));need(matches.length===1,"one complete frontend workflow source pin dictionary");const match=matches[0];
 const oldPins=JSON.parse(match[2]),nextPins={...oldPins};
 for(const [path,pin]of Object.entries(contract.production_files)){
   if(path in oldPins||path===N+"neg-extension.json"||path===T+"neg_source.py")nextPins[path]=pin;
 }
 need(N+"contract.json" in oldPins,"workflow whole contract bound");nextPins[N+"contract.json"]=U.identity(files[N+"contract.json"]);
 for(const path of Object.keys(oldPins)){if(path in files&&path!==W)nextPins[path]=U.identity(files[path]);}
 edit(s,match[0],match[1]+"pins = "+JSON.stringify(nextPins),"same complete workflow with exact full neg source pins");
 end(s);
 const planned={cases_per_side:40,actions_per_side:508,captures_per_side:277,baseline_cases_per_side:8,original_native_refusals_per_side:6,host_rejections_per_side:18,neg_case_increment:8,neg_action_increment:100,neg_capture_increment:57};
 return{files,complete_file_derivations:ledger,complete_production_roster:Object.entries(files).map(([path,raw])=>({path,...U.identity(raw)})),
   schema:"heptatorch.public.neg-complete-integration-source.v1",status:"PASS_COMPLETE_NEG_SOURCE_DERIVATION_ONLY",
   planned_population:planned,unchanged_21_history_names:priorKeys,changed_history_rows:changedRows,
   native_executed:false,Torch_executed:false,CPython_executed:false,workflow_dispatched:false,refs_written:false};
}