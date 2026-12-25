const SHARED_UA_REVIEW_PINS = {
  "program": {
    "path": "continuation/main64_shared_ua_entry_source_v1/apply_source.py",
    "blob_sha": "5012e8c603ad20c51630bba4ea1c6d50bce9e1b0",
    "bytes": 43636,
    "sha256": "5a4487471673105366cacffc8942aa52cc87952317edadb9d2f88d42b7949dc0"
  },
  "input": {
    "path": "continuation/main64_shared_ua_entry_source_v1/input.json",
    "blob_sha": "47bbc3de77ce5a6e600480b157fb3cd6ae500159",
    "bytes": 271683,
    "sha256": "f94ab2f1974d00cab65989242d396d9e7e0ce76918c4da437893ad35f211dca7"
  },
  "derivation": {
    "path": "continuation/main64_shared_ua_entry_source_v1/complete-source-derivation.json",
    "blob_sha": "3c3400a31b4bd0d1cb3c33e0d2be01c63c5874b9",
    "bytes": 578514,
    "sha256": "fc97c97cbf148635ab963f1aafd748b47f8ec022c420d4e7749d8a7ac140fb50"
  },
  "foundation": {
    "path": "continuation/main_f32_current86_pool_rank4_v1/review_source.js",
    "blob_sha": "89b4c0281376a77a4e8b98659b19db34934304fe",
    "bytes": 34127,
    "sha256": "4c539251f3aff11a06e3d015cfa78d268d16473e8b37e1c756b0cf83a9253ec2"
  },
  "model": {
    "path": "continuation/main64_shared_ua_entry_source_v1/review_source_model.js",
    "blob_sha": "e254edd97af4ba2551340ecaea24c4de1fe808af",
    "bytes": 20538,
    "sha256": "e951620b5d56e9eb1c7019f045a137ac8e04f365c6d327c0729232e574c24d7c"
  },
  "restore": {
    "path": "continuation/main64_shared_ua_entry_source_v1/draft-interface-v1/restore-parent82-and-client14.json",
    "blob_sha": "7d6c6015397a12653144a9422caa2ab90e77b08c",
    "bytes": 76706,
    "sha256": "f5a33f084fbea0bea48b8c01499342202595e76a8833e37ee0e6431980221c43"
  },
  "after_runtime": {
    "path": "continuation/main64_shared_ua_entry_source_v1/after/runtime.parts.json",
    "blob_sha": "6132e6cd7555dff070bb0ca70a84c5ad2695dbd7",
    "bytes": 8293,
    "sha256": "8adc5670701bec4f69efa2aba026e88f10ad08b34ce0cdfed9e39538bc6b3ec9"
  }
};

