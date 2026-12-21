function deriveTrainingAdmission(I,U,G){
 const checks=[],rows=[];
 function need(ok,label){checks.push({label,passed:!!ok});if(!ok)throw Error(label);}
 function id(raw){return {blob_sha:G(raw,U),...U.identity(raw)};}
 function textPin(raw){return {...id(raw),complete_utf8:raw};}
 function edit(label,before,fn){
   let raw=before;const edits=[];
   const one=(b,a)=>{const at=raw.indexOf(b);need(at>=0&&raw.indexOf(b,at+b.length)<0,label+" exact edit "+edits.length);
      edits.push({ordinal:edits.length,offset:at,before:b,after:a});raw=raw.slice(0,at)+a+raw.slice(at+b.length);};
   const every=(b,a)=>{let count=0,at=raw.indexOf(b);while(at>=0){edits.push({ordinal:edits.length,offset:at,before:b,after:a});raw=raw.slice(0,at)+a+raw.slice(at+b.length);count++;at=raw.indexOf(b,at+a.length);}need(count>0,label+" complete token "+b);};
   fn(one,every);let inverse=raw;
   for(const e of [...edits].reverse()){need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,label+" whole inverse coordinate "+e.ordinal);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}
   need(inverse===before,label+" complete inverse");rows.push({label,before:textPin(before),after:textPin(raw),complete_edits:edits,complete_inverse:inverse});return raw;
 }
 const M=JSON.parse(I.gate_map),N=JSON.parse(I.native_contract),oldSpec=JSON.parse(I.F64_spec),typedSpec=JSON.parse(I.typed_spec);
 need(M.source.bytes===13070319&&M.source.sha256==="611b4dbf98bfe91db3c6cf91607b2b8c25431b058cef689564eb57a293002dea","exact final3960 source");
 need(JSON.stringify(M.source)===JSON.stringify(N.candidate_source)&&N.profile===M.native_profile&&N.source_population.external_calls===31812&&N.source_population.qualification_only_external_calls===31819,"final source/native/count interface");
 need(JSON.stringify(id(I.native_contract))===JSON.stringify({blob_sha:M.native_contract.blob_sha,bytes:M.native_contract.bytes,sha256:M.native_contract.sha256}),"whole native contract");
 const common=M.native_files.find(x=>x.name==="common.py");
 const admit=edit("complete typed3924 admission to unified3960",I.typed_admit,(one,every)=>{
   one('_COMMON = {"bytes":4805,"sha256":"8657e7c114301d78d996a84d1c1818d910703900ec2f27759a544279a21e3a3a"}','_COMMON = '+JSON.stringify({bytes:common.bytes,sha256:common.sha256}));
   one('_SOURCE = {"bytes": 12902812, "sha256": "9136f23b20da81992e818de62dfcdf10f571e57423786666c23b72c282a81e44"}','_SOURCE = '+JSON.stringify(M.source));
   every('own3924','unified3960');every('main3908_optimizer_typed_native_v1',M.native_namespace.split("/").pop());
   every('heptatorch.main3908.optimizer-typed-state-native.v1','heptatorch.main3908.unified-training-native.v1');
   every('main3908-optimizer-typed-state-v1',M.native_profile);
   every('heptatorch.optimizer3924.typed-state.lowlevel-actual-gate.v1',M.actual_native_gate.schema);
   every('PASS_OPTIMIZER_TYPED3924_LOWLEVEL_NATIVE_GATE_ONLY',M.actual_native_gate.status);
   every('PASS_OPTIMIZER_TYPED3924_TWO_COLD_AND_OWNED_ENTRY_PREPARATION',M.actual_native_gate.build_status);
   every('heptatorch.optimizer3924.typed-state.public-native-admission.v1','heptatorch.training-unified.public-native-admission.v1');
   one('spec["source_population"]["candidate_core_functions"] == 3924','spec["source_population"]["candidate_core_functions"] == 3960');
   every('32639','31812');every('32646','31819');every('43729','44405');
   one('and spec["source_population"]["qualification_only_external_calls"] == 31819,',
       'and spec["source_population"]["qualification_only_external_calls"] == 31819\n'
       +'           and spec["source_population"]["all_calls"] == 44405\n'
       +'           and spec["source_population"]["native_defined_functions"] == 3988\n'
       +'           and spec["source_population"]["global_exports"] == 3971\n'
       +'           and spec["source_population"]["objects"] == 64\n'
       +'           and spec["packing_limits"] == {"functions":256,"blocks":2560,"instructions":8192}\n'
       +'           and spec["packing_strategy"] == '+JSON.stringify(N.packing_strategy).replaceAll(':false',':False').replaceAll(':true',':True')+',');
   one('Module_application_qualified=False, Optimizer_application_qualified=False,','Module_application_qualified=False, Optimizer_application_qualified=False,\n        Training_application_qualified=False,');
 });
 const backend=edit("typed optimizer bridge same Owner exact3960 admission",I.typed_backend,(one,every)=>{
   one('_SOURCE = {"bytes":12902812,"sha256":"9136f23b20da81992e818de62dfcdf10f571e57423786666c23b72c282a81e44"}','_SOURCE = '+JSON.stringify(M.source));
   every('public-tensor-optimizer-typed-main3908-v1','public-tensor-training-main3908-v1');
   every('main3908-optimizer-typed-state-v1',M.native_profile);
   every('qualified3924','qualified3960');every('complete3924','complete3960');
   every('32639','31812');every('43729','44405');
 });
 const spec=JSON.parse(I.F64_spec);
 spec.schema="heptatorch.public.training3960.source-spec.v1";spec.profile=M.native_profile;
 spec.source=M.source;spec.native_variant="main3908-unified3960-typed-training";spec.native_image=null;
 spec.native_contract_template={path:"profiles/training-native-source-contract.json",identity:U.identity(I.native_contract)};
 spec.helper_sources.admit={path:"_training_admit.py",identity:U.identity(admit)};
 spec.scope.optimizer=typedSpec.scope.optimizer;
 spec.scope.F32_cumsum={opcode:193,rank_min:0,rank_max:4,forward_and_AD:true,native_kind:63290,actual_qualification:null};
 spec.scope.F64_view_clone={view_opcode:17,clone_opcode:18,clone_scope:"canonical contiguous F32/F64 only; noncontiguous default preserve-format is explicitly unsupported",independent_clone_Storage_Version:true,source_metadata_unchanged:true,whole_general_DAG_qualified:false};
 spec.scope.shared_training={Module_Parameter_optimizer_same_Runtime_Owner:true,old_populations:[30,70,30],new_cases:5,per_case_float32_default_with_restore:true,Python_tensor_arithmetic:false,actual_qualification:null};
 spec.legacy_packing_heuristic={functions:65,blocks:1000,instructions:3600,applies_to_this_profile:false,old_profiles_unchanged:true};
 spec.original_limits={...oldSpec.original_limits,compiler_signatures_per_object:256,compiler_blocks_per_function:256,compiler_blocks_per_object:2560,packing_functions:256,packing_blocks:2560,packing_instructions:8192};
 spec.packing_strategy=N.packing_strategy;
 spec.new_population={...M.counts,probe_all_calls:44413,probe_external_calls:31819};
 spec.qualification={...oldSpec.qualification,actual_Cumsum_Torch:null,actual_general_F64_view_clone:null,actual_same_Owner_training:null,full_training:false};
 spec.optimizer_public_profile="public-tensor-training-main3908-v1";
 spec.optimizer_sources={...typedSpec.optimizer_sources,"_optimizer/runtime.py":U.identity(backend)};
 spec.optimizer_source_ready=typedSpec.optimizer_source_ready;
 spec.publication={own_HIA:"d9b366b2e3e14c6db4710030c27ae385fefd6ceb",typed_public:"a526586f21d02ef85657b8ad6c90446462fbe78a",F64_Linear_SOURCE:"52b908cb27bd42928312982387f6b16f38fb5e3e",Cumsum_component:"c8a2e07bdc0b3ed08bca9626dbcf722e5d2d902a",old_native_result_inherited:false};
 spec.complete_lowlevel_interface={path:"tools/public_tensor_training_main3908_v1/basis/unified-source-native-interface.json",...id(I.gate_map)};
 const specRaw=JSON.stringify(spec,null,2)+"\n";
 rows.push({label:"complete F64 source-spec explicit unified successor",before:textPin(I.F64_spec),after:textPin(specRaw),complete_edits:[{ordinal:0,offset:0,before:I.F64_spec,after:specRaw}],complete_inverse:I.F64_spec});
 const runtime=edit("complete Runtime admission binding after functional fixes",I.runtime,(one,every)=>{
   one('The independently admitted3940 image adds genuine binary64 affine and uniform to','The independently admitted3960 image binds typed optimizers, binary64 affine, view/clone and cumsum to');
   one('_SPEC = {"bytes":8759,"sha256":"44ed4d57cfa35c79d212ae4f6af3f84307dbe3d3d6179b481b2e51721b59033c"}','_SPEC = '+JSON.stringify(U.identity(specRaw)));
   every('profiles/linear-f64-source-spec.json','profiles/training-source-spec.json');
   every('heptatorch.public.linear3940.source-spec.v1',spec.schema);every('main3908-linear-f64-v1',spec.profile);
   every('main3908-exp-state60200-optimizer60201-60202-linear-f64',spec.native_variant);
   one('{"bytes":12949240,"sha256":"57c6f82f5d37173390b78842afaad9b675126d27440973e196266aa21a9b2e35"}',JSON.stringify(M.source));
   every('own3940','unified3960');
   every('profiles/linear-f64-runtime.json','profiles/training-runtime.json');
   every('heptatorch.public.linear3940.runtime-profile.v1','heptatorch.public.training3960.runtime-profile.v1');
   every('heptatorch.public.linear3940.activation.v1','heptatorch.public.training3960.activation.v1');
   every('ADMITTED_OWN3940_LOWLEVEL_MODULE_OPTIMIZER_UNEXECUTED','ADMITTED_UNIFIED3960_LOWLEVEL_TRAINING_UNEXECUTED');
   every('public-tensor-optimizer-main3908-v1','public-tensor-training-main3908-v1');
   every('heptatorch.linear3940.public-native-admission.v1','heptatorch.training-unified.public-native-admission.v1');
   every('32758','31812');every('43937','44405');
   one('and self._proof["Optimizer_application_qualified"] is False','and self._proof["Optimizer_application_qualified"] is False\n              and self._proof["Training_application_qualified"] is False');
 });
 const pending={schema:"heptatorch.public.training3960.runtime-profile.v1",profile:spec.profile,spec:U.identity(specRaw),activation:null,native:null};
 const outputs={admit,backend,spec:specRaw,runtime,pending:JSON.stringify(pending,null,2)+"\n",native_template:I.native_contract};
 need(!runtime.includes('linear3940')&&!runtime.includes('linear-f64-source-spec')&&!runtime.includes('own3940'),"no live old image admission identity");
 need(!backend.includes('32639')&&!backend.includes('43729')&&!backend.includes('3924'),"optimizer bridge exact new counts");
 need(spec.source_only===true&&spec.qualification.full_training===false&&pending.activation===null,"source package grants no image or training qualification");
 need(spec.optimizer_sources["_optimizer/runtime.py"].sha256===U.identity(backend).sha256&&spec.helper_sources.admit.identity.sha256===U.identity(admit).sha256,"exact dependency cascade");
 return {schema:"heptatorch.training-unified.complete-admission-derivation.v1",status:"PASS_COMPLETE_SOURCE_BINDING_ONLY",outputs,identities:Object.fromEntries(Object.entries(outputs).map(([k,v])=>[k,id(v)])),complete_rows:rows,complete_checks:checks,actual_Python:false,actual_native:false,actual_Torch:false};
}