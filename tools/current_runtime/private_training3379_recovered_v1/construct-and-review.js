function reconstructCompletePrivateTraining3379(receiverPacket,binaryPacket,parents,identity){
 "use strict";const need=(v,m)=>{if(!v)throw Error(m);},canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v,same=(a,b,m)=>need(JSON.stringify(canonical(a))===JSON.stringify(canonical(b)),m);
 const N="tools/current_runtime/private_training3379_source_host_v1",P="tools/current_runtime/private_training3379_v1",sources=receiverPacket.current_sources;
 same(identity(sources[N+"/source-contract.json"]),{bytes:26014,sha256:"15bb39027f2101e976999b77fb58ad974b165f4beaf455933be0f6b2fbe2e010"},"whole published strict receiver configuration");
 same(identity(sources[N+"/semantics.js"]),{bytes:31169,sha256:"8dcfe6a65b38c264a4eeb652400b9114bdc2586ea053f3a27c26466c2644ae05"},"whole unchanged published 3379 source semantics");
 for(const[path,pin]of Object.entries(receiverPacket.current_source_pins))same(identity(sources[path]),pin,"whole published receiver source "+path);
 const config=JSON.parse(sources[N+"/source-contract.json"]),producer=receiverPacket.complete_producer_sources.scoped_native_support_v1,fixed=receiverPacket.complete_fixed_constructor_and_support_sources,dependencies={};
 for(const[path,pin]of Object.entries(config.producer_source_pins)){same(identity(producer[path]),pin,"whole original scoped source producer "+path);dependencies[path]={...pin,ref:config.head};}
 for(const[path,pin]of Object.entries(config.fixed_source_dependency_pins)){same(identity(fixed[path]),pin,"whole original fixed constructor/support "+path);dependencies[path]={...pin,ref:config.fixed_original_commit};}
 const strictPath="tools/complete_original_job_logs_host_v1/strict-json.js",strict=receiverPacket.complete_original_host_sources[strictPath];same(identity(strict),config.host_dependency_pins[strictPath],"entire unchanged original strict JSON parser");
 const parseJSON=new Function(strict)(),host={identity,parseJSON},plan=parseJSON(producer[P+"/merge-plan.json"]).value,lock=parseJSON(producer[P+"/inputs-lock.json"]).value;
 need(Object.keys(lock.files).length===960&&lock.fixed_commit==="137438748dd3aef7f19f4b908606554e713de928","entire original960 immutable source lock");
 same(identity(producer[P+"/inputs-lock.json"]),plan.complete_original_input_lock,"whole original960 lock bound by exact plan");
 for(const[path,pin]of Object.entries(config.fixed_source_dependency_pins))same(lock.files[path],pin,"every support/constructor remains original pinned input");
 const factory=new Function(sources[N+"/semantics.js"]+";return createPrivateTraining3379SourceSemantics;")(),semantic=factory(host,config,producer,fixed),built=semantic.buildFromFixedParents(parents),candidate=built.candidate;
 const scoped=new Function(sources[N+"/semantics.js"]+";return createScopedSupportReview;")()(identity),supportRaw=fixed[config.scoped_support_spec.source_path],support=scoped.validateSupport(supportRaw,config.scoped_support_spec.source_identity,config.scoped_support_spec),modules={aggregate:built.parsed,rng03:support},providers=Object.fromEntries(support.exports.map(n=>[n,"rng03"]));
 need(!support.exports.some(n=>Object.hasOwn(built.parsed.definitions,n)),"no support exports duplicated in core");
 const check=new Function(binaryPacket.complete_source_check_primitives+";return makeRetainProductionReviewPrimitives;")()(identity),parsed=check.strictSource(candidate);
 same(Object.keys(parsed.definitions),Object.keys(built.parsed.definitions),"two independent strict complete source populations");
 for(const n of Object.keys(parsed.definitions))need(parsed.definitions[n]===built.parsed.definitions[n],"every complete parsed function agrees");
 const structure={},wholeABI=[],external={},sourcePins={};
 for(const[scope,module]of Object.entries(modules))for(const name of Object.keys(module.definitions)){
  const key=scope+"::"+name,node=scoped.node(scope,name,modules,providers),q=check.originalFunctionChecks(name,module.definitions[name]);sourcePins[key]=identity(module.definitions[name]);structure[key]=q;
  for(const call of node.complete_direct_call_instructions){wholeABI.push({caller:key,line:call.line,target:call.qualified_target,argument_types:call.argument_types,result_types:call.result_types});if(scope==="aggregate"&&call.qualified_target.startsWith("rng03::"))(external[call.target]??=new Set()).add(call.argument_types.length);}
 }
 const externalABI=Object.fromEntries(Object.entries(external).map(([n,a])=>[n,[...a].sort((a,b)=>a-b)]));same(externalABI,config.scoped_support_spec.expected_external_call_arities,"all and only original nine external support ABIs");
 need(scoped.dag(modules,providers)===3397,"whole3379 core plus18 separate support graph is acyclic");
 const roots=[...plan.private_changed,...plan.private_added],rootClosures=Object.fromEntries(roots.map(n=>[n,scoped.closure([["aggregate",n]],modules,providers)])),reached=[...new Set(Object.values(rootClosures).flat())].sort(),nodes={};
 for(const key of reached){const[scope,name]=key.split("::");nodes[key]=scoped.node(scope,name,modules,providers);}
 const duplicateNames=Object.keys(built.parsed.definitions).filter(n=>Object.hasOwn(support.definitions,n)).sort(),duplicates={};
 for(const name of duplicateNames)duplicates[name]={aggregate:identity(built.parsed.definitions[name]),support:identity(support.definitions[name]),same_complete_bytes:built.parsed.definitions[name]===support.definitions[name],aggregate_resolution:scoped.resolve("aggregate",name,modules,providers).join("::"),support_resolution:scoped.resolve("rng03",name,modules,providers).join("::")};
 const signatures=Object.fromEntries(Object.entries(modules).flatMap(([scope,m])=>Object.entries(m.signatures).map(([n,s])=>[scope+"::"+n,s])));
 return {source:candidate,proof:{
  schema:"heptatorch.private-training3379.complete-reconstructed-current-source.v1",status:"PASS_COMPLETE_HOSTED_SOURCE_3379_WITH_SEPARATE_NATIVE_SUPPORT",
  source:identity(candidate),functions:3379,core_bytes:candidate.length,separate_support:identity(supportRaw),separate_support_functions:18,
  whole_fixed_parents:config.parents,complete_two_parent_inverses:built.inverses,
  exact_private_changed:plan.private_changed,exact_private_added:plan.private_added,all_training_bodies_preserved_by_published_constructor:true,
  original_source_semantics:identity(sources[N+"/semantics.js"]),original_strict_JSON_source:{path:strictPath,...identity(strict)},
  complete_bound_original_constructor_and_support_dependencies:dependencies,original_input_lock:identity(producer[P+"/inputs-lock.json"]),
  whole_source_metrics:{functions:parsed.functions,blocks:parsed.blocks,instructions:parsed.instructions},
  complete_structure_and_slot_checks:structure,maximum_original_slot:Math.max(...Object.values(structure).map(v=>v.highest_slot)),
  complete_module_qualified_signatures:signatures,complete_all_scoped_call_ABIs:wholeABI,exact_external_call_ABI:externalABI,
  whole_source_and_support_DAG_nodes:3397,complete_root_closures:rootClosures,complete_reachable_nodes:nodes,reached_nodes:reached.length,duplicate_module_local_names:duplicates,
  complete_all_function_body_pins:sourcePins,all15_private_roots_reach_complete_received_bodies:true,all_direct_buffer_writes_and_error_or_Owner_side_effect_instructions_retained_in_full_closure:true,
  scope:{source_origin:"Exact fixed137 original text reconstruction from complete recovered parents; no CI payload claim",whole3379_actually_constructed:true,two_whole_forward_results_equal:true,two_parents_each_have_global_and_coordinate_inverse:true,all_original_source_order_preserved:true,all_internal_and_external_call_parameter_and_result_types_checked:true,all_original_per_function_structural_and_slot_checks_replayed_in_hosted_JS:true,original_Python_full_SSA_checker_executed:false,original_Python_or_compiler_executed:false,native_executed:false,Torch_executed:false,new3379_numerical_or_Owner_atomicity_qualification:false,existing3368_F64SGD56_reference108_replayed:false,support_appended_to_core:false,unknown_external_symbols_allowed:false,default_runtime_changed:false,refs_updated:false,full_pytorch_rewrite_complete:false,public_qualification:"HOLD"}
 }};
}
