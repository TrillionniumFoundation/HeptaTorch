function predictIndependentEnvironmentDerivation(X) {
 const V=X.V,enc=X.encoded,need=(x,m)=>{if(!x)throw Error(m)},clone=x=>JSON.parse(JSON.stringify(x));
 const frozen=JSON.parse(X.frozen),config=JSON.parse(X.config),payload=JSON.parse(X.payload),intent=JSON.parse(X.intent),environment=JSON.parse(X.environment);
 const oldRequest=frozen.original_source_request,cp=p=>({bytes:p.bytes,sha256:p.sha256,git_blob_sha1:p.git_blob_sha1});
 need(intent.request_canonical_sha256===frozen.original_request_canonical_sha256&&V.canonical(intent.request)===V.canonical(oldRequest),"whole original v3 request");
 need(oldRequest.stdin===X.config&&frozen.product_revision==="dual-closure-v3","original product v3");
 const compatibility=environment.runtime.compatibility;
 need(V.sha256(enc(compatibility))===environment.runtime.compatibility_sha256,"entire exact compatibility");
 need(V.sha256(X.stdlib)===compatibility.stdlib_sha256,"entire exact stdlib");
 const pythonSHA=environment.runtime.python.identity.sha256,pythonPath=environment.runtime.python.resolved_path;
 const oldController=payload.auxiliary_files["source-controller.py"].text,oldDerivation=payload.auxiliary_files["source-controller-derivation.json"].text;
 const controllerPath=frozen.original_four_C.find(r=>r.kind==="controller").path;
 need(V.canonical(oldRequest.args)===V.canonical(["-I","-S","-B",controllerPath,V.sha256(X.config)]),"original real file entry");
 const edit={before:'read(Path(sys.executable),"4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d")',after:'read(Path(sys.executable),"'+pythonSHA+'")'};
 function apply(s,edits,reverse=false){for(const e of reverse?[...edits].reverse():edits){const a=reverse?e.after:e.before,b=reverse?e.before:e.after;need(s.split(a).length===2,"unique entire module inverse");s=s.replace(a,b);}return s;}
 const controller=apply(oldController,[edit]);need(apply(controller,[edit],true)===oldController,"whole environment inverse");
 const derivation=JSON.parse(oldDerivation);need(derivation.after_text===oldController&&apply(derivation.before_text,derivation.edits)===oldController&&apply(oldController,derivation.edits,true)===derivation.before_text,"entire original ancestry");
 const dd=clone(derivation);dd.after_text=controller;dd.after=V.pin(controller);dd.edits.push(edit);
 dd.independent_CI_environment={actual_witness:V.pin(X.environment),actual_runtime_compatibility_sha256:environment.runtime.compatibility_sha256,controller_before:V.pin(oldController),controller_after:V.pin(controller),complete_environment_edit:edit,original_H_replayed:false,original_functional_assertions_changed:false,production261_changed:false};
 const ddText=enc(dd);need(apply(dd.before_text,dd.edits)===controller&&apply(controller,dd.edits,true)===derivation.before_text,"entire composed ancestry");
 const dp=clone(payload);
 for(const [name,s]of [["source-controller.py",controller],["source-controller-derivation.json",ddText]])dp.auxiliary_files[name]={...dp.auxiliary_files[name],text:s,...V.pin(s)};
 need(V.canonical(dp.inline_files)===V.canonical(payload.inline_files),"all product sources unchanged");
 const changed=Object.keys(payload.auxiliary_files).filter(n=>V.canonical(payload.auxiliary_files[n])!==V.canonical(dp.auxiliary_files[n])).sort();
 need(V.canonical(changed)===V.canonical(["source-controller-derivation.json","source-controller.py"]),"only environment auxiliary2");
 const dpText=enc(dp);need(V.utf8(dpText).length<=4194304,"original payload gate");
 const dc=clone(config);Object.assign(dc.materialization,V.pin(dpText));
 const dcText=enc(dc);need(V.utf8(dcText).length<=1048576,"original config bound");
 const command={schema:"heptatorch.own1565.independent-ci-source-command.v1",executable:pythonPath,args:["-I","-S","-B",controllerPath,V.sha256(dcText)],cwd:"/home/qq/heptatorch-work/20261210-96be4b2d",stdin:dcText,env:{},timeout_seconds:600,cpu_quota_percent:100,memory_max_bytes:4294967296,authority:"GitHub Actions process evidence; never an ai395 H SDK",original_request_canonical_sha256:frozen.original_request_canonical_sha256};
 const files={"frozen-original-inputs.json":X.frozen,"original/source-config.json":X.config,"original/source-payload.json":X.payload,"original/exact-source-intent.json":X.intent,"original/source-controller.py":oldController,"original/source-controller-derivation.json":oldDerivation,"actual-environment.json":X.environment,"actual-python-stdlib.json":X.stdlib,"derived/source-controller.py":controller,"derived/source-controller-derivation.json":ddText,"derived/source-config.json":dcText,"derived/source-payload.json":dpText,"derived/source-command.json":enc(command)};
 const manifest=Object.fromEntries(Object.entries(files).map(([n,s])=>[n,{...V.pin(s),mode:384}]));
 const result={schema:"heptatorch.own1565.independent-ci-environment-derivation.v2",product_revision:"dual-closure-v3",product_v2_to_v3_already_applied:true,manifest_identity_scope:"content and mode only; current physical metadata is captured by the stage runner",status:"DERIVED_SOURCE_NOT_EXECUTED",files:manifest,generator:V.pin(X.generator),original_controller_edit:edit,actual_environment:V.pin(X.environment),runtime_compatibility_sha256:environment.runtime.compatibility_sha256,production_source_files:261,production_source_changes:0,copy_inputs:231,inline_inputs:30,auxiliary_files:9,allowed_auxiliary_changes:changed,permitted_config_fields:["materialization.bytes","materialization.sha256","materialization.git_blob_sha1"],permitted_command_differences:["executable","args[4]","stdin"],whole_original_parent_inverse:true,fixed_limits:frozen.limits,source_counts:frozen.source_counts,cold_budget:frozen.cold_budget,actual_CI_SOURCE:null,actual_CI_cold:null,actual_CI_native:null,original_ai395_qualification_transferred:false};
 const resultText=enc(result);files["derivation.json"]=resultText;
 return {files,result,result_text:resultText,summary:{scope:"offline full byte generation only, no Python or product execution",derivation:V.pin(resultText),payload:V.pin(dpText),controller:V.pin(controller),source_config:V.pin(dcText),command:V.pin(files["derived/source-command.json"]),original_file_entry_preserved:true,only_environment_controller_edit:edit,complete_ancestor_inverse:true,product_sources_unchanged:261,auxiliary_changes:changed,original_limits:frozen.limits}};
}