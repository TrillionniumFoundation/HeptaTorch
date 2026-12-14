function buildClosureSourcePackage(V,P,oldCfg,oldRequest,oldIntent,core){
 const clone=x=>JSON.parse(JSON.stringify(x)),need=(x,m)=>{if(!x)throw Error(m)},row=(s,mode=420)=>({...V.pin(s),mode,text:s}),pin=s=>V.pin(s);
 const B="/home/qq/heptatorch-work/20261210-96be4b2d",C=B+"/continuation-inputs";
 const paths={controller:C+"/run-scope-overlap-view-vjp1565-complete-source-v3.py",derivation:C+"/run-scope-overlap-view-vjp1565-complete-source-v3-derivation.json",payload:C+"/scope-overlap-view-vjp1565-complete-source-payload-v3.json",intent:C+"/scope-overlap-view-vjp1565-complete-source-intent-v3.json"};
 const pay=clone(P);
 pay.schema="heptatorch.overlap-view-vjp1565.complete-source-payload.v3";
 pay.inline_files["project.py"]=row(core.project);
 pay.inline_files["composition.json"]=row(V.js(core.composition));
 pay.inline_files["project-derivation.json"]=row(V.js(core.project_full_derivation));
 const priorReadme=P.inline_files["README.md"].text;
 const readme=priorReadme.replaceAll(oldCfg.package_directory,core.Q).replaceAll(oldCfg.output,core.O)+"\n## Closure gate correction after original 19c10 failure\n\nOriginal 19c10 reached compose_static and failed because its tensor root was checked against the command-root denominator141. This independent SOURCE v3 preserves every HIA byte and all original files. It validates the complete92 tensor functions and141 command functions separately, including each full body identity, every direct-call edge and multiplicity, the same two external helpers, and the49 command-only dependencies. The original1312-defined/3-external delegation assertion and all previous source/identity/parser gates remain intact. All actual SOURCE/cold/native/reference fields remain UNBOUND. Original1987d historical UNKNOWN/future fence and19c10 FAILED1 are preserved; this is not a retry of either key.\n";
 pay.inline_files["README.md"]=row(readme);
 const contract=JSON.parse(P.inline_files["source-contract.json"].text);
 contract.planned_namespace=core.Q;contract.planned_output=core.O;
 for(const [n,r]of Object.entries(pay.inline_files))if(n!=="source-contract.json"){
  need(Object.hasOwn(contract.local_inputs,n),"existing contract member "+n);
  contract.local_inputs[n]=r.sha256;need(contract.local_modes[n]===r.mode,"source mode unchanged "+n);
 }
 contract.exact_closure_manifest=pin(V.js(core.closure_manifest));
 contract.exact_closure_scope={tensor_root:"rankn_overlap_view_vjp_tensor",tensor_defined:92,command_root:"rankn_overlap_view_vjp_command",command_defined:141,command_only_defined:49,external:["round_bf16","round_f16"],all_body_identities_and_direct_call_multiplicities_required:true,delegation_defined:1312,delegation_external:["rng_unit64","round_bf16","round_f16"]};
 pay.inline_files["source-contract.json"]=row(V.js(contract));
 const build=JSON.parse(P.auxiliary_files["source-build-contract.json"].text);
 build.schema="heptatorch.overlap-view-vjp1565.source-build-contract.v3";build.planned_source_namespace=core.Q;build.planned_source_output=core.O;build.source_contract_sha256=pay.inline_files["source-contract.json"].sha256;
 build.exact_closure_scope=clone(contract.exact_closure_scope);build.exact_closure_manifest=clone(contract.exact_closure_manifest);
 pay.auxiliary_files["source-build-contract.json"]=row(V.js(build));
 const oldController=P.auxiliary_files["source-controller.py"].text;
 const pairs=[
 [oldCfg.output,core.O],[oldCfg.package_directory,core.Q],
 [C+"/scope-overlap-view-vjp1565-complete-source-payload-v2.json",paths.payload],
 [C+"/run-scope-overlap-view-vjp1565-complete-source-v2.py",paths.controller],
 [C+"/run-scope-overlap-view-vjp1565-complete-source-v2-derivation.json",paths.derivation],
 [oldCfg.source_contract_sha256,pay.inline_files["source-contract.json"].sha256],
 [oldCfg.source_build_contract_sha256,pay.auxiliary_files["source-build-contract.json"].sha256],
 ["heptatorch.overlap-view-vjp1565.source-preparation-config.v2","heptatorch.overlap-view-vjp1565.source-preparation-config.v3"],
 ["heptatorch.overlap-view-vjp1565.complete-source-payload.v2","heptatorch.overlap-view-vjp1565.complete-source-payload.v3"],
 ["heptatorch.overlap-view-vjp1565.source-admission-result.v2","heptatorch.overlap-view-vjp1565.source-admission-result.v3"],
 ['source_local_inputs=260,source_modes_all_exact=True','source_local_inputs=260,source_modes_all_exact=True,operation_data_path_defined_functions=proof["operation_data_path_defined_functions"],command_path_defined_functions=proof["command_path_defined_functions"],complete_delegation_defined_functions=proof["complete_delegation_defined_functions"]']
 ];
 let controller=oldController;const literalEdits=[];
 for(const [before,after]of pairs){need(controller.split(before).length===2,"unique controller literal "+before);controller=controller.replace(before,after);literalEdits.push({before,after});}
 const fs=s=>{const a=[...s.matchAll(/^def (\w+)\(/gm)];return Object.fromEntries(a.map((x,i)=>[x[1],s.slice(x.index,i+1<a.length?a[i+1].index:s.length)]));},of=fs(oldController),nf=fs(controller);
 need(V.canonical(Object.keys(of))===V.canonical(Object.keys(nf))&&V.canonical(Object.keys(of).filter(n=>of[n]!==nf[n]))==='["main"]',"same ten helpers; only main changes");
 const cd=JSON.parse(P.auxiliary_files["source-controller-derivation.json"].text);
 const controllerIncrement={schema:"scope.source19c10-to-v3-controller-whole-increment.v1",before:pin(oldController),after:pin(controller),before_text:oldController,after_text:controller,edits:literalEdits,unchanged_functions:Object.keys(of).filter(n=>n!=="main"),changed_functions:["main"],functional_candidate_unchanged:true};
 cd.schema="heptatorch.overlap1565.complete-controller-derivation.v3";cd.after=pin(controller);cd.after_text=controller;cd.edits.push(...literalEdits);cd.retained_failed19c10_controller=pin(oldController);cd.request_still_unsubmitted=true;
 pay.auxiliary_files["source-controller.py"]=row(controller);pay.auxiliary_files["source-controller-derivation.json"]=row(V.js(cd));
 need(Object.keys(pay.inline_files).length===30&&Object.keys(pay.auxiliary_files).length===9,"39 payload rows preserved");
 const payload=V.js(pay);need(V.utf8(payload).length<=4194304,"original payload4MiB limit");
 const cfg=clone(oldCfg);cfg.output=core.O;cfg.package_directory=core.Q;cfg.schema="heptatorch.overlap-view-vjp1565.source-preparation-config.v3";cfg.source_contract_sha256=pay.inline_files["source-contract.json"].sha256;cfg.source_build_contract_sha256=pay.auxiliary_files["source-build-contract.json"].sha256;cfg.materialization={...pin(payload),mode:384,path:paths.payload};
 const stdin=V.js(cfg);need(V.utf8(stdin).length<=1048576,"original stdin limit");
 const request=clone(oldRequest);request.args=["-I","-S","-B",paths.controller,V.sha256(stdin)];request.stdin=stdin;request.idempotency_key="scope-overlap-view-vjp1565-complete-source-after19c10-exact-closures-v3";
 const requestInverse={schema:"scope.actual19c10-to-exact92and141-SOURCE-request.v1",before:clone(oldRequest),after:clone(request),edits:["args","stdin","idempotency_key"].map(k=>({path:[k],before:oldRequest[k],after:request[k]})),before_canonical_sha256:V.sha256(V.canonical(oldRequest)),after_canonical_sha256:V.sha256(V.canonical(request)),all_other_fields_unchanged:true,Session_timeout_seconds:120};
 const rawFiles={controller,derivation:V.js(cd),payload};
 const inputs=Object.entries(rawFiles).map(([kind,s])=>({kind,path:paths[kind],...pin(s),mode:384,nlink:1,expected_version:"absent",physical_version:null}));
 const intent={schema:"heptatorch.overlap-view-vjp1565.exact-SOURCE-v3-after19c10.v1",status:"REVIEW_ONLY_NO_C_NO_H",request,request_canonical_sha256:requestInverse.after_canonical_sha256,Session_timeout_seconds:120,original_actual19c10_H:{bytes:125656,sha256:"f0343ebc5f95899e693b043b5788695f0950f567c4d66913540e67a88a23df02",git_blob_sha1:"1a281c8ab3628728d823c13de7490edbb06aee55"},original19c10_ROOT_failure:{bytes:3829,sha256:"9651c9ae91e9e97b24a68ee9e5adce9618c9e31e8f0f01d68163688a5c06eeeb",git_blob_sha1:"8594bb06e1916600f2ad67dfd3cde04bc709a00b"},original19c10_failure_capsule:{bytes:272456,sha256:"026f40e608157764dc1292821bdc4b080fd9d7e2bb9c2f6e11501feed5f12216",git_blob_sha1:"7389530e1714222db9b8722eac8b197026e8c710"},original1987d_history:"UNKNOWN, future fenced; no replay",request_inverse:pin(V.js(requestInverse)),inputs,metadata_intent_planned_path:paths.intent,metadata_intent_used_by_SOURCE_runtime:false,self_hash_in_this_intent:false,source_contract:pin(pay.inline_files["source-contract.json"].text),build_contract:pin(pay.auxiliary_files["source-build-contract.json"].text),candidate:clone(oldIntent.candidate),source_scope:clone(oldIntent.source_scope),exact_closure_scope:clone(contract.exact_closure_scope),exact_closure_manifest:clone(contract.exact_closure_manifest),actual_PARENT_SOURCE:clone(oldIntent.actual_PARENT_SOURCE),output_boundary:{source_namespace:core.Q,output:core.O,full_report_and_all15_declared_outputs_required:true,all_original_Q_O_C_preserved:true,new_sources_only_create_if_absent:true},identity_order:["unchanged231 copies plus new30 leaves","source contract excluding own hash","build contract","controller","controller inverse","payload","stdin","external intent","external four-C plan"],actual_SOURCE:null,actual_cold:null,actual_ELF:null,actual_native:null,actual_reference:null,remote_H_authorized:false,execution_started:false,automatic_retry:false,conditions_before_execution:{ROOT_exact_approval:null,fourC_complete_positive_info_and_same_version_readback:null,original_Python_fresh_identity:null,new_Q_O_explicit_absence:null},failure_policy:"Preserve all original inputs/output and full first/terminal/pages. No automatic retry, rollback, key replacement or qualification transfer."};
 const intentText=V.js(intent);rawFiles.intent=intentText;
 const materialization={schema:"scope.own1565-v3-four-new-C-plan.v1",expected_absent:true,required_mode:384,required_nlink:1,whole_readback_required:true,chunk_limit:65536,files:Object.entries(rawFiles).map(([kind,s])=>({kind,path:paths[kind],...pin(s),mode:384,nlink:1,expected_version:"absent",text:s})),no_H_authorization:true};
 return {paths,core,source_contract:contract,build_contract:build,payload_object:pay,payload,controller,controller_derivation:cd,controller_increment:controllerIncrement,config:cfg,stdin,request,request_inverse:requestInverse,intent,intent_text:intentText,fourC:materialization};
}