async function reviewSharedUAEntrySource(IO,H) {
  "use strict";
  const PINS=SHARED_UA_REVIEW_PINS;
  const canon=x=>x&&typeof x==="object"?(Array.isArray(x)?x.map(canon):Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])]))):x;
  const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
  let assertions=0;
  function need(ok,message){assertions++;if(!ok)throw Error(message);}
  function pinIdentity(pin){return{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256};}
  const exactIdentityCache=new Map();
  function identity(raw){need(typeof raw==="string","whole UTF8 text required");if(exactIdentityCache.has(raw))return exactIdentityCache.get(raw);const value=H.identity(raw);exactIdentityCache.set(raw,value);return value;}
  const AH=Object.assign({},H,{identity});
  const facts=new Map(),bodies=new Map();
  let oversized=null;
  function pinCheck(pin){need(pin&&typeof pin.path==="string"&&pin.path.length>0&&!pin.path.startsWith("/")&&!pin.path.split("/").includes("..")&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&/^[0-9a-f]{64}$/.test(pin.sha256)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0,"exact path plus three identities");}
  async function read(pin){
    pinCheck(pin);
    if(facts.has(pin.path))need(same(facts.get(pin.path),pin),"same path retains all fixed identity fields");
    let raw;
    if(bodies.has(pin.blob_sha)){raw=bodies.get(pin.blob_sha);}
    else if(pin.bytes>1048576){
      need(oversized&&pin.path===oversized.original_path&&same(pinIdentity(pin),oversized.whole),"oversized body has its explicit complete original carrier");
      const manifest=JSON.parse(await read(oversized.manifest));
      need(same(manifest.original||manifest.whole,oversized.whole)&&manifest.original_path===oversized.original_path&&same(manifest.parts,oversized.parts)&&manifest.schema===oversized.schema,"oversized original manifest complete identity and every part");
      const parts=[];let offset=0;
      for(const p of oversized.parts){need(p.offset===offset&&p.bytes<=1048576,"exact bounded original all11 part offsets");const part=await read({path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});parts.push(part);offset+=identity(part).bytes;}
      raw=parts.join("");need(offset===pin.bytes,"all oversized bytes joined");
    }else raw=await IO.read(pin);
    need(same(identity(raw),pinIdentity(pin)),"whole three identities "+pin.path);
    facts.set(pin.path,pin);bodies.set(pin.blob_sha,raw);return raw;
  }
  const rawP=await read(PINS.program),I=JSON.parse(await read(PINS.input)),D=JSON.parse(await read(PINS.derivation));
  need(I.schema==="heptatorch.main64.shared-UA-entry.input.v1"&&I.profile==="main64-shared-ua-entry-public-source-v1"&&I.execution_ready===true,"explicit runnable SOURCE identity contract only");
  need(D.schema==="heptatorch.main64.shared-UA-entry.complete-source-derivation.v1"&&D.profile===I.profile&&same(I.program,PINS.program)&&same(D.program,PINS.program)&&same(I.derivation,PINS.derivation),"whole program/input/derivation binding");
  const rawParent=await read(I.parent_program),PI=JSON.parse(await read(I.parent_input)),PD=JSON.parse(await read(D.parent_derivation)),PR=JSON.parse(await read(I.parent_ready));
  need(same(D.parent_program,I.parent_program)&&same(D.parent_input,I.parent_input)&&same(D.parent_ready,I.parent_ready),"complete current parent role pins");
  need(same(PI.program,I.parent_program)&&same(PI.derivation,D.parent_derivation),"parent exact executing source and full derivation");
  need(PI.file_count===813&&PI.python_files===102&&PI.files.length===813,"all original813 dependencies, original102 Python inputs");
  need(PR&&typeof PR==="object"&&same(PI.source82,PD.source82_after)&&same(PI.client14,PD.client14),"complete sealed parent and actual maps");
  const CI=JSON.parse(await read(I.component.input)),CD=JSON.parse(await read(I.component.derivation)),CR=JSON.parse(await read(I.component.ready));
  need(same(CI.derivation,I.component.derivation)&&same(CD.parent_derivation,D.parent_derivation)&&CI.files.length===17&&CI.selected_files===17,"full component bound to this exact parent");
  need(same(CI.program,CD.inputs.transform)&&same(CR.execution_source.input,I.component.input)&&same(CR.execution_source.derivation,I.component.derivation),"complete component READY/source role agreement");
  for(const role of ["before","after","helper","transform"])need(same(CR.execution_source[role],CD.inputs[role]),"whole component role "+role);
  const FC=JSON.parse(await read(PD.function_component.input));oversized=FC.original_all11;
  need(oversized&&oversized.parts.length===2&&oversized.whole.bytes===1175802,"original complete all11 effect proof retains both exact parts");
  const constants={PARENT:I.parent_program,PARENT_INPUT:I.parent_input,PARENT_READY:I.parent_ready,COMPONENT_READY:I.component.ready,COMPONENT_INPUT:I.component.input,COMPONENT_DERIVATION:I.component.derivation,PROJECTION:I.projection,GRAPH:I.graph,OBJECT_PROGRAM:D.original_object_domain_program,OBJECT_CONTRACT:D.original_object_contract,RETAINED_CONTRACT_INPUT:D.retained68.input,ORIGINAL_LIMITS:I.original14_limits};
  for(const[name,value]of Object.entries(constants)){const matches=[...rawP.matchAll(new RegExp("^"+name+" = (.+)$","gm"))];need(matches.length===1&&same(JSON.parse(matches[0][1]),value),"complete actual Python role constant "+name);}
  need(rawP.includes('SCHEMA = "'+I.schema+'"')&&rawP.includes('PROFILE = "'+I.profile+'"'),"actual fixed source schema and profile");
  const required=[...PI.files,...CI.files,...Object.entries(constants).filter(([n])=>n!=="ORIGINAL_LIMITS").map(([,v])=>v),PINS.derivation,PINS.program,D.original_stack_inspector,...Object.values(D.complete_static_call_graphs),...D.after_files.map(x=>x.pin)];
  const runtime=new Map();
  for(const pin of required){pinCheck(pin);if(runtime.has(pin.path))need(same(runtime.get(pin.path),pin),"runtime union exact overlapping path");runtime.set(pin.path,pin);}
  const runtimeFiles=[...runtime.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
  need(same(runtimeFiles,I.files)&&I.file_count===843&&I.python_files===113&&I.full_file_bytes===100007413,"exact843 runtime union,113 Python,full bytes");
  need(I.files.reduce((n,p)=>n+p.bytes,0)===I.full_file_bytes&&I.files.filter(p=>p.path.endsWith(".py")).length===I.python_files,"actual complete input census");
  for(let index=0;index<I.files.length;index++){await read(I.files[index]);if((index+1)%64===0&&typeof IO.progress==="function")await IO.progress({phase:"complete-runtime",completed:index+1,total:I.files.length});}
  for(const key of ["actual_CPython_executed","actual_compile_executed","actual_native_executed","qualification_transferred"])need(I[key]===false,"no runtime qualification "+key);
  need(Object.keys(I.original14_limits).length===14&&same(I.original14_limits,PI.original14_limits)&&same(I.original14_limits,D.original14_limits)&&same(I.original14_limits,CI.original_limits)&&same(I.original14_limits,CD.original14_limits),"all original fourteen limits unchanged");
  for(const key of D.retained_parent_keys)need(Object.prototype.hasOwnProperty.call(PD,key)&&same(D.retained_parent_bindings[key],PD[key]),"entire retained ancestor field "+key);
  need(same(PD.source82_after,D.source82_before)&&same(PD.client14,D.client14)&&same(PD.after_runtime,D.before_runtime)&&same(PD.after_counts,D.before_counts),"exact physical finalseven parent endpoints");
  need(same(I.source82,D.source82_after)&&same(I.client14,D.client14)&&same(I.source_runtime,D.after_runtime)&&same(I.source_counts,D.after_counts),"all current SOURCE/client/count identities");
  const retained=JSON.parse(await read(D.retained68.input));
  need(retained.retained_commit===D.retained68.commit&&retained.retained_tree===D.retained68.tree&&same(retained.retained_files,D.retained68.files)&&D.retained68.files.length===68&&same(retained.limits,I.original14_limits),"all68 retained descriptors and original checkout preserved");
  const foundationRaw=await read(PINS.foundation);
  const F=Function(foundationRaw+";return {parseCompleteHIA,completePythonDefinitions}")();
  const beforeDefs=F.completePythonDefinitions(rawParent).filter(x=>x.indent===0),afterDefs=F.completePythonDefinitions(rawP).filter(x=>x.indent===0);
  const derivation=D.complete_program_derivation;
  need(same(derivation.before,I.parent_program)&&same(derivation.after,PINS.program),"complete production whole-file provenance");
  let forward=rawParent;
  for(const edit of derivation.literal_edits){need(typeof edit.before==="string"&&edit.before.length>0&&forward.split(edit.before).length===2,"unique entire program forward literal");forward=forward.replace(edit.before,edit.after);}
  need(forward===rawP,"complete new program forward equal");
  for(const edit of derivation.literal_edits.slice().reverse()){need(edit.after.length>0&&forward.split(edit.after).length===2,"unique entire program inverse literal");forward=forward.replace(edit.after,edit.before);}
  need(forward===rawParent,"complete program inverse restores original parent");
  const functionIdentities=defs=>defs.map(x=>({name:x.name,identity:identity(x.body)}));
  need(same(functionIdentities(beforeDefs),derivation.complete_before_functions)&&same(functionIdentities(afterDefs),derivation.complete_after_functions),"every complete before and after Python definition");
  for(const row of derivation.exact_preserved_top_level_functions){const a=beforeDefs.find(x=>x.name===row.name),b=afterDefs.find(x=>x.name===row.name);need(a&&b&&a.body===b.body&&same(identity(a.body),row.identity),"entire preserved function "+row.name);}
  need(derivation.exact_preserved_top_level_functions.length===5&&afterDefs.length===16,"five full parent functions retained and sixteen new top-level definitions");
  const projectionRaw=await read(I.projection),graphRaw=await read(I.graph);
  const projectionDefs=F.completePythonDefinitions(projectionRaw).filter(x=>x.indent===0),graphDefs=F.completePythonDefinitions(graphRaw).filter(x=>x.indent===0);
  need(projectionDefs.some(x=>x.name==="apply_complete")&&projectionDefs.some(x=>x.name==="audit_function")&&projectionDefs.some(x=>x.name==="specialize"),"explicit original u32 audit and six-mode projection implementation");
  need(graphDefs.length===1&&graphDefs[0].name==="complete_graph"&&!graphRaw.includes("specialize("),"complete mode-blind graph helper");
  const fn=name=>{const v=afterDefs.find(x=>x.name===name);need(v,"actual function "+name);return v.body;};
  need(fn("construct").includes("parent = P.read_source(")&&fn("construct").indexOf("parent = P.read_source(")<fn("construct").indexOf("new_unit, helper, projection"),"real complete parent read precedes current transform");
  need(fn("construct").includes("batchnorm_output, closed_round_output)")&&fn("services").includes("P.services(closed_round_binding[1], closed_round_binding[3])"),"original twenty arguments and original services path");
  need(fn("bind").includes("sys.flags.no_site")&&fn("bind").includes("sys.flags.isolated")&&fn("bind").includes("sys.dont_write_bytecode")&&fn("bind").includes("not sys.flags.optimize"),"real strict interpreter gate preserved");
  for(const name of ["calculate","run_source","read_source"]){const header=fn(name).split("):",1)[0];const args=header.slice(header.indexOf("(")+1).replace(/\s+/g,"").split(",");need(args.length===21&&args.at(-2)==="closed_round_output"&&args.at(-1)==="output","actual21 positional API "+name);}
  need(fn("read_source").includes("calculate(")&&fn("run_source").includes("read_source("),"whole independent current recomputation and readback remain");

  const PLAN=JSON.parse(await read(PINS.restore));
  need(PLAN.schema==="heptatorch.shared-UA-parent-complete-physical-locators.v1"&&same(PLAN.parent_derivation,D.parent_derivation)&&same(PLAN.parent_runtime_carrier,D.parent_runtime_carrier),"fixed exact restoration from full current parent bytes");
  const locators=PLAN.locators,physical=new Map();
  for(const mapping of [locators.source,locators.clients])for(const loc of Object.values(mapping)){
    const ps=loc.kind==="whole"?[loc.pin]:loc.parts.map(x=>x.pin);
    for(const p of ps){if(physical.has(p.path))need(same(physical.get(p.path),p),"complete locator path agreement");physical.set(p.path,p);}
  }
  need(physical.size===PLAN.physical_files&&[...physical.values()].reduce((n,p)=>n+p.bytes,0)===PLAN.physical_bytes,"all125 complete restoration carriers and byte census");
  async function restore(mapping,expected){
    need(same(Object.keys(mapping).sort(),Object.keys(expected).sort()),"complete logical restoration path set");
    const result={};
    for(const path of Object.keys(mapping)){
      const loc=mapping[path];let raw;
      need(same(loc.whole,expected[path]),"complete locator endpoint "+path);
      if(loc.kind==="whole")raw=await read(loc.pin);
      else{
        need(loc.kind==="parts"&&Array.isArray(loc.parts)&&loc.parts.length>0,"explicit complete parts locator");
        let offset=0;const pieces=[];
        for(const row of loc.parts){need(row.offset===offset,"whole source part offset "+path);const text=await read(row.pin);pieces.push(text);offset+=identity(text).bytes;}
        raw=pieces.join("");need(offset===expected[path].bytes,"complete source joined length "+path);
      }
      need(same(identity(raw),expected[path]),"whole logical source three identities "+path);result[path]=raw;
    }
    return result;
  }
  const before=await restore(locators.source,D.source82_before),clients=await restore(locators.clients,D.client14);
  need(Object.keys(before).length===82&&Object.keys(clients).length===14,"physical82 and separate client14 domains");
  const runtimeParts=JSON.parse(await read(PINS.after_runtime));
  need(runtimeParts.schema==="heptatorch.complete-utf8-parts.v1"&&same(runtimeParts.original,D.after_runtime)&&same(PINS.after_runtime,D.published_after_runtime_carrier)&&runtimeParts.parts.length===22,"complete new aggregate physical carrier");
  let partOffset=0;const afterPieces=[];
  for(let i=0;i<runtimeParts.parts.length;i++){const row=runtimeParts.parts[i];need(row.ordinal===i&&row.byte_offset===partOffset&&row.pin.bytes<=700000,"complete bounded new aggregate part");const text=await read(row.pin);afterPieces.push(text);partOffset+=identity(text).bytes;}
  const actualAfterRuntime=afterPieces.join("");
  need(partOffset===runtimeParts.whole_bytes&&same(identity(actualAfterRuntime),D.after_runtime),"entire physical4397 aggregate three identities");
  const K=Function("return "+await read(CD.inputs.transform))()(AH);
  const model=Function(await read(PINS.model)+";return createSharedUASourceIntegration")()(AH,F,K);
  const start=model.start(before,clients,PD,CD),units=[];
  for(let i=0;i<64;i++){units.push(model.unit(i,before,start,PD,CD));if(typeof IO.progress==="function"&&(i+1)%8===0)await IO.progress({phase:"complete-source-units",completed:i+1,total:64});}
  const contract=JSON.parse(await read(D.original_object_contract));
  const computed=model.finish(start,units,PD,CD,contract);
  need(start.after["tools/current_runtime/source/runtime.hepta"]===actualAfterRuntime,"derived full aggregate equals every independent published byte");
  need(same(start.source82Before,D.source82_before)&&same(start.source82After,D.source82_after)&&same(start.client14,D.client14),"all physical source82/client14 maps");
  need(same(start.changedSourcePaths,D.changed_source_paths)&&start.manifestNameSuffix===D.manifest_name_suffix&&same(start.changedFunctions,D.changed_functions)&&same(start.addedFunction,D.added_function),"exact only aggregate/manifest/unit28 and six/add-one bodies");
  for(const row of D.after_files)need(await read(row.pin)===start.after[row.source_path],"independent complete candidate body "+row.source_path);
  need(same(computed.counts.before,D.before_counts)&&same(computed.counts.after,D.after_counts)&&same(computed.deltas,D.source_deltas),"all counts and all source-only deltas independently recomputed");
  need(same(computed.module_plan,D.module_plan)&&same(computed.beforeCallers,D.actual_complete_before_callers)&&same(computed.afterCallers,D.actual_complete_after_callers)&&same(computed.edgeChanges,D.complete_caller_edge_changes),"entire64 module/ABI/caller plans and every unpruned changed edge");
  need(computed.all64_new_name_collision_checks_passed&&computed.all63_other_units_byte_identical&&computed.all14_clients_byte_identical&&computed.all82_whole_inverse_equal,"whole collision/preservation/inverse gates");
  const graphProof={};
  for(const name of ["before","after"]){
    const expected=JSON.parse(await read(D.complete_static_call_graphs[name])),actual=computed.graphs[name];
    need(same(actual,expected),"every complete graph node/edge/topological/self-exclusion value "+name);
    need(actual.mode_specialization_used_for_graph===false&&actual.compiled_frames_or_stack_bytes_supplied===false&&actual.node_count===actual.complete_acyclic_topological_resolution.length,"full mode-blind acyclic original-inspector graph "+name);
    const order=new Map(actual.complete_acyclic_topological_resolution.map((k,i)=>[k,i]));
    need(order.size===actual.node_count&&Object.keys(actual.nodes).length===actual.node_count,"complete graph unique ordered nodes "+name);
    let edgeCount=0;
    for(const [key,node]of Object.entries(actual.nodes)){need(Array.isArray(node)&&node.length===3&&typeof node[0]==="string"&&typeof node[1]==="boolean"&&Array.isArray(node[2]),"complete graph row shape");for(const target of node[2]){need(order.has(key)&&order.has(target)&&order.get(target)<order.get(key),"all graph call dependencies precede each caller");edgeCount++;}}
    need(edgeCount===actual.edge_count,"all graph edges counted "+name);
    graphProof[name]={pin:D.complete_static_call_graphs[name],node_count:actual.node_count,edge_count:actual.edge_count,complete_acyclic_topological_resolution_count:order.size,direct_self_calls_excluded:actual.source_direct_self_calls_excluded_by_original_inspector,all_values_recomputed_and_compared:true,all_edges_checked_against_complete_topology:true,mode_pruning:false,machine_frames_observed:false};
    need(same(computed.objectDomains[name],D["original_object_domain_"+name]),"complete real source82 original52 partition "+name);
  }
  const stackRaw=await read(D.original_stack_inspector);
  need(stackRaw===before["tools/stack_budget/inspect_stack.py"]&&stackRaw===start.after["tools/stack_budget/inspect_stack.py"],"entire original actual-object stack inspector unchanged");
  need(same(contract.limits,D.original14_limits)&&computed.objectDomains.after.counts.original_units===52&&computed.objectDomains.after.counts.current_units===64,"original52 and current64 complete object domains");
  need(same(CD.expected_integration_counts,computed.counts.after),"component arithmetic equals actual complete integration census");
  const namesOf=value=>Array.isArray(value)?value.map(x=>typeof x==="string"?x:x.name):Object.keys(value||{});
  const oldScopeNames=namesOf(PD.complete_scope_functions),oldGuardNames=namesOf(PD.complete_guard_functions);
  need(computed.actual_CPython_executed===false&&computed.actual_native_executed===false&&computed.qualification_transferred===false,"source-only measured boundaries");
  const projectionFunctionFacts=projectionDefs.map(x=>({name:x.name,identity:identity(x.body)})),graphFunctionFacts=graphDefs.map(x=>({name:x.name,identity:identity(x.body)}));
  const completeFiles=[...facts.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
  const unique=new Map();for(const pin of completeFiles){if(unique.has(pin.blob_sha))need(same(pinIdentity(unique.get(pin.blob_sha)),pinIdentity(pin)),"equal whole blob identities across paths");unique.set(pin.blob_sha,pin);}
  const totals={whole_logical_files:completeFiles.length,whole_unique_blobs:unique.size,whole_logical_bytes:completeFiles.reduce((n,p)=>n+p.bytes,0),whole_unique_bytes:[...unique.values()].reduce((n,p)=>n+p.bytes,0),runtime_files:I.file_count,runtime_python_files:I.python_files,runtime_bytes:I.full_file_bytes,parent_runtime_files:PI.file_count,component_complete_files:CI.files.length,source82_files:82,client14_files:14,physical_aggregate_parts:runtimeParts.part_count,retained_descriptors:68};
  return {
    schema:"heptatorch.main64.shared-UA-entry.complete-source-review.v1",
    status:"PASS_COMPLETE_SHARED_UA_SOURCE_AND_STATIC_PRODUCTION_INTERFACE_ONLY",
    bindings:{program:PINS.program,input:PINS.input,derivation:PINS.derivation,parent_program:I.parent_program,parent_input:I.parent_input,parent_ready:I.parent_ready,parent_derivation:D.parent_derivation,component:I.component,projection:I.projection,graph:I.graph,model:PINS.model,foundation:PINS.foundation,restore:PINS.restore,after_runtime_carrier:PINS.after_runtime},
    checks:{review_assertions:assertions,source_model_assertions:computed.checks,total:assertions+computed.checks},
    totals,
    before_counts:computed.counts.before,after_counts:computed.counts.after,
    before_runtime:D.before_runtime,after_runtime:D.after_runtime,
    source_deltas:computed.deltas,
    source82_before:D.source82_before,source82_after:D.source82_after,client14:D.client14,
    complete_module_plan:computed.module_plan,
    complete_before_callers:computed.beforeCallers,complete_after_callers:computed.afterCallers,complete_caller_edge_changes:computed.edgeChanges,
    complete_static_graph_readback:graphProof,
    original_object_domain_before:computed.objectDomains.before,original_object_domain_after:computed.objectDomains.after,
    complete_program_derivation:{whole_forward_and_inverse:true,preserved_functions:derivation.exact_preserved_top_level_functions,before_functions:derivation.complete_before_functions,after_functions:derivation.complete_after_functions,projection_functions:projectionFunctionFacts,graph_functions:graphFunctionFacts,CPython_executed:false},
    retention:{parent_runtime_exact:true,all82_whole_inverse:true,other63_units_whole_equal:true,all14_clients_whole_equal:true,all4396_original_ABIs_preserved:true,all4390_other_bodies_whole_equal:true,all94_original_unit28_exports_and_order_preserved:true,parent_capsule_and_scope_fields:D.retained_parent_keys,scope_names:oldScopeNames,guard_names:oldGuardNames,retained68:D.retained68,all_original14_limits:D.original14_limits},
    complete_files:completeFiles,
    boundaries:{old_closed_parent_or_component_entry_reexecuted:false,actual_CPython_executed:false,actual_compiler_or_linker_executed:false,actual_two_cold_executed:false,actual_physical_original_object_admission_executed:false,actual_machine_stack_metadata_or_path_bound:false,actual_numeric_or_Torch_qualification:false,qualifications_transferred:false,case_population_extended:false,protocol_or_memory_population_extended:false,scalar_cleanup_mixed_in:false,source_graph_has_no_mode_pruning:true,actual_runtime_duration_and_report_capacity_pending:true}
  };
}
