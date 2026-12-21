async function generatePublicLoanIdentity3997(input,readComplete,H){
 const checks=[],reads=[],cache=new Map(),outputs=[],derivations=[];
 function need(ok,label){checks.push({label,passed:!!ok});if(!ok)throw Error(label);}
 const clone=x=>JSON.parse(JSON.stringify(x)),pair=p=>({bytes:p.bytes,sha256:p.sha256}),id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 function equal(a,b){if(a===b)return true;if(a===null||b===null||typeof a!==typeof b)return false;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>equal(v,b[i]));if(typeof a==="object"){const x=Object.keys(a).sort(),y=Object.keys(b).sort();return equal(x,y)&&x.every(k=>equal(a[k],b[k]));}return false;}
 const json=v=>JSON.stringify(v,null,2)+"\n";
 function py(v){if(v===null)return "None";if(v===true)return "True";if(v===false)return "False";if(typeof v==="string"||typeof v==="number")return JSON.stringify(v);if(Array.isArray(v))return "["+v.map(py).join(",")+"]";return "{"+Object.entries(v).map(([k,x])=>py(k)+":"+py(x)).join(",")+"}";}
 async function whole(pin){need(pin&&typeof pin.path==="string","physical input locator");if(cache.has(pin.blob_sha))return cache.get(pin.blob_sha);const raw=await readComplete(pin);need(typeof raw==="string"&&equal(H.identity(raw),id(pin)),"complete input "+pin.path);cache.set(pin.blob_sha,raw);reads.push({pin:clone(pin),complete_identity:H.identity(raw)});return raw;}
 function output(role,path,raw){const pin={path,...H.identity(raw)};outputs.push({role,pin,complete_utf8:raw});return pin;}
 const oldRaw=await whole(input.parent_public),I=JSON.parse(oldRaw),M=JSON.parse(await whole(input.loan_map));
 const S=JSON.parse(await whole(M.source_contract)),newNativeRaw=await whole(M.native_contract),N=JSON.parse(newNativeRaw);
 const oldNativeRaw=await whole(I.native_template),N0=JSON.parse(oldNativeRaw);
 need(I.schema==="heptatorch.training-unified.source-contract.v1"&&I.native_execution_enabled===false&&I.actual_native_qualification===null,"whole original unqualified installation declaration");
 need(equal(M.source,S.source)&&equal(M.source,N.candidate_source)&&equal(N.source_contract,M.source_contract),"complete new SOURCE/native same-source interface");
 need(S.complete_counts.core_functions===3997&&S.complete_counts.objects===64&&N.strict_external_call_limit===32768&&S.complete_counts.external_calls<32768&&S.qualification_only_counts.external_calls<32768,"original3997 hard budgets");
 need(equal(S.packing_strategy,N.packing_strategy)&&equal(S.complete_counts,M.complete_counts)&&equal(S.qualification_only_counts,M.qualification_only_counts),"complete final SOURCE layout and counts");
 need(equal(pair(M.MSE_component),I.f64_mse_reductions.function_component)&&equal(I.f64_mse_mean.function_component,I.f64_mse_reductions.function_component),"original mathematical component distinct from loan ABI repair");
 const pub="tools/public_tensor_training_f64_mse_reductions_v1",tests="tests/public_tensor_training_f64_mse_reductions_v1",pre=input.evidence_prefix;
 const oldPins=I.installed_package,oldBodies={},newPins={},history={},historyRows=[];
 const names=["heptatorch/_training_admit.py","heptatorch/_optimizer/runtime.py","heptatorch/tensors.py","heptatorch/profiles/training-source-spec.json","heptatorch/profiles/training-runtime.json","heptatorch/profiles/training-native-source-contract.json"];
 for(const name of names){oldBodies[name]=await whole(oldPins[name]);const original=clone(oldPins[name]),physical={...id(original),path:pre+"/history/R4/package/"+name};history[original.path]={original,physical};historyRows.push({role:"unchanged_original_R4_history",pin:physical});}
 function derived(name,raw,extra){const before={...clone(oldPins[name]),complete_utf8:oldBodies[name]},pin=output("loan_package_identity",oldPins[name].path,raw);newPins[name]=pin;derivations.push({name,before,after:{...pin,complete_utf8:raw},...extra});return pin;}
 function literal(name,edits){let raw=oldBodies[name],actual=[];for(const e of edits){if(e.before===e.after)continue;const count=e.occurrences??1;need(raw.split(e.before).length-1===count,"literal forward "+name+" "+e.label);raw=raw.split(e.before).join(e.after);actual.push({...e,occurrences:count});}let inverse=raw;for(const e of [...actual].reverse()){need(inverse.split(e.after).length-1===e.occurrences,"literal inverse "+name+" "+e.label);inverse=inverse.split(e.after).join(e.before);}need(inverse===oldBodies[name],"whole original literal inverse "+name);return derived(name,raw,{method:"literal",literal_edits:actual,whole_forward:true,whole_inverse:true});}
 function data(name,changes){const before=oldBodies[name],value=JSON.parse(before);need(json(value)===before,"original JSON writer "+name);const edits=[];for(const [path,after]of changes){let parent=value;for(const k of path.slice(0,-1)){need(parent&&typeof parent==="object"&&k in parent,"existing JSON parent");parent=parent[k];}const key=path.at(-1);need(key in parent,"existing JSON field "+path.join("."));const old=clone(parent[key]);if(equal(old,after))continue;parent[key]=clone(after);edits.push({path,before:old,after:clone(after)});}const raw=json(value),inverse=clone(value);for(const e of [...edits].reverse()){let parent=inverse;for(const k of e.path.slice(0,-1))parent=parent[k];need(equal(parent[e.path.at(-1)],e.after),"exact JSON inverse");parent[e.path.at(-1)]=clone(e.before);}need(json(inverse)===before,"whole original JSON inverse "+name);return {pin:derived(name,raw,{method:"JSON-fields",field_edits:edits,whole_forward:true,whole_inverse:true}),value};}
 const newRoot=M.native_contract.path.slice(0,M.native_contract.path.lastIndexOf("/")),oldRoot=I.native_contract.path.slice(0,I.native_contract.path.lastIndexOf("/"));
 literal("heptatorch/_training_admit.py",[
  {label:"exact native common",before:"_COMMON = "+py(pair(N0.local_inputs["common.py"])),after:"_COMMON = "+py(pair(N.local_inputs["common.py"]))},
  {label:"exact loan source",before:"_SOURCE = "+py(I.candidate_source),after:"_SOURCE = "+py(M.source)},
  {label:"native source namespace",before:JSON.stringify(oldRoot),after:JSON.stringify(newRoot)},
  {label:"native schema",before:JSON.stringify(N0.schema),after:JSON.stringify(N.schema)},
  {label:"native profile",before:JSON.stringify(N0.profile),after:JSON.stringify(N.profile)},
  {label:"complete strict packing",before:'and spec["packing_strategy"] == '+py(N0.packing_strategy)+",",after:'and spec["packing_strategy"] == '+py(N.packing_strategy)+","}
 ]);
 literal("heptatorch/_optimizer/runtime.py",[
  {label:"exact loan source",before:"_SOURCE = "+py(I.candidate_source),after:"_SOURCE = "+py(M.source)},
  {label:"same-image optimizer profile",before:JSON.stringify(N0.profile),after:JSON.stringify(N.profile)}
 ]);
 const template=derived("heptatorch/profiles/training-native-source-contract.json",newNativeRaw,{method:"whole-native-template-copy",before_source:clone(I.native_contract),after_source:clone(M.native_contract),whole_forward:true,whole_inverse:true});
 const spec0=JSON.parse(oldBodies["heptatorch/profiles/training-source-spec.json"]),optim=clone(spec0.optimizer_sources),helpers=clone(spec0.helper_sources);
 helpers.admit.identity=pair(newPins["heptatorch/_training_admit.py"]);optim["_optimizer/runtime.py"]=pair(newPins["heptatorch/_optimizer/runtime.py"]);
 const publication=clone(spec0.publication);publication.previous_own_HIA=publication.own_HIA;publication.own_HIA=null;publication.own_MSE_source_contract=clone(M.source_contract);publication.single_mutbuf_SOURCE={complete_interface:clone(input.loan_map),source_interface:clone(M.source_interface),authored_component:clone(M.single_mutbuf_component),original_mathematical_component:clone(M.MSE_component),publication_commit_not_claimed:true,actual_native_qualification_transferred:false};
 const newPopulation={...clone(M.complete_counts),probe_all_calls:M.qualification_only_counts.all_calls,probe_external_calls:M.qualification_only_counts.external_calls};
 const spec=data("heptatorch/profiles/training-source-spec.json",[
  [["source"],M.source],[["profile"],N.profile],[["native_contract_template"],{...clone(spec0.native_contract_template),identity:pair(template)}],
  [["helper_sources"],helpers],[["optimizer_sources"],optim],[["new_population"],newPopulation],[["packing_strategy"],N.packing_strategy],
  [["complete_lowlevel_interface"],input.loan_map],[["publication"],publication],
  [["f64_mse_mean"],{...clone(spec0.f64_mse_mean),source:clone(M.source)}],
  [["f64_mse_reductions"],{...clone(spec0.f64_mse_reductions),source:clone(M.source)}]
 ]);
 literal("heptatorch/tensors.py",[
  {label:"complete new Spec",before:"_SPEC = "+py(pair(oldPins["heptatorch/profiles/training-source-spec.json"])),after:"_SPEC = "+py(pair(spec.pin))},
  {label:"exact loan profile",before:JSON.stringify(N0.profile),after:JSON.stringify(N.profile)},
  {label:"exact source in actual loader",before:'spec["source"] == '+py(I.candidate_source),after:'spec["source"] == '+py(M.source)}
 ]);
 data("heptatorch/profiles/training-runtime.json",[[["profile"],N.profile],[["spec"],pair(spec.pin)]]);
 need(derivations.length===6,"six complete package identities");
 const installPath=pub+"/install.py",oldInstallPin={path:installPath,...clone(I.production_files[installPath])},oldInstallRaw=await whole(oldInstallPin);
 const installBefore=JSON.stringify(oldRoot+"/contract.json"),installAfter=JSON.stringify(newRoot+"/contract.json");
 need(oldInstallRaw.split(installBefore).length-1===1,"one original installer active native path");
 const installRaw=oldInstallRaw.replace(installBefore,installAfter);
 need(installRaw.split(installAfter).length-1===1&&installRaw.replace(installAfter,installBefore)===oldInstallRaw,"whole original installer inverse");
 const installerPin=output("loan_installer_identity",installPath,installRaw);
 const installerHistory={...id(oldInstallPin),path:pre+"/history/R4/install.py"};
 history[installPath]={original:clone(oldInstallPin),physical:installerHistory};
 historyRows.push({role:"original_R4_installer",pin:installerHistory});
 derivations.push({name:"install.py",before:{...oldInstallPin,complete_utf8:oldInstallRaw},after:{...installerPin,complete_utf8:installRaw},method:"literal",literal_edits:[{label:"exact current active native contract path",before:installBefore,after:installAfter,occurrences:1}],whole_forward:true,whole_inverse:true});
 need(derivations.length===7,"six package bodies and exact installer path successor");
 const parentPublic={...id(input.parent_public),path:pre+"/history/R4/public-contract.json"},parentChecker={...id(input.parent_checker),path:pre+"/history/R4/check_installation_source.py"};
 historyRows.push({role:"original_R4_public_declaration",pin:parentPublic},{role:"original_R4_source_checker",pin:parentChecker});
 const packet={schema:"heptatorch.public3997.loan-identity-successor.v1",status:"SOURCE_ONLY",parent_public_contract:parentPublic,parent_source_checker:parentChecker,
  source_before:clone(I.source_contract),source_after:clone(M.source_contract),native_before:clone(I.native_contract),native_after:clone(M.native_contract),map_before:clone(I.source_native_consumer_map),map_after:clone(input.loan_map),
  complete_original_afterimages:history,complete_files:derivations,actual_CPython:false,actual_native:false,actual_Torch:false,mathematical_component:clone(M.MSE_component),single_mutbuf_component:clone(M.single_mutbuf_component),old_source_qualification_transferred:false};
 const packetPin=output("complete_package_identity_inverse",pre+"/complete-seven-source-loan-identity-successor.json",json(packet));
 const oldChecker=await whole(input.parent_checker),helper=await whole(input.history_functions);let checker=oldChecker;const checkerEdits=[];
 function edit(before,after,label,count=1){if(before===after)return;need(checker.split(before).length-1===count,"checker forward "+label);checker=checker.split(before).join(after);checkerEdits.push({label,before,after,occurrences:count});}
 const begin=checker.indexOf("SOURCE = "),end=checker.indexOf('PARENT_CONTRACT_SHA = ',begin);need(begin>=0&&end>begin,"complete actual checker constants");
 edit(checker.slice(begin,end),"SOURCE = "+py(M.source)+"\nCOUNTS = "+py(M.complete_counts)+"\nPROBE = "+py(M.qualification_only_counts)+"\n","current SOURCE/count declarations");
 edit(JSON.stringify(N0.profile),JSON.stringify(N.profile),"strict new native profile");
 edit("def check(args):\n",helper+"\ndef check(args):\n","explicit historical inverse layer");
 const oldBlock='        packet = C.decode(read(inputs, public["installation_derivation"]))\n        derivations = replay_R2(inputs, public, packet)\n        dependency_packet = C.decode(read(inputs, public["public_identity_successor"]))\n        dependency_derivations = replay_reference_identity_successor(inputs, public, dependency_packet)\n';
 const newBlock='        loan_packet = C.decode(read(inputs, public["loan_identity_successor"]))\n        ancestor, historical, old_package, old_native, historical_reads = load_loan_ancestor(inputs, public, loan_packet)\n        packet = C.decode(read(historical, ancestor["installation_derivation"]))\n        derivations = replay_R2(historical, ancestor, packet)\n        dependency_packet = C.decode(read(historical, ancestor["public_identity_successor"]))\n        dependency_derivations = replay_reference_identity_successor(historical, ancestor, dependency_packet)\n        loan_derivations = replay_loan_identity_successor(inputs, public, loan_packet, ancestor, historical)\n';
 edit(oldBlock,newBlock,"all prior inverses read exact original body aliases");
 edit("        negative_controls = regression_controls(package, public, native, parent)\n","        negative_controls = regression_controls(old_package, ancestor, old_native, parent)\n        current_negative_controls = loan_binding_controls(package, public, native, ancestor)\n","original refusals plus exact current package");
 edit('        binding = check_bindings(package, public, native)\n','        binding = check_bindings(package, public, native)\n        installer_raw = read(inputs, public["production_files"][PUBLIC + "/install.py"])\n        report["complete_installer_native_path"] = check_installer_native_path(installer_raw, public)\n        report["complete_installer_path_refusal"] = installer_native_path_controls(installer_raw, public, ancestor)\n',"actual installer path and exact original refusal");
 edit("            complete_reference_identity_successor=dependency_derivations,\n","            complete_reference_identity_successor=dependency_derivations,\n            complete_loan_identity_successor=loan_derivations,\n            complete_historical_source_reads=historical_reads,\n            complete_loan_binding_refusals=current_negative_controls,\n","complete old/new SOURCE report fields");
 let inverse=checker;for(const e of [...checkerEdits].reverse()){need(inverse.split(e.after).length-1===e.occurrences,"checker inverse "+e.label);inverse=inverse.split(e.after).join(e.before);}need(inverse===oldChecker,"entire original a2f checker");
 const checkerPin=output("current_SOURCE_checker",input.parent_checker.path,checker),C=clone(I);
 C.candidate_source=clone(M.source);C.source_population=clone(M.complete_counts);C.qualification_only_counts=clone(M.qualification_only_counts);C.packing_strategy=clone(N.packing_strategy);C.runtime_source_profile=N.profile;
 C.source_native_consumer_map=clone(input.loan_map);C.complete_lowlevel_interface=clone(M.source_interface);C.source_contract=clone(M.source_contract);C.native_contract=clone(M.native_contract);C.native_template=clone(template);C.runtime_source=clone(newPins["heptatorch/tensors.py"]);C.optimizer_sources=optim;
 for(const [name,pin]of Object.entries(newPins)){C.installed_package[name]=clone(pin);C.production_files[pin.path]=clone(pin);}
 C.production_files[installerPin.path]=installerPin;C.production_files[checkerPin.path]=checkerPin;C.f64_mse_mean=clone(spec.value.f64_mse_mean);C.f64_mse_reductions=clone(spec.value.f64_mse_reductions);
 C.source_parents={...clone(I.source_parents),prior3997_source:clone(I.source_parents.current3997_source),current3997_source:clone(M.source_interface),published_pre_loan_public_installation:parentPublic,original_pre_loan_SOURCE_checker:parentChecker,single_mutbuf_component:clone(M.single_mutbuf_component)};
 C.loan_identity_successor=packetPin;C.loan_original_afterimages=history;
 for(const pin of [input.loan_map,M.source_contract,M.source_interface,M.single_mutbuf_component,input.history_functions,packetPin,...historyRows.map(x=>x.pin)])C.basis_files[pin.path]=clone(pin);
 need(!(M.native_contract.path in C.basis_files),"active canonical native is never a fixed SOURCE input");
 C.current_SOURCE_interface={...clone(I.current_SOURCE_interface),checker:checkerPin,complete_pre_loan_source_history:true,complete_loan_identity_successor:packetPin,current_loan_binding_refusals:2,current_installer_path_refusals:1,complete_installer_active_path_AST_required:true};
 const contractPin=output("current_public_installation_contract",input.parent_public.path,json(C));
 let workflow=await whole(input.parent_workflow);const wfBefore=workflow,wfEdits=[];
 function we(before,after,label,n=1){need(workflow.split(before).length-1===n,"workflow exact "+label);workflow=workflow.split(before).join(after);wfEdits.push({label,before,after,occurrences:n});}
 we(input.parent_public.sha256,contractPin.sha256,"public declaration",2);we(input.parent_checker.sha256,checkerPin.sha256,"SOURCE checker");
 we("      - tools/current_runtime/main3908_unified_f64_mse_reduction_native_v1/**\n","      - tools/current_runtime/main3908_unified_f64_mse_reduction_native_v1/**\n      - tools/current_runtime/main3908_unified_f64_mse_reduction_loan_v1/**\n      - tools/current_runtime/main3908_unified_f64_mse_reduction_loan_native_v1/**\n","new dependency triggers");
 let wi=workflow;for(const e of [...wfEdits].reverse()){need(wi.split(e.after).length-1===e.occurrences,"workflow inverse "+e.label);wi=wi.split(e.after).join(e.before);}need(wi===wfBefore,"whole original three-step workflow");
 const workflowPin=output("current_SOURCE_workflow",input.parent_workflow.path,workflow);
 const consumerProof={schema:"heptatorch.public3997.loan-consumer-complete-inverse.v1",checker:{before:{...clone(input.parent_checker),complete_utf8:oldChecker},after:{...checkerPin,complete_utf8:checker},literal_edits:checkerEdits,whole_forward:true,whole_inverse:true},public_contract:{before:{...clone(input.parent_public),complete_utf8:oldRaw},after:{...contractPin,complete_utf8:json(C)},complete_original_preserved:true,strict_native_template_not_active_SOURCE:true},workflow:{before:{...clone(input.parent_workflow),complete_utf8:wfBefore},after:{...workflowPin,complete_utf8:workflow},literal_edits:wfEdits,whole_forward:true,whole_inverse:true},actual_CPython:false,actual_native:false};
 const consumerProofPin=output("complete_consumer_inverse",pre+"/complete-public-checker-workflow-inverse.json",json(consumerProof));
 return {schema:"heptatorch.public3997.loan-identity-generation.v1",status:"PASS_COMPLETE_IDENTITY_DERIVATION_SOURCE_ONLY",checks,assertions:checks.length,complete_input_reads:reads,outputs,history_aliases:historyRows,public_contract:contractPin,checker:checkerPin,workflow:workflowPin,package_identity_inverse:packetPin,consumer_inverse:consumerProofPin,production:[...Object.values(newPins),installerPin,checkerPin,contractPin,workflowPin],unchanged_package_names:Object.keys(oldPins).filter(n=>!names.includes(n)),original_R2_and_reference_history_unchanged:true,actual_CPython:false,actual_native:false,actual_Torch:false};
}
