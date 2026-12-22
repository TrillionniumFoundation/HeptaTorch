function generateViewAuditScratchWorkflowSuccessor(I, bodies, U) {
  "use strict";
  const FIXED = {"paths":{"combined":".github/workflows/hia-unified3997-f64-mse-reductions-loan-native.yml","downstream":"tools/public_tensor_training4005_view44_workflow_v1/downstream-inputs.json","public_SOURCE":".github/workflows/hia-public-training3997-mse-source.yml"},"source_publication_commit":"e590952e139abec7f0665c1de0a725b7e412bd52","inputs":{"beforeCombined":{"path":".github/workflows/hia-unified3997-f64-mse-reductions-loan-native.yml","blob_sha":"ed98e5c1f0068d86cf9968149c99b8302aededce","bytes":180888,"sha256":"f64c78c78cd0e2c4b8c6f15f0107365e13a78c4de1f10cc805683ac9579d9db1"},"beforeMap":{"path":"tools/public_tensor_training4005_view44_workflow_v1/downstream-inputs.json","blob_sha":"0a994c44d927e4178c90df575d3aa50cc533c8d8","bytes":155967,"sha256":"46d94638f9489f030138865f0883474210a4f1707bff74587050b8088bbbb3ff"},"beforePublicWF":{"path":".github/workflows/hia-public-training3997-mse-source.yml","blob_sha":"bf9c12c8571d1388ef22e279888027ad508f53ba","bytes":34212,"sha256":"f6a52a0ce1584ce9c975f711534babe326b9d185344148e8b62bc800a5d7b8b3"},"beforeBindingInput":{"blob_sha":"1b4ef5372f62010d2b0564c04fd62a4c93538654","bytes":27985,"sha256":"b9ffb0799bb64f8915ee92b4ff7ca343b99b28cca0ca4db8295af21e9088fc47"},"beforeSource":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/contract.json","blob_sha":"a96dd60571a3268da488fbe5b09017e8da5ef4db","bytes":206730,"sha256":"02bddb3ed4c4f497c5e390878ef04d11dc3e5c154f23403cea04baaee784b4b8"},"beforeNative":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/contract.json","blob_sha":"b5fca0b5d5335d27917e2082a13d2385892e234b","bytes":220056,"sha256":"0d289126b16440d38ffae51775ccfc3378c358d5fd0f51f358781e8a20cdd8c4"},"beforeSourceMap":{"path":"continuation/f64_mse_scalar_view44_v1/source-native-v1/source-native-consumer-map.json","blob_sha":"8a0a5dff5e9d8ec325b12cee896a42f1305a4d53","bytes":136829,"sha256":"a8003f96ad70725809666048e3102e2dd4f887b1509014278499cb77650b14d6"},"authoredComponent":{"path":"tools/current_runtime/main3908_view_audit_scratch_v1/component.json","blob_sha":"ff77ea1ee169340370c210c6611c774d08a0dac5","bytes":27589,"sha256":"0a762ae3d32ac3de2dff36ef9216d704517309e9815769efe82fe5fd6de85b67"}}};
  const checks=[],changes=[],jsonEdits=[],sourceEvidence=[];
  const need=(ok,label,detail)=>{if(!ok)throw new Error(label+(detail===undefined?"":": "+JSON.stringify(detail)));checks.push(label);};
  const clone=x=>JSON.parse(JSON.stringify(x)),encode=x=>JSON.stringify(x,null,2)+"\n",eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const id=s=>U.identity(s),same=(a,b)=>a&&b&&["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
  const pathOK=p=>typeof p==="string"&&p.length>0&&!p.startsWith("/")&&!p.split("/").some(x=>!x||x==="."||x==="..");
  const pin=p=>({path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const identityOK=p=>p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&/^[0-9a-f]{64}$/.test(p.sha256);
  const pinOK=p=>identityOK(p)&&pathOK(p.path);
  const roles=["P","E","T","B","R19","scalar","Saved","view","Sub12","Sub18","MSE20"];
  const read=role=>JSON.parse(bodies[role]);
  need(I&&I.schema==="heptatorch.view-audit-scratch-r8-workflow-input.v1","exact R8 input schema");
  need(I.inputs&&typeof I.inputs==="object"&&!Array.isArray(I.inputs),"complete immutable input table");
  need(eq(I.paths,FIXED.paths),"unchanged three canonical output paths");
  need(/^[0-9a-f]{40}$/.test(I.source_publication_commit)&&/^[0-9a-f]{40}$/.test(I.source_publication_tree),"real supplied SOURCE commit and tree identities");
  need(I.source_publication_commit!==FIXED.source_publication_commit,"R8 uses its new SOURCE snapshot, not R7 qualification");
  for(const [role,p]of Object.entries(I.inputs)){need(identityOK(p)&&(!Object.hasOwn(p,"path")||pathOK(p.path)),"complete physical input identity "+role);need(typeof bodies[role]==="string"&&same(id(bodies[role]),p),"whole immutable input "+role);}
  for(const [role,p]of Object.entries(FIXED.inputs))need(same(I.inputs[role],p)&&(!p.path||I.inputs[role].path===p.path),"fixed published R7 input "+role);
  const oldInput=read("beforeBindingInput"),oldMap=read("beforeMap"),oldSource=read("beforeSource"),oldNative=read("beforeNative"),oldSourceMap=read("beforeSourceMap");
  const source=read("newSource"),native=read("newNative"),sourceMap=read("newSourceMap"),sourceCore=read("newSourceCoreInterface");
  const sourceRoster=read("newSourceRoster"),nativeRoster=read("newNativeRoster"),publicRoster=read("newPublicRoster");
  const workspace=read("newWorkspaceConfig"),fresh=read("newFreshConfig"),nativeCI=read("newNativeCIMap");
  const authored=read("authoredComponent");
  need(oldInput.schema==="heptatorch.parameter-proof-r5-combined64-public10-input.v1","whole published R7 binding input");
  need(same(oldInput.inputs.newSource,I.inputs.beforeSource)&&same(oldInput.inputs.newNative,I.inputs.beforeNative)&&same(oldInput.inputs.newSourceMap,I.inputs.beforeSourceMap),"R7 source/native/map anchors agree");
  need(encode(oldMap)===bodies.beforeMap,"complete original downstream serialization");
  need(oldMap.source_files_count===387&&oldMap.source_files.length===387&&oldMap.archive_requested_roots===397,"actual published R7 SOURCE and archive census");
  need(new Set(oldMap.source_files.map(p=>p.path)).size===387,"unique complete R7 SOURCE paths");
  need(oldMap.source_publication_commit===FIXED.source_publication_commit,"actual R7 SOURCE snapshot");
  need(source.schema===oldSource.schema&&source.profile===oldSource.profile&&source.runtime_source_profile===oldSource.runtime_source_profile,"same canonical SOURCE profile without activating R6");
  need(source.complete_counts.core_functions===4005&&source.complete_counts.objects===64&&source.complete_units.length===64,"original complete core and64 objects");
  need(source.complete_counts.external_calls<32768&&source.qualification_only_counts.external_calls<32768&&native.strict_external_call_limit===32768,"unchanged strict main and probe external-call cap");
  need(eq(sourceMap.complete_counts,source.complete_counts)&&eq(sourceMap.qualification_only_counts,source.qualification_only_counts),"map counts equal actual SOURCE graph");
  need(native.source_population.all_calls===source.complete_counts.all_calls&&native.source_population.external_calls===source.complete_counts.external_calls&&native.source_population.qualification_only_all_calls===source.qualification_only_counts.all_calls&&native.source_population.qualification_only_external_calls===source.qualification_only_counts.external_calls,"all four native census values equal actual SOURCE graph");
  need(eq(source.packing_strategy,native.packing_strategy),"whole SOURCE/native packing strategy equality");
  need(source.native_execution_enabled===false&&native.native_execution_enabled===false&&native.actual_source_qualification===null,"templates remain disabled and unqualified");
  need(same(sourceMap.source_contract,I.inputs.newSource)&&same(sourceMap.native_contract,I.inputs.newNative),"current SOURCE map binds both exact contracts");
  need(same(sourceMap.source_checker,I.inputs.newSourceChecker)&&same(sourceMap.consumer_checker,I.inputs.newConsumerChecker),"exact current SOURCE and consumer checker bindings");
  need(same(workspace.consumer_map,I.inputs.newSourceMap)&&same(workspace.native_template,I.inputs.newNative),"workspace exact current map and native template");
  need(same(fresh.consumer_map,I.inputs.newSourceMap)&&same(fresh.native_template,I.inputs.newNative),"fresh exact current map and native template");
  need(native.profile===oldNative.profile&&native.runtime_source_profile===oldNative.runtime_source_profile&&native.schema===oldNative.schema,"native schema/profile and CLI family unchanged");
  need(sourceCore.complete_counts&&eq(sourceCore.complete_counts,source.complete_counts)&&eq(sourceCore.qualification_only_counts,source.qualification_only_counts),"actual SOURCE core interface counts");
  const oldUnits=new Map(oldSource.complete_units.map(p=>[p.name,p]));
  need(oldUnits.size===64&&new Set(source.complete_units.map(p=>p.name)).size===64,"complete distinct original and new unit names");
  const changedUnits=source.complete_units.filter(p=>{need(oldUnits.has(p.name),"unchanged unit role "+p.name);return !same(oldUnits.get(p.name),p);});
  need(changedUnits.length===1&&changedUnits[0].name==="main_callforward_3908_v1_53","only actual view scratch audit unit53 changes");
  need(authored.complete_replacements.length===1&&authored.complete_replacements[0].name==="halfclone2806_global_dtype_audit"&&authored.complete_replacements[0].edits.length===2&&authored.complete_additions.length===0&&authored.complete_moves.length===0&&authored.call_delta===0&&authored.core_definition_delta===0,"exact reviewed one-function two-edit component");
  need(same(authored.basis.source_contract,I.inputs.beforeSource),"author component has the current R7 source basis");

  const historyFields=new Set(["sub12_workflow_extension","sub18_workflow_extension","mse_binary20_workflow_extension","combined_workflow_before","parent_downstream_inputs","historical_scalar_independent_lowlevel_workflow","parent_scalar61_known_SOURCE_boundaries","eager_original_archive_sources","pure_math_R5_workflow_successor","parameter_response_complete_proof_successor"]);
  const currentIndex=new Map();
  const indexCurrent=p=>{
    if(!p||!pathOK(p.path)||!Number.isSafeInteger(p.bytes)||typeof p.sha256!=="string")return;
    const previous=currentIndex.get(p.path);
    if(previous)need(previous.bytes===p.bytes&&previous.sha256===p.sha256&&(!previous.blob_sha||!p.blob_sha||previous.blob_sha===p.blob_sha),"one original current identity "+p.path);
    currentIndex.set(p.path,{...previous,...p});
  };
  function indexLive(value,at){
    if(at.length===1&&historyFields.has(at[0]))return;
    if(Array.isArray(value)){for(const x of value)indexLive(x,at.concat("*"));return;}
    if(!value||typeof value!=="object")return;
    if(value.path&&Number.isSafeInteger(value.bytes)&&value.sha256){indexCurrent(value);return;}
    for(const[k,v]of Object.entries(value))indexLive(v,at.concat(k));
  }
  indexLive(oldMap,[]);
  const originalRosters=[
    ["beforeSourceRoster","newSourceMinimalRoster","rows",17],
    ["beforeNativeRoster","newNativeRoster","production",23],
    ["beforePublicRoster","newPublicRoster","production",10]
  ];
  for(const[role,binding,field,count]of originalRosters){
    need(same(I.inputs[role],oldInput.inputs[binding]),"fixed whole published R7 production roster "+role);
    const R=read(role),rows=R[field];
    need(Array.isArray(rows)&&rows.length===count,"complete original R7 production row census "+role);
    const paths=new Set();
    for(const r of rows){
      need(r&&pinOK(r.after)&&r.path===r.after.path&&!paths.has(r.path),"complete distinct original R7 production afterimage "+role);
      paths.add(r.path);
      indexCurrent(r.after);
    }
  }
  for(const role of ["beforeSource","beforeNative","beforeSourceMap"])indexCurrent(I.inputs[role]);
  for(const role of ["newNativeCIMap","newStandaloneWF","newWorkspaceConfig","newFreshConfig","newConsumerChecker","newSourceChecker"])indexCurrent(oldInput.inputs[role]);
  const byPath=new Map(),newProduction=[];
  function addChange(before,after,reason){
    need(pinOK(after),"complete current afterimage "+reason);
    need(!Object.values(I.paths).includes(after.path),"no circular output dependency "+reason);
    if(before===null){
      need(!currentIndex.has(after.path),"new dependency does not conceal an existing identity "+after.path);
      const previous=newProduction.find(x=>x.path===after.path);
      need(!previous||same(previous,after),"new dependency agrees "+after.path);
      if(!previous)newProduction.push(pin(after));
      return;
    }
    need(pinOK(before)&&before.path===after.path,"same canonical dependency path "+reason);
    const current=currentIndex.get(before.path);
    need(current&&current.bytes===before.bytes&&current.sha256===before.sha256&&(!current.blob_sha||current.blob_sha===before.blob_sha),"actual R7 dependency beforeimage "+reason);
    const previous=byPath.get(before.path);
    if(previous){need(same(previous.before,before)&&same(previous.after,after),"duplicate transition agrees "+before.path);previous.reasons.push(reason);return;}
    const item={path:before.path,before:pin(before),after:pin(after),reasons:[reason]};byPath.set(item.path,item);changes.push(item);
  }
  const rosterDefinitions=[
    ["newSourceRoster",sourceRoster,I.roster_fields?.source],
    ["newNativeRoster",nativeRoster,I.roster_fields?.native],
    ["newPublicRoster",publicRoster,I.roster_fields?.public]
  ];
  for(const[role,R,field]of rosterDefinitions){
    need(field==="rows"||field==="production","explicit single roster row field "+role);
    need(Array.isArray(R[field])&&R[field].length>0,"whole actual production rows "+role);
    for(const r of R[field]){
      const after={...r.after,path:r.after?.path||r.path};
      const before=r.before===null?null:{...r.before,path:r.before?.path||r.path||after.path};
      addChange(before,after,role+" "+r.role);
    }
  }
  for(const r of sourceMap.canonical_before_after_bindings||[])addChange(r.before,r.after,"SOURCE map "+r.role);
  const declarations={},oldDeclarations={};
  need(eq(Object.keys(I.roles).sort(),roles.slice().sort()),"all eleven final execution roles exactly");
  for(const role of roles){
    need(same(I.inputs["beforeRole_"+role],oldInput.roles[role]),"fixed actual R7 declaration "+role);
    need(same(I.inputs["role_"+role],I.roles[role]),"whole actual new declaration "+role);
    oldDeclarations[role]=read("beforeRole_"+role);declarations[role]=read("role_"+role);
    need(declarations[role].schema===oldDeclarations[role].schema,"unchanged declaration schema "+role);
    indexCurrent({...oldInput.roles[role]});
    addChange(oldInput.roles[role],I.roles[role],"final declaration "+role);
  }
  const P=declarations.P,E=declarations.E,T=declarations.T;
  need(same(P.source_contract,I.inputs.newSource)&&same(P.native_contract,I.inputs.newNative)&&same(P.source_native_consumer_map,I.inputs.newSourceMap),"public exact SOURCE/native/map");
  need(eq(P.candidate_source,source.source)&&eq(E.candidate_source,P.candidate_source),"complete public and execution SOURCE pair");
  need(same(E.source_contract,I.inputs.newSource)&&same(E.native_contract,I.inputs.newNative)&&same(E.public_installation_contract,I.roles.P),"original execution exact same-image bindings");
  need(eq(E.original_population_execution,oldDeclarations.E.original_population_execution),"all complete original population declarations preserved");
  need(E.original_population_execution.original135.comparisons===270&&E.original_population_execution.typed126.comparisons===252&&E.original_population_execution.MSE_shared.comparisons===32,"separate270/252/32 comparisons");
  for(const key of ["population","additional_binary_population","combined_population","families","comparison","original_limits","timeouts","module_roles"])need(eq(T[key],oldDeclarations.T[key]),"whole original typed126 obligation "+key);
  need(Object.keys(T.module_roles).length===17,"original17 typed module roles");
  for(const role of ["E","T","R19","scalar","Saved","view","Sub12","Sub18","MSE20"]){
    const a=declarations[role].production_files,b=oldDeclarations[role].production_files;
    need(eq(Object.keys(a),Object.keys(b)),"all existing production paths unchanged "+role);
    for(const path of Object.keys(b)){
      const declarationRole=["T","B"].find(k=>I.roles[k].path===path);
      if(declarationRole)need(same(a[path],I.roles[declarationRole]),"exact rebound declared production "+role+" "+path);
      else need(eq(a[path],b[path]),"all numerical and SOURCE production bytes unchanged "+role+" "+path);
    }
  }
  for(const role of ["R19","scalar","Saved","view"]){
    need(eq(declarations[role].counts,oldDeclarations[role].counts)&&eq(declarations[role].process_seconds,oldDeclarations[role].process_seconds),"whole population and process limits "+role);
    need(same(declarations[role].public_installation_contract,I.roles.P)&&same(declarations[role].native_contract,I.inputs.newNative)&&eq(declarations[role].candidate_source,P.candidate_source),"exact same-image current public execution "+role);
  }
  need(eq(declarations.view.actual_view_body,oldDeclarations.view.actual_view_body),"actual view body unchanged; only audit is repaired");
  for(const role of ["B","R19","scalar","Saved","view","Sub12","Sub18","MSE20"])need(declarations[role].source_publication_commit===I.source_publication_commit,"real new SOURCE snapshot "+role);
  need(same(declarations.B.source_contract,I.inputs.newSource)&&same(declarations.B.native_contract,I.inputs.newNative)&&same(declarations.B.public_contract,I.roles.P),"typed binding exact current three contracts");
  for(const role of ["Sub12","Sub18","MSE20"]){
    const a=declarations[role],b=oldDeclarations[role];
    for(const k of ["population","comparisons","processes","numeric_processes","timeouts","module_roles","original_module_roles","process_order","output_status","output_contract","boundaries"])need(eq(a[k],b[k]),"complete independent diagnostic obligation "+role+"."+k);
    need(Object.values(a.timeouts).every(x=>x===600),"original600-second diagnostic limits "+role);
    need(same(a.public_installation_contract,I.roles.P)&&same(a.native_contract,I.inputs.newNative)&&same(a.source_contract,I.inputs.newSource)&&same(a.typed_gate_contract,I.roles.T)&&same(a.image_binding,I.roles.B),"exact current diagnostic inputs "+role);
  }
  need(declarations.Sub12.population===12&&declarations.Sub12.comparisons===24&&declarations.Sub18.population===18&&declarations.Sub18.comparisons===36&&declarations.MSE20.population===20&&declarations.MSE20.comparisons===40,"original separate12/18/20 diagnostic populations");
  need(eq(E.complete_source_derivations,oldDeclarations.E.complete_source_derivations)&&eq(E.complete_derived_source_paths,oldDeclarations.E.complete_derived_source_paths)&&E.complete_source_derivations.length===3&&E.complete_derived_source_paths.length===13,"all three complete inverses and13 original derived paths unchanged");
  const proofHistory=oldMap.parameter_response_complete_proof_successor;
  need(proofHistory.complete_proof_sources.length===15&&eq(proofHistory.additional_SOURCE_only_file_controls,{typed126:18,original_population_reader:7,Sub12:18,Sub18:18,MSE20:18}),"R7 already has all15 proof sources and18/7/18/18/18 controls");
  for(const p of proofHistory.complete_proof_sources)need(!byPath.has(p.path)||same(byPath.get(p.path).after,p),"no existing proof-source repair is reinjected "+p.path);
  need(!byPath.has(proofHistory.saved_worker.after.path)||same(byPath.get(proofHistory.saved_worker.after.path).after,proofHistory.saved_worker.after),"R7 Saved worker repair remains exact");

  const canonicalNativePath=I.inputs.newNative.path;
  function updatePins(value,at){
    if(at.length===1&&historyFields.has(at[0]))return clone(value);
    if(Array.isArray(value))return value.map((v,i)=>updatePins(v,at.concat(i)));
    if(!value||typeof value!=="object")return value;
    if(value.path&&Number.isSafeInteger(value.bytes)&&value.sha256&&byPath.has(value.path)){
      const c=byPath.get(value.path);
      need(value.bytes===c.before.bytes&&value.sha256===c.before.sha256&&(!value.blob_sha||value.blob_sha===c.before.blob_sha),"exact current downstream pin "+at.join("/"));
      const out={...value,blob_sha:c.after.blob_sha,bytes:c.after.bytes,sha256:c.after.sha256};
      if(!eq(value,out))jsonEdits.push({path:at,before:clone(value),after:clone(out),reason:"exact current identity"});
      return out;
    }
    const out={};for(const[k,v]of Object.entries(value))out[k]=updatePins(v,at.concat(k));return out;
  }
  const outMap=updatePins(oldMap,[]),union=new Map(outMap.source_files.map(p=>[p.path,clone(p)]));
  function requireSource(p,reason){
    need(p&&pathOK(p.path)&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&/^[0-9a-f]{64}$/.test(p.sha256),"complete direct SOURCE dependency "+reason);
    need(p.path!==canonicalNativePath,"active canonical native contract excluded from immutable SOURCE");
    const prior=union.get(p.path);
    if(prior)need(prior.bytes===p.bytes&&prior.sha256===p.sha256&&(!prior.blob_sha||!p.blob_sha||prior.blob_sha===p.blob_sha),"unique complete SOURCE identity "+p.path);
    else{need(pinOK(p),"new SOURCE dependency has full physical identity "+p.path);union.set(p.path,pin(p));}
    sourceEvidence.push({path:p.path,bytes:p.bytes,sha256:p.sha256,...(p.blob_sha?{blob_sha:p.blob_sha}:{}),reason});
  }
  function dictionary(value,reason){
    if(Array.isArray(value)){for(const[i,p]of value.entries())if(p&&p.path&&Number.isSafeInteger(p.bytes)&&p.sha256)requireSource(p,reason+"["+i+"]");return;}
    if(value&&typeof value==="object")for(const[path,p]of Object.entries(value))if(p&&typeof p==="object"&&Number.isSafeInteger(p.bytes)&&p.sha256)requireSource({...p,path:p.path||path},reason+"."+path);
  }
  for(const role of roles){
    requireSource(I.roles[role],"final declaration "+role);
    if(role!=="B"){dictionary(declarations[role].production_files,role+".production_files");dictionary(declarations[role].basis_files,role+".basis_files");}
  }
  const nativeRoot=canonicalNativePath.slice(0,canonicalNativePath.lastIndexOf("/")+1);
  for(const[role,R,field]of rosterDefinitions)for(const r of R[field]){
    const p={...r.after,path:r.after?.path||r.path};
    if(p.path===canonicalNativePath)continue;
    if(role!=="newNativeRoster"||union.has(p.path)||p.path.startsWith(nativeRoot))
      requireSource(p,"actual production closure "+role+"."+r.role);
  }
  for(const p of changedUnits)requireSource(p,"actual changed complete source unit");
  requireSource(I.inputs.newSourceMap,"complete current SOURCE/native consumer map");
  requireSource(I.inputs.authoredComponent,"actual reviewed audit-order component");
  function containsPin(value,p){
    if(Array.isArray(value))return value.some(v=>containsPin(v,p));
    if(!value||typeof value!=="object")return false;
    if(value.path===p.path&&same(value,p))return true;
    return Object.values(value).some(v=>containsPin(v,p));
  }
  need(containsPin(source,I.inputs.authoredComponent)&&containsPin(sourceCore,I.inputs.authoredComponent),"reviewed audit component explicitly bound by actual new SOURCE and interface");
  need(containsPin(nativeCI,I.inputs.newNative)&&containsPin(nativeCI,I.inputs.newSourceMap),"actual native CI interface binds current native and map");
  need(Array.isArray(I.additional_source_dependencies),"explicit additional direct SOURCE closure");
  for(const d of I.additional_source_dependencies){
    need(typeof d.input_role==="string"&&same(I.inputs[d.input_role],d.pin)&&I.inputs[d.input_role].path===d.pin.path,"whole additional SOURCE input "+d.input_role);
    need(containsPin(source,d.pin)||containsPin(sourceCore,d.pin)||containsPin(sourceMap,d.pin)||containsPin(nativeCI,d.pin),"new SOURCE file has actual complete declaration evidence "+d.pin.path);
    requireSource(d.pin,"explicit additional declared SOURCE dependency");
  }
  const sourceRows=[...union.values()];
  need(sourceRows.length>=oldMap.source_files.length&&new Set(sourceRows.map(p=>p.path)).size===sourceRows.length,"actual unique complete SOURCE union");
  need(oldMap.source_files.every(p=>union.has(p.path)),"all old ancestor SOURCE paths retained");
  need(!union.has(canonicalNativePath),"no mutable native canonical template in immutable SOURCE union");
  function setField(key,value,reason){const before=clone(outMap[key]);if(!eq(before,value)){outMap[key]=clone(value);jsonEdits.push({path:[key],before,after:clone(value),reason});}}
  setField("source_files",sourceRows,"actual retained original union plus current direct dependencies");
  setField("source_files_count",sourceRows.length,"derived exact SOURCE census");
  setField("archive_requested_roots",sourceRows.length+10,"actual SOURCE union plus original ten archive parents");
  setField("source_publication_commit",I.source_publication_commit,"real R8 SOURCE snapshot");
  need(!Object.hasOwn(outMap,"view_audit_scratch_R8_workflow_successor"),"one new R8 history record");
  const history={
    schema:"heptatorch.view-audit-scratch-r8.workflow-identity-successor.v1",
    before_combined:pin(I.inputs.beforeCombined),before_downstream:pin(I.inputs.beforeMap),before_public_SOURCE:pin(I.inputs.beforePublicWF),
    source_publication_commit:I.source_publication_commit,source_publication_tree:I.source_publication_tree,
    source_contract:pin(I.inputs.newSource),native_contract:pin(I.inputs.newNative),source_native_map:pin(I.inputs.newSourceMap),
    authored_component:pin(I.inputs.authoredComponent),changed_whole_units:changedUnits.map(pin),
    original_proof15_and_Saved_worker_unchanged:true,original_reader7_typed18_and_three_D18_not_reinjected:true,
    source_files_before:oldMap.source_files_count,source_files_after:sourceRows.length,
    archive_roots_before:oldMap.archive_requested_roots,archive_roots_after:sourceRows.length+10,
    combined_steps:64,public_SOURCE_steps:10,original_eager24_archive_checkout_unchanged:true,
    original_numerical_commands_populations_timeouts_and_refusals_unchanged:true,
    canonical_active_native_added_to_immutable_source_inputs:false,R6_permute_not_activated:true,
    actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,qualification_transferred:false
  };
  outMap.view_audit_scratch_R8_workflow_successor=history;
  jsonEdits.push({path:["view_audit_scratch_R8_workflow_successor"],before_missing:true,after:clone(history),reason:"explicit R8 source-only identity provenance"});
  for(const field of historyFields)need(eq(outMap[field],oldMap[field]),"complete historical field unchanged "+field);
  const mapRaw=encode(outMap),mapPin={path:I.paths.downstream,...id(mapRaw)};

  function replaceAll(raw,before,after,reason,edits,required){
    if(before===after)return raw;
    const offsets=[];let from=0,at;while((at=raw.indexOf(before,from))>=0){offsets.push(at);from=at+before.length;}
    if(required!==undefined)need(offsets.length===required,"exact literal occurrence count "+reason,{expected:required,actual:offsets.length});
    if(!offsets.length)return raw;
    let out="",last=0;for(const pos of offsets){out+=raw.slice(last,pos)+after;last=pos+before.length;}out+=raw.slice(last);
    edits.push({before,after,count:offsets.length,offsets,reason});return out;
  }
  function reverseText(raw,edits){
    let out=raw;for(const e of edits.slice().reverse()){const d=e.after.length-e.before.length;for(let j=e.offsets.length-1;j>=0;j--){const at=e.offsets[j]+j*d;need(out.slice(at,at+e.after.length)===e.after,"exact reverse span "+e.reason);out=out.slice(0,at)+e.before+out.slice(at+e.after.length);}}return out;
  }
  const wfEdits=[],pubEdits=[];let workflow=bodies.beforeCombined,publicWF=bodies.beforePublicWF;
  for(const role of ["E","T","Sub12","Sub18","MSE20"]){
    const p=oldInput.roles[role],q=I.roles[role],oldPair=JSON.stringify({bytes:p.bytes,sha256:p.sha256}),newPair=JSON.stringify({bytes:q.bytes,sha256:q.sha256});
    workflow=replaceAll(workflow,oldPair,newPair,"complete existing SOURCE observation identity "+role,wfEdits,1);
    publicWF=replaceAll(publicWF,oldPair,newPair,"complete existing SOURCE observation identity "+role,pubEdits,1);
  }
  const hashPairs=new Map();
  for(const c of changes)if(c.before.sha256!==c.after.sha256){
    const prior=hashPairs.get(c.before.sha256);
    need(!prior||prior.after===c.after.sha256,"same original bytes have one current successor");
    if(prior)prior.paths.push(c.path);else hashPairs.set(c.before.sha256,{after:c.after.sha256,paths:[c.path]});
  }
  hashPairs.set(I.inputs.beforeMap.sha256,{after:mapPin.sha256,paths:[I.paths.downstream]});
  need([...hashPairs.values()].every(p=>!hashPairs.has(p.after)),"identity replacement does not create a transitive text substitution");
  for(const[before,row]of hashPairs){
    workflow=replaceAll(workflow,before,row.after,"SHA256 "+row.paths.join(" | "),wfEdits);
    publicWF=replaceAll(publicWF,before,row.after,"SHA256 "+row.paths.join(" | "),pubEdits);
  }
  workflow=replaceAll(workflow,"len(config_raw) == "+I.inputs.beforeMap.bytes,"len(config_raw) == "+mapPin.bytes,"complete downstream byte length",wfEdits,2);
  workflow=replaceAll(workflow,'config["source_files_count"] == len(config["source_files"]) == '+oldMap.source_files_count,'config["source_files_count"] == len(config["source_files"]) == '+sourceRows.length,"derived strict complete SOURCE count",wfEdits,2);
  workflow=replaceAll(workflow,'len({pin["path"] for pin in config["source_files"]}) == '+oldMap.source_files_count,'len({pin["path"] for pin in config["source_files"]}) == '+sourceRows.length,"derived strict unique SOURCE count",wfEdits,1);
  workflow=replaceAll(workflow,"all"+oldMap.source_files_count+" fixed current public declarations","all"+sourceRows.length+" fixed current public declarations","actual archive SOURCE scope text",wfEdits,1);
  function parts(raw){const chunks=raw.split(/(?=^      - name: )/m);return{header:chunks.shift(),steps:chunks.map(s=>({name:s.match(/^      - name: (.+)$/m)?.[1],raw:s,run:(s.match(/^        run: \|\n([\s\S]*)/m)?.[1]||"").split("\n").map(x=>x.startsWith("          ")?x.slice(10):x).join("\n").replace(/\n+$/,"\n")}))};}
  const cb=parts(bodies.beforeCombined),ca=parts(workflow),pb=parts(bodies.beforePublicWF),pa=parts(publicWF);
  need(cb.steps.length===64&&ca.steps.length===64&&pb.steps.length===10&&pa.steps.length===10,"exact original64 and10 steps");
  need(ca.header===cb.header&&pa.header===pb.header,"whole workflow headers permissions contexts concurrency and triggers unchanged");
  need(eq(cb.steps.map(x=>x.name),ca.steps.map(x=>x.name))&&eq(pb.steps.map(x=>x.name),pa.steps.map(x=>x.name)),"all step names and order unchanged");
  need(cb.steps[1].raw===ca.steps[1].raw,"entire initial fixed checkout including24 early archive paths unchanged");
  need(cb.steps[22].raw===ca.steps[22].raw,"entire original20886-character dtype step unchanged");
  for(let n=45;n<=55;n++){let expected=cb.steps[n-1].raw;for(const[old,row]of hashPairs)expected=expected.split(old).join(row.after);need(expected===ca.steps[n-1].raw,"actual installation/numerical step only changes exact identity "+n);}
  for(const[before,after,kind]of[[bodies.beforeCombined,workflow,"combined"],[bodies.beforePublicWF,publicWF,"public"]]){
    for(const marker of ["<<'PROOF_SOURCE'","<<'TYPED_PROOF_PINS'"])need(before.split(marker).length===after.split(marker).length,"original SOURCE controls never duplicated "+kind+" "+marker);
  }
  const lengths=ca.steps.map(s=>s.run.length),pubLengths=pa.steps.map(s=>s.run.length);
  need(Math.max(...lengths)===20886&&lengths.every(n=>n<=21000)&&pubLengths.every(n=>n<=21000),"original20886 maximum and21000 per-run ceiling");
  need(reverseText(workflow,wfEdits)===bodies.beforeCombined&&reverseText(publicWF,pubEdits)===bodies.beforePublicWF,"whole exact workflow inverses");
  const inverseMap=clone(outMap);
  for(const e of jsonEdits.slice().reverse()){let target=inverseMap;for(const k of e.path.slice(0,-1))target=target[k];const key=e.path[e.path.length-1];need(eq(target[key],e.after),"exact JSON inverse "+e.path.join("/"));if(e.before_missing)delete target[key];else target[key]=clone(e.before);}
  need(encode(inverseMap)===bodies.beforeMap,"whole exact downstream inverse");
  const outputs=[{role:"combined64",path:I.paths.combined,...id(workflow),content:workflow},{role:"downstream",path:I.paths.downstream,...id(mapRaw),content:mapRaw},{role:"publicSOURCE10",path:I.paths.public_SOURCE,...id(publicWF),content:publicWF}];
  return {schema:"heptatorch.view-audit-scratch-r8-workflow-result.v1",status:"COMPLETE_SOURCE_IDENTITY_SUCCESSOR_NO_ACTUAL_EXECUTION",inputs:I,outputs,changed_current_identities:changes,new_production_paths:newProduction,complete_literal_inverses:{combined64:wfEdits,publicSOURCE10:pubEdits},complete_JSON_inverse:jsonEdits,complete_SOURCE_union:sourceRows,direct_SOURCE_obligations:sourceEvidence,SOURCE_union_before:oldMap.source_files_count,SOURCE_union_after:sourceRows.length,archive_roots_before:oldMap.archive_requested_roots,archive_roots_after:sourceRows.length+10,complete_step_evidence:{combined64:ca.steps.map((s,i)=>({ordinal:i+1,name:s.name,run_characters:s.run.length,before:id(cb.steps[i].raw),after:id(s.raw),unchanged:cb.steps[i].raw===s.raw})),publicSOURCE10:pa.steps.map((s,i)=>({ordinal:i+1,name:s.name,run_characters:s.run.length,before:id(pb.steps[i].raw),after:id(s.raw),unchanged:pb.steps[i].raw===s.raw}))},checks,check_count:checks.length,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,refs_written:false};
}
