function deriveOptimizerCandidateBinding(input,readWhole,H){
 const checks=[];function need(v,m){if(!v)throw Error(m);checks.push(m);}
 function read(p){const raw=readWhole(p),got=H.identity(raw);need(["bytes","sha256","blob_sha"].every(k=>got[k]===p[k]),"whole input "+p.path);return raw;}
 function replace(raw,before,after,label){
  const at=raw.indexOf(before);need(at>=0&&raw.indexOf(before,at+1)<0,"unique "+label);
  const out=raw.slice(0,at)+after+raw.slice(at+before.length);
  need(out.slice(at,at+after.length)===after,"complete after "+label);
  const back=out.slice(0,at)+before+out.slice(at+after.length);
  need(back===raw,"whole inverse "+label);
  return {edit:{before,after,offset_in_current_before_bytes:H.utf8(raw.slice(0,at)).length},complete_before:raw,complete_after:out,complete_restored:back};
 }
 const loader=read(input.loading_candidate),original=read(input.loading_before),lc=JSON.parse(read(input.loading_component));
 need(lc.complete_before===original&&lc.complete_after===loader&&lc.complete_restored===original&&lc.edits.length===4,"exact original four-method loading component");
 const spec=read(input.spec_before),runtime=read(input.runtime_before),S=JSON.parse(spec);
 need(JSON.stringify(S.optimizer_sources["_optimizer/loading.py"])===JSON.stringify({bytes:input.loading_before.bytes,sha256:input.loading_before.sha256}),"old full loading source pin");
 const oldFragment='"_optimizer/loading.py": {\n      "bytes": '+input.loading_before.bytes+',\n      "sha256": "'+input.loading_before.sha256+'"\n    }';
 const newFragment='"_optimizer/loading.py": {\n      "bytes": '+input.loading_candidate.bytes+',\n      "sha256": "'+input.loading_candidate.sha256+'"\n    }';
 const sr=replace(spec,oldFragment,newFragment,"source spec loading pin");
 const restored=JSON.parse(sr.complete_after);restored.optimizer_sources["_optimizer/loading.py"]=S.optimizer_sources["_optimizer/loading.py"];
 need(JSON.stringify(restored)===JSON.stringify(S),"all other complete spec fields retained");
 const specPin={path:input.output_spec,...H.identity(sr.complete_after)};
 const oldLine='_SPEC = {"bytes":'+input.spec_before.bytes+',"sha256":"'+input.spec_before.sha256+'"}';
 const newLine='_SPEC = {"bytes":'+specPin.bytes+',"sha256":"'+specPin.sha256+'"}';
 const tr=replace(runtime,oldLine,newLine,"Runtime source-spec literal");
 const runtimePin={path:input.output_runtime,...H.identity(tr.complete_after)};
 const component={schema:"heptatorch.optimizer.typed-load.isolated-binding-component.v1",
  status:"SOURCE_BINDING_ONLY_ACTUAL_OPTIMIZER_UNEXECUTED",
  loading_before:input.loading_before,loading_candidate:input.loading_candidate,loading_component:input.loading_component,
  files:[{role:"source_spec",before_pin:input.spec_before,after_pin:specPin,...sr},{role:"runtime",before_pin:input.runtime_before,after_pin:runtimePin,...tr}],
  exact_changed_installed_paths:["heptatorch/_optimizer/loading.py","heptatorch/profiles/training-source-spec.json","heptatorch/tensors.py","heptatorch/profiles/training-runtime.json"],
  functional_source_changed:["heptatorch/_optimizer/loading.py"],
  identity_only_source_changed:["heptatorch/profiles/training-source-spec.json","heptatorch/tensors.py","heptatorch/profiles/training-runtime.json"],
  dynamic_active_profile:{complete_original_required:true,only_field:"spec",before:{bytes:input.spec_before.bytes,sha256:input.spec_before.sha256},after:{bytes:specPin.bytes,sha256:specPin.sha256},whole_semantic_inverse_required:true,complete_activation_preserved:true,complete_native_identity_preserved:true,original_complete_admission_preserved:true},
  original_Runtime_methods_changed:false,original_optimizer_runtime_changed:false,
  canonical_installation_modified:false,candidate_optimizer_qualified:false,
  actual_CPython:false,actual_native:false,actual_Torch:false};
 return {schema:"heptatorch.optimizer.typed-load.binding-generation-return.v1",checks,
  outputs:[{path:specPin.path,pin:specPin,raw:sr.complete_after},{path:runtimePin.path,pin:runtimePin,raw:tr.complete_after},
  {path:input.output_component,raw:JSON.stringify(component,null,2)+"\n"}]};
}