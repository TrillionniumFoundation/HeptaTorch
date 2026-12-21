function createMsePublicContractBuilder(U,G) {
  const TOOLS="tools/public_tensor_training_f64_mse_main3908_v1";
  const TESTS="tests/public_tensor_training_f64_mse_main3908_v1";
  const OLD_TOOLS="tools/public_tensor_training_f64_cumsum_main3908_v1";
  const OLD_TESTS="tests/public_tensor_training_f64_cumsum_main3908_v1";
  const clone=v=>JSON.parse(JSON.stringify(v));
  const canonical=v=>v===undefined?undefined:Array.isArray(v)?v.map(canonical):(v!==null&&typeof v==="object")?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
  const eq=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
  function pinOnly(p){return {path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
  function id(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
  function norm(p) {
    if(!p||typeof p.path!=="string"||p.path.startsWith("/")||p.path.includes("\\")||p.path.split("/").some(x=>!x||x==="."||x==="..")||
       !/^[0-9a-f]{40}$/.test(p.blob_sha)||!Number.isSafeInteger(p.bytes)||p.bytes<0||!/^[0-9a-f]{64}$/.test(p.sha256))
      throw Error("exact normalized physical source pin");
    return pinOnly(p);
  }
  async function build(fixed,readWhole,capture) {
    const checks=[],seen=new Map(),raws=new Map();
    const need=(ok,label)=>{checks.push({label,passed:!!ok});if(!ok)throw Error(label);};
    async function read(p,role){
      p=norm(p);let raw=raws.get(p.blob_sha);
      if(raw===undefined){raw=await readWhole(p,role);need(typeof raw==="string","whole UTF8 SOURCE "+role);
        const actual={blob_sha:G(raw,U),...U.identity(raw)};
        need(eq(actual,id(p)),"whole identity "+role);raws.set(p.blob_sha,raw);}
      else need(eq({blob_sha:G(raw,U),...U.identity(raw)},id(p)),"exact reused source "+role);
      need(!seen.has(p.path)||eq(seen.get(p.path),p),"unique physical path "+p.path);seen.set(p.path,p);return raw;
    }
    const parentRaw=await read(fixed.parent_contract,"original public3963 contract"),P=JSON.parse(parentRaw),C=clone(P);
    const I=JSON.parse(await read(fixed.native_interface,"complete own3991 interface"));
    const S=JSON.parse(await read(fixed.source_spec,"complete current installed source spec"));
    const N=JSON.parse(await read(I.native_contract,"complete immutable native template"));
    const H=JSON.parse(await read(fixed.historical_source_map,"complete historical map"));
    const GM=JSON.parse(await read(fixed.cumsum_gate_interface,"complete independent126 interface"));
    const hm=H.complete_sources;
    need(P.schema==="heptatorch.training-unified.source-contract.v1"&&P.source_population.core_functions===3963,"exact original public schema");
    need(I.complete_counts.core_functions===3991&&I.complete_counts.native_definitions===4019&&I.complete_counts.global_exports===4002&&
      I.complete_counts.all_calls===44969&&I.complete_counts.external_calls===32313&&I.complete_counts.objects===64,"exact complete3991 main census");
    need(I.qualification_only_counts.all_calls===44977&&I.qualification_only_counts.external_calls===32320&&
      I.qualification_only_counts.objects===64,"exact separate probe census");
    const source={bytes:I.source.bytes,sha256:I.source.sha256};
    need(eq(source,S.source)&&eq(source,N.candidate_source),"same immutable source across interface/spec/native template");
    need(eq(S.packing_strategy,I.packing_strategy)&&eq(N.packing_strategy,I.packing_strategy),"same explicit packing and original hard limits");
    need(N.native_execution_enabled===false&&N.actual_source_qualification===null&&S.source_only===true&&S.native_image===null,
      "source declarations grant no actual image");
    need(eq(GM.required_current_image.source_contract,I.source_contract)&&eq(GM.required_current_image.native_contract,I.native_contract)&&
      eq(GM.required_current_image.source,source)&&eq(GM.required_current_image.source_spec_identity,id(fixed.source_spec)),
      "126 interface binds the same complete current declarations");
    need(GM.schema_image_binding==="heptatorch.cumsum-typed3991.exact-image-binding.v1"&&
      GM.binding_status==="EXACT_NEW_IMAGE_BINDING_REQUIRES_ACTUAL_ADMISSION","independent126 exact binding schema");
    need(Object.keys(hm).length===90&&H.source_count===90,"all90 historical current and unchanged files");
    const products={},basis={};
    function add(target,p,label){
      p=norm(p);const other=target===products?basis:products;
      need(!target[p.path]||eq(id(target[p.path]),id(p)),"same identity for "+label);
      need(!other[p.path]||eq(id(other[p.path]),id(p)),"unambiguous product/basis "+label);
      if(!other[p.path])target[p.path]=p;
      return p;
    }
    for(const p of fixed.current_files){await read(p,"current public "+p.path);add(products,p,p.path);}
    const current=(path)=>{need(!!products[path],"required current product "+path);return products[path];};
    const physicalFromOld=(p)=>{
      let path=p.path.replace(OLD_TOOLS+"/",TOOLS+"/").replace(OLD_TESTS+"/",TESTS+"/");
      const renames={"worker.py":"training_worker.py","run.py":"training_run.py","readback.py":"training_readback.py","reader_controls.py":"training_reader_controls.py"};
      if(p.path.startsWith(OLD_TESTS+"/")&&renames[p.path.slice(OLD_TESTS.length+1)])path=TESTS+"/"+renames[p.path.slice(OLD_TESTS.length+1)];
      return current(path);
    };
    C.production_files=products;C.basis_files=basis;
    for(const [path,base] of Object.entries(P.basis_files)){
      let p={...base,path};
      if(path.startsWith("tools/current_runtime/main3908_unified_f64_cumsum_native_v1/")){
        const name=path.slice(path.lastIndexOf("/")+1);
        need(!!I.native_files[name],"complete corresponding new native program "+name);p=I.native_files[name];
      } else if(hm[path]) p=hm[path];
      add(basis,p,"original basis "+path);
    }
    for(const p of Object.values(hm))add(basis,p,"complete historical source");
    for(const p of [fixed.historical_source_map,fixed.historical_reference_profile,I.source_contract,I.source_checker,
      GM.gate_contract,fixed.cumsum_gate_interface])add(basis,p,"fixed source prerequisite");
    const oldManifest=JSON.parse(await read(fixed.parent_derivation,"whole original derivation manifest"));
    const newManifest=JSON.parse(await read(fixed.new_derivation,"whole new derivation manifest"));
    for(const [manifest,p,role,target] of [[oldManifest,fixed.parent_derivation,"historical",basis],
                                           [newManifest,fixed.new_derivation,"new",products]]){
      need(manifest.schema==="heptatorch.training-unified.complete-source-derivation-parts.v1"&&manifest.scope==="SOURCE_ONLY"&&
        manifest.encoding==="ordered-utf8-concatenation"&&manifest.logical_whole_blob_created===false,"bounded complete "+role+" lineage");
      let off=0;const chunks=[];
      for(let i=0;i<manifest.parts.length;i++){const part=manifest.parts[i];need(part.ordinal===i&&part.offset===off&&part.bytes>0&&part.bytes<=600000,"complete ordered "+role+" lineage part");
        const raw=await read(part,role+" lineage part "+i);chunks.push(raw);off+=part.bytes;add(target,part,role+" lineage part");}
      const whole=chunks.join("");need(eq({blob_sha:G(whole,U),...U.identity(whole)},id(manifest.whole)),"complete "+role+" lineage whole identity without logical GET");
      const ledger=JSON.parse(whole);
      need(ledger.rows.length===manifest.rows&&ledger.rows.reduce((n,r)=>n+r.complete_edits.length,0)===manifest.complete_edits,"complete "+role+" lineage population");
      if(role==="historical"){
        const keys=new Set([...ledger.rows.filter(r=>r.current).map(r=>r.path),...ledger.unchanged_complete_files.map(r=>r.path)]);
        need(keys.size===90&&Object.keys(hm).every(k=>keys.has(k)),"historical source map is exactly the original population");
      }
      add(target,p,role+" lineage manifest");
    }
    C.status="SOURCE_ONLY_NEW_UNIFIED3991_ACTUAL_MSE_TRAINING_PENDING";
    C.source_parents={...P.source_parents,previous_unified_HIA:P.source_parents.unified_HIA,
      unified_HIA:fixed.source_publication,previous_public_contract:fixed.parent_contract,
      MSE_native_interface:fixed.native_interface,original135_preserved:true};
    C.candidate_source=source;C.source_population=clone(I.complete_counts);C.packing_strategy=clone(I.packing_strategy);
    C.runtime_source_profile=S.profile;
    C.complete_lowlevel_interface=current(TOOLS+"/basis/unified-source-native-interface.json");
    need(eq(id(C.complete_lowlevel_interface),id(fixed.native_interface)),"full lowlevel interface copy identity");
    C.source_contract=clone(I.source_contract);C.native_contract=clone(I.native_contract);
    C.native_template=current(TOOLS+"/package/heptatorch/profiles/training-native-source-contract.json");
    need(eq(id(C.native_template),id(I.native_contract)),"complete immutable native template equals its declaration");
    need(eq(S.native_contract_template.identity,{bytes:I.native_contract.bytes,sha256:I.native_contract.sha256}),"source spec pins the complete immutable native template");
    C.runtime_source=current(TOOLS+"/package/heptatorch/tensors.py");
    C.installed_package={};
    for(const [name,p] of Object.entries(P.installed_package))C.installed_package[name]=current(TOOLS+"/package/"+name);
    need(Object.keys(C.installed_package).length===23,"all23 installed files");
    need(eq(id(C.installed_package["heptatorch/profiles/training-source-spec.json"]),id(fixed.source_spec)),
      "exact current source spec installed");
    C.optimizer_sources=Object.fromEntries(Object.entries(P.optimizer_sources).map(([name,p])=>[name,physicalFromOld(p)]));
    C.interface_controls=physicalFromOld(P.interface_controls);
    C.population_modules=Object.fromEntries(Object.entries(P.population_modules).map(([name,p])=>[name,physicalFromOld(p)]));
    C.complete_derivation=norm(fixed.parent_derivation);C.new_complete_derivation=norm(fixed.new_derivation);
    C.historical_complete_sources=clone(hm);C.historical_complete_source_map=norm(fixed.historical_source_map);
    C.actual_gate=clone(P.actual_gate);
    C.actual_gate.fresh_toolchain.contract=current(TOOLS+"/toolchain-contract.json");
    C.actual_gate.current_cumsum_SOURCE_controls.entry=current(TESTS+"/cumsum_runtime_controls.py");
    C.actual_gate.current3991_runtime_methods={total:158,unchanged:156,changed:2,added:0,
      changed_complete_bodies:["Runtime._load","Runtime.mse_loss"],same_name_definitions_preserved_by_occurrence:true};
    C.f64_mse_mean=clone(S.f64_mse_mean);
    need(C.f64_mse_mean.profile_id==="x86-avx2-f64-sum-ilp4-serial-v1"&&C.f64_mse_mean.effective_sum_lanes===4&&
      C.f64_mse_mean.reference_threads===1&&C.f64_mse_mean.opcode===16&&C.f64_mse_mean.node_kind===63292&&
      C.f64_mse_mean.public_wire_lane_argument===false,"fixed compiled MSE profile");
    const roles={fixed21:"cases.json",shared_fixture:"shared_training_cases.json",native_observer:"native_observer.py",
      reference_observer:"torch_reference.py",reference_profile:"reference_profile.py",shared_profile:"shared_reference_profile.py",
      shared_program:"shared_training.py",mse_reader:"readback.py",shared_reader:"shared_readback.py",wire_reader:"mse_wire_readback.py",
      adapter_controls:"adapter_controls.py",mse_reader_controls:"reader_controls.py",
      reference_profile_controls:"reference_profile_controls.py",refusal_controls:"mse_refusal_controls.py",
      original_reader:"training_readback.py",worker:"mse_worker.py",supervisor:"mse_run.py"};
    C.mse_modules=Object.fromEntries(Object.entries(roles).map(([name,path])=>[name,current(TESTS+"/"+path)]));
    C.mse_modules.historical_reference_profile=norm(fixed.historical_reference_profile);
    C.MSE_actual_gate={fixed_reference_cases:21,native_MSE_cases:15,shared_parameter_cases:1,MSE_comparisons:30,
      shared_comparisons:2,supervised_processes:6,requires_original135_comparisons:270,
      requires_separate126_comparisons:252,reference_only_ordinals:[0,1,2,3,4,19]};
    C.cumsum126_gate={contract:clone(GM.gate_contract),image_binding_path:fixed.cumsum_binding_path,
      source_publication_commit:fixed.source_publication};
    need(!products[fixed.cumsum_binding_path]&&!basis[fixed.cumsum_binding_path],"no circular public contract and image-binding hash");
    C.current_scope=clone(P.current_scope);
    C.current_scope.F64_MSE_mean={opcode:16,kind:63292,rank_min:0,rank_max:4,dtype:4,width:8,
      layout:"canonical-contiguous-only",shape:"exact-equal",broadcasting:false,
      self_and_target_gradients:true,shared_nonleaf_parents:true,compiled_effective_sum_lanes:4,
      reference_threads:1,caller_lane_argument:false,original_F32_implementation_preserved:true,
      actual_native:null,actual_Torch:null,full_MSE_qualified:false,
      frozen21_reference_cases:21,contiguous_MSE_actual_candidates:15,
      additional_shared_functional_Linear_cases:1,
      shared_case_exercises_Module_registration:false,shared_case_adds_Saved_refusal_coverage:false};
    C.current_scope.F64_MSE_mean.shared_case_scope="two functional Linear calls sharing Parameter weight and bias, two AdamW steps; no new Module registration or Saved-refusal coverage";
    for(const key of ["schema","native_execution_enabled","actual_native_qualification","actual_Torch_qualification",
      "actual_native_qualified","actual_Module_Torch_qualified","actual_Optimizer_Torch_qualified",
      "full_Optimizer_qualified","full_Module_qualified","full_training_qualified","old_image_qualification_transferred",
      "original_init","complete_original_dtype_files","reference_dependencies","pinned_Torch_source_tag",
      "pinned_Torch_source_files","pinned_Torch_complete_source_bundle","archived_adapter","population_order","populations",
      "immutable_bounds","typed_policy","clone_contract","new_training_default_policy","activation","qualification",
      "legacy_packing_heuristic"])need(eq(C[key],P[key]),"complete unchanged public field "+key);
    for(const [path,p] of Object.entries(basis)){const raw=await read(p,"complete final basis "+path);need(raw.length>=0,"basis complete");}
    need(Object.keys(products).every(path=>!basis[path]),"canonical production and historical basis paths are disjoint");
    const changes=[];
    for(const key of [...new Set([...Object.keys(P),...Object.keys(C)])]){
      if(!eq(P[key],C[key]))changes.push({field:key,before_present:Object.hasOwn(P,key),after_present:Object.hasOwn(C,key),
        before:Object.hasOwn(P,key)?P[key]:null,after:Object.hasOwn(C,key)?C[key]:null});
    }
    const restored=clone(C);for(const row of changes.slice().reverse()){if(row.before_present)restored[row.field]=row.before;else delete restored[row.field];}
    need(eq(restored,P),"complete semantic parent inverse");
    const forward=clone(P);for(const row of changes){if(row.after_present)forward[row.field]=row.after;else delete forward[row.field];}
    need(eq(forward,C),"complete semantic forward equality");
    const raw=JSON.stringify(C,null,2)+"\n",pin={path:TOOLS+"/contract.json",blob_sha:G(raw,U),...U.identity(raw)};
    const result={schema:"heptatorch.mse3991.public-contract-construction.v1",source_only:true,contract_pin:pin,
      complete_contract:raw,complete_parent_contract:parentRaw,complete_top_level_edits:changes,
      exact_forward:true,exact_inverse:true,complete_inputs:[...seen.values()],checks,check_count:checks.length,
      source_only_scope:{CPython_executed:false,native_executed:false,Torch_executed:false,installation_granted:false}};
    const out=JSON.stringify(result,null,2)+"\n";if(capture)await capture("complete-public-contract-before-return",out);return out;
  }
  return {build};
}
