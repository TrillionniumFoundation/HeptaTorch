function createMsePublicBindingCore(U,G) {
 const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const pin=(path,raw)=>({path,...identity(raw)});
 function py(x){if(x===null)return "None";if(x===true)return "True";if(x===false)return "False";if(typeof x==="number")return String(x);if(typeof x==="string")return JSON.stringify(x);if(Array.isArray(x))return "["+x.map(py).join(",")+"]";return "{"+Object.entries(x).map(([k,v])=>py(k)+":"+py(v)).join(",")+"}";}
 return {generate(input) {
  const checks=[],outputs={},ledgers=[];
  const need=(x,label)=>{checks.push({label,pass:!!x});if(!x)throw Error(label);};
  for(const [role,row] of Object.entries(input.whole_sources)){need(typeof row.raw==="string","whole input "+role);need(JSON.stringify(identity(row.raw))===JSON.stringify({blob_sha:row.pin.blob_sha,bytes:row.pin.bytes,sha256:row.pin.sha256}),"input identity "+role);}
  const raw=role=>input.whole_sources[role].raw;
  const C=JSON.parse(raw("native_contract")),M=JSON.parse(raw("native_interface")),oldContract=JSON.parse(raw("parent_contract"));
  need(C.candidate_source.bytes===13219091&&C.candidate_source.sha256==="af33a965d94e5757474dcc3d7c523d9b8066f699be9efd10f6551329c08f6e54","exact new source");
  need(C.source_population.candidate_core_functions===3991&&C.source_population.native_defined_functions===4019&&C.source_population.global_exports===4002&&C.source_population.external_calls===32313&&C.source_population.qualification_only_external_calls===32320,"complete new source counts");
  need(C.strict_external_call_limit===32768&&C.original_source_object_stack_limits.objects===64&&C.native_execution_enabled===false&&C.actual_source_qualification===null&&C.actual_native_image===null,"original limits and unqualified immutable template");
  need(C.MSE_profile.lanes===4&&C.MSE_profile.threads===1&&C.MSE_profile.public_lane_argument===false&&C.MSE_profile.kind===63292,"immutable compiled numerical profile");
  const oldT="public_tensor_training_f64_cumsum_main3908_v1",newT="public_tensor_training_f64_mse_main3908_v1",T="tools/"+newT+"/",Q="tests/"+newT+"/";
  function derive(role,before,path,action){let value=before;const edits=[];
   const edit=(from,to,label)=>{const i=value.indexOf(from);need(i>=0&&value.indexOf(from,i+from.length)<0,"unique "+role+" "+label);edits.push({label,offset:i,before:from,after:to});value=value.slice(0,i)+to+value.slice(i+from.length);};
   const all=(from,to,label)=>{const n=value.split(from).length-1;need(n>0,"present "+role+" "+label);for(let k=0;k<n;k++){const i=value.indexOf(from);edits.push({label:label+" "+k,offset:i,before:from,after:to});value=value.slice(0,i)+to+value.slice(i+from.length);}};
   action({edit,all,line:(re,to,label)=>{const m=value.match(re);need(!!m,"line "+label);edit(m[0],to,label);},get:()=>value});
   let inverse=value;for(const e of edits.slice().reverse()){need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"exact reverse coordinate "+role);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}
   need(inverse===before,"whole inverse "+role);
   outputs[role]={pin:pin(path,value),raw:value};ledgers.push({role,path,before:identity(before),after:identity(value),complete_before:before,complete_after:value,edits,whole_inverse:true});return outputs[role];
  }
  derive("admit",raw("parent_admit"),T+"package/heptatorch/_training_admit.py",d=>{
   d.line(/^_COMMON = .+$/m,"_COMMON = "+JSON.stringify(U.identity(raw("native_common"))),"common");
   d.line(/^_SOURCE = .+$/m,"_SOURCE = "+JSON.stringify(C.candidate_source),"source");
   d.all("main3908_unified_f64_cumsum_native_v1","main3908_unified_f64_mse_mean_native_v1","namespace");
   d.all("heptatorch.main3908.unified-f64-cumsum-native.v1",C.schema,"schema");
   d.all("main3908-unified-f64-cumsum-native-v1",C.profile,"profile");
   d.edit('["candidate_core_functions"] == 3963','["candidate_core_functions"] == 3991',"core");
   d.edit('["native_defined_functions"] == 3991','["native_defined_functions"] == 4019',"native");
   d.edit('["global_exports"] == 3974','["global_exports"] == 4002',"exports");
   d.all("31933","32313","main ELF");d.all("31940","32320","probe ELF");d.all("44529","44969","calls");
   d.edit(d.get().match(/and spec\["packing_strategy"\] == [^\n]+/)[0],'and spec["packing_strategy"] == '+py(C.packing_strategy)+',',"whole exact packing");
   d.all("unified3963","unified3991","current labels");d.all("UNIFIED3963","UNIFIED3991","current statuses");
  });
  derive("optimizer_backend",raw("parent_backend"),T+"package/heptatorch/_optimizer/runtime.py",d=>{
   d.line(/^_SOURCE = .+$/m,"_SOURCE = "+JSON.stringify(C.candidate_source),"source");
   d.all("public-tensor-training-f64-cumsum-main3908-v1","public-tensor-training-f64-mse-main3908-v1","public profile");
   d.all("main3908-unified-f64-cumsum-native-v1",C.profile,"native profile");
   d.all("31933","32313","ELF");d.all("44529","44969","calls");d.all("3963","3991","labels");
  });
  derive("common",raw("parent_common"),Q+"common.py",d=>d.all(oldT,newT,"namespace"));
  const beforeSpec=JSON.parse(raw("parent_spec")),S=JSON.parse(raw("parent_spec"));
  Object.assign(S,{schema:"heptatorch.public.training3991.source-spec.v1",profile:C.profile,source:C.candidate_source,native_variant:"main3908-unified3991-mse-training",optimizer_public_profile:"public-tensor-training-f64-mse-main3908-v1",packing_strategy:C.packing_strategy});
  S.native_contract_template.identity=U.identity(raw("native_contract"));S.helper_sources.admit.identity=U.identity(outputs.admit.raw);
  S.optimizer_sources["_optimizer/runtime.py"]=U.identity(outputs.optimizer_backend.raw);
  S.new_population={...M.complete_counts,probe_all_calls:M.qualification_only_counts.all_calls,probe_external_calls:M.qualification_only_counts.external_calls};
  S.publication={...S.publication,previous_own_HIA:S.publication.own_HIA,own_HIA:M.source_publication,own_MSE_source_contract:M.source_contract,old_native_result_inherited:false};
  S.complete_lowlevel_interface={...input.whole_sources.native_interface.pin,path:T+"basis/unified-source-native-interface.json"};
  S.f64_mse_mean={schema:"heptatorch.f64-mse.mean-profile.v1",source:C.candidate_source,function_component:{bytes:C.MSE_component.bytes,sha256:C.MSE_component.sha256},profile_id:C.MSE_profile.name,effective_sum_lanes:4,reference_threads:1,opcode:16,node_kind:63292,public_wire_lane_argument:false};
  S.scope.F64_MSE_mean={opcode:16,node_kind:63292,reduction:"mean",dtype:"F64",rank_min:0,rank_max:4,shape:"same shape; no broadcasting",layout:"canonical contiguous operands",same_Runtime_Owner:true,both_parent_gradient_edges:true,aliases_and_shared_parameters:"native Saved/partial queue",forward_sum:"fixed serial AVX2 lane4 ILP4 cascade then division",backward:"separate norm*(self-target)*grad for each parent in fixed operand order",public_lane_argument:false,actual_qualification:null};
  S.qualification.actual_F64_MSE_Torch=null;S.qualification.actual_shared_Parameter_MSE_training=null;
  const specRaw=JSON.stringify(S,null,2)+"\n";
  outputs.source_spec={pin:pin(T+"package/heptatorch/profiles/training-source-spec.json",specRaw),raw:specRaw};
  ledgers.push({role:"source_spec",path:outputs.source_spec.pin.path,before:identity(raw("parent_spec")),after:identity(specRaw),complete_before:raw("parent_spec"),complete_after:specRaw,changed_fields:Object.keys(S).filter(k=>JSON.stringify(S[k])!==JSON.stringify(beforeSpec[k])),whole_before_retained:true});
  derive("runtime",raw("functional_runtime"),T+"package/heptatorch/tensors.py",d=>{
   d.line(/^_SPEC = .+$/m,"_SPEC = "+JSON.stringify(U.identity(specRaw)),"complete spec");
   d.all("main3908-unified-f64-cumsum-native-v1",C.profile,"native profile");
   d.all("main3908-unified3963-typed-training","main3908-unified3991-mse-training","native variant");
   d.all('{"bytes":13100707,"sha256":"7729af053de2f949baa366ad06850ef50208f27b7327e7d95d3f674c2413a008"}',JSON.stringify(C.candidate_source),"whole source");
   d.all("training3963","training3991","schema");d.all("UNIFIED3963","UNIFIED3991","status");
   d.all("unified3963","unified3991","source labels");d.all("admitted3963","admitted3991","header");
   d.all("public-tensor-training-f64-cumsum-main3908-v1",S.optimizer_public_profile,"optimizer public profile");
   d.all("31933","32313","ELF");d.all("44529","44969","calls");
  });
  const pending={schema:"heptatorch.public.training3991.runtime-profile.v1",profile:C.profile,spec:U.identity(specRaw),activation:null,native:null};
  const pendingRaw=JSON.stringify(pending,null,2)+"\n";
  outputs.pending_profile={pin:pin(T+"package/heptatorch/profiles/training-runtime.json",pendingRaw),raw:pendingRaw};
  ledgers.push({role:"pending_profile",path:outputs.pending_profile.pin.path,before:identity(raw("parent_pending")),after:identity(pendingRaw),complete_before:raw("parent_pending"),complete_after:pendingRaw,whole_before_retained:true});
  derive("installer",raw("parent_installer"),T+"install.py",d=>{
   d.all(oldT,newT,"public namespace");d.all("main3908_unified_f64_cumsum_native_v1","main3908_unified_f64_mse_mean_native_v1","native namespace");
   d.all(U.identity(raw("parent_common")).sha256,U.identity(outputs.common.raw).sha256,"complete common");
   d.all("training3963","training3991","activation schema");d.all("UNIFIED3963","UNIFIED3991","activation status");d.all("unified3963","unified3991","labels");
   d.all("31933","32313","ELF");d.all("44529","44969","calls");
  });
  derive("native_observer_wire",raw("functional_native_observer"),Q+"native_observer.py",d=>{
   d.edit('    fact = runtime._metadata(value)\n    raw = value.to_bytes()\n','    first_frame = runtime._session.frames + 1\n    fact = runtime._metadata(value)\n    raw = value.to_bytes()\n    last_frame = runtime._session.frames\n',"wire interval");
   d.edit('                  complete_native_metadata=fact)\n','                  complete_native_metadata=fact,\n                  complete_native_wire=dict(owner_root=str(runtime._journal),\n                      tensor_identity=str(value._handle),\n                      query_first_frame=first_frame, query_last_frame=last_frame))\n',"complete wire coordinates");
   d.edit("    _need(_observe(runtime, source) == before[\"input\"]\n          and _observe(runtime, target) == before[\"target\"],\n          \"MSE forward leaves both complete source observations unchanged\")\n","    after = dict(input=_observe(runtime, source), target=_observe(runtime, target))\n    for name in (\"input\", \"target\"):\n        _need({key: value for key, value in after[name].items() if key != \"complete_native_wire\"}\n              == {key: value for key, value in before[name].items() if key != \"complete_native_wire\"},\n              \"MSE forward leaves complete source values and metadata unchanged\")\n","exact content and complete wire retention 0");
   d.edit("                  input_is_target=target is source, mutation=None, backward_error=None)\n","                  input_is_target=target is source, mutation=None, backward_error=None,\n                  native_source_stability=dict(complete_after=after))\n","exact content and complete wire retention 1");
  });
  derive("mse_readback_wire",raw("functional_mse_reader"),Q+"readback.py",d=>d.edit('omitted={"complete_native_metadata","native_default_before","native_default_after"}','omitted={"complete_native_metadata","complete_native_wire","native_source_stability","native_default_before","native_default_after"}',"only independently verified wire envelope"));
  derive("shared_reference_profile",raw("functional_reference_profile"),Q+"shared_reference_profile.py",d=>{
   d.all("collect_profiled_reference(","collect_profiled_shared_reference(","separate entry");
   d.edit('        if (result.get("complete") is not True\n                or len(result.get("complete_observations",())) != 21\n                or result.get("num_threads") != 1\n                or result.get("torch_git_version") != FIXED_GIT):\n            raise ValueError("entire fixed21 reference observer failed")','        if (result.get("complete") is not True\n                or result.get("schema") != "heptatorch.f64-mse.shared-linear-observation.v1"\n                or result.get("complete_population") != population\n                or population.get("case_count") != 1\n                or len(result.get("complete_observation",{}).get("complete_steps",())) != 2\n                or result.get("original_fixed21_changed") is not False\n                or torch.get_num_threads() != 1\n                or torch.version.git_version != FIXED_GIT):\n            raise ValueError("entire separate shared-Parameter reference observer failed")',"separate one-case terminal");
   d.all("heptatorch.f64-mse.profiled-reference.v1","heptatorch.f64-mse.profiled-shared-reference.v1","schema");
   d.edit('"""Bind the unchanged fixed21 Torch observer to the declared x86 sum profile."""','"""Apply the same strict profile to the separate shared-Parameter addendum."""',"scope");
  });
  need(outputs.runtime.raw.includes(raw("functional_runtime").slice(raw("functional_runtime").indexOf("    def mse_loss("),raw("functional_runtime").indexOf("\n    def ",raw("functional_runtime").indexOf("    def mse_loss(")+1))),"complete numerical MSE method unchanged by installation bindings");
  need(S.native_image===null&&S.old_image_qualification_transferred===false&&pending.activation===null&&pending.native===null,"public installation remains disabled");
  return JSON.stringify({schema:"heptatorch.f64-mse.public-binding-core-source.v1",source_only:true,checks,check_count:checks.length,complete_input_pins:Object.fromEntries(Object.entries(input.whole_sources).map(([k,v])=>[k,v.pin])),outputs,ledgers,qualification:{actual_CPython:false,actual_native:false,actual_Torch:false,old_image_qualification_transferred:false}},null,2)+"\n";
 }};
}
