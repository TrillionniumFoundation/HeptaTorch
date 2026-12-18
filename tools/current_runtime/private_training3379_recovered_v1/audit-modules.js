function auditWholeScopedHiaModules(candidate,aggregateProfile,rootNames,receiverPacket,structureChecks,identity){
 "use strict";const need=(v,m)=>{if(!v)throw Error(m);},canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v,same=(a,b,m)=>need(JSON.stringify(canonical(a))===JSON.stringify(canonical(b)),m);
 need(aggregateProfile&&Number.isSafeInteger(aggregateProfile.functions)&&aggregateProfile.functions>0&&Number.isSafeInteger(aggregateProfile.bytes)&&aggregateProfile.bytes>0&&/^[a-f0-9]{64}$/.test(aggregateProfile.sha256),"one complete caller-fixed aggregate identity and census");
 same(identity(candidate),{bytes:aggregateProfile.bytes,sha256:aggregateProfile.sha256},"entire caller-fixed aggregate bytes");
 const N="tools/current_runtime/private_training3379_source_host_v1",src=receiverPacket.current_sources,configRaw=src[N+"/source-contract.json"],semRaw=src[N+"/semantics.js"];
 same(identity(configRaw),{bytes:26014,sha256:"15bb39027f2101e976999b77fb58ad974b165f4beaf455933be0f6b2fbe2e010"},"whole original support/ABI contract");
 same(identity(semRaw),{bytes:31169,sha256:"8dcfe6a65b38c264a4eeb652400b9114bdc2586ea053f3a27c26466c2644ae05"},"whole unchanged module parser/resolver/ABI helper");
 same(identity(structureChecks),{bytes:8296,sha256:"e4102cbbb70a990ac9c29010553f6b72c66ba99802e8d2e6652fad78e2b9670f"},"whole original structural and slot checker");
 const config=JSON.parse(configRaw);for(const[path,pin]of Object.entries(receiverPacket.current_source_pins))same(identity(src[path]),pin,"every original complete current code source");
 const fixed=receiverPacket.complete_fixed_constructor_and_support_sources;for(const[path,pin]of Object.entries(config.fixed_source_dependency_pins))same(identity(fixed[path]),pin,"entire original constructor/support source "+path);
 const supportRaw=fixed[config.scoped_support_spec.source_path],scoped=new Function(semRaw+";return createScopedSupportReview;")()(identity),support=scoped.validateSupport(supportRaw,config.scoped_support_spec.source_identity,config.scoped_support_spec),built={parsed:scoped.parse(candidate)},modules={aggregate:built.parsed,rng03:support},providers=Object.fromEntries(support.exports.map(n=>[n,"rng03"])),binaryPacket={complete_source_check_primitives:structureChecks};
 need(candidate.startsWith("hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n")&&built.parsed.functions===aggregateProfile.functions&&support.functions===18,"entire exact core and original independent support populations");
 need(!support.exports.some(n=>Object.hasOwn(built.parsed.definitions,n)),"no duplicate global support export");
 need(Array.isArray(rootNames)&&rootNames.length>0&&new Set(rootNames).size===rootNames.length&&rootNames.every(n=>typeof n==="string"&&Object.hasOwn(built.parsed.definitions,n)),"all distinct caller-required complete root definitions");
 const plan={private_changed:rootNames,private_added:[]};
 const check=new Function(binaryPacket.complete_source_check_primitives+";return makeRetainProductionReviewPrimitives;")()(identity),parsed=check.strictSource(candidate);
 same(Object.keys(parsed.definitions),Object.keys(built.parsed.definitions),"two independent strict complete source populations");
 for(const n of Object.keys(parsed.definitions))need(parsed.definitions[n]===built.parsed.definitions[n],"every complete parsed function agrees");
 const structure={},wholeABI=[],external={},sourcePins={};
 for(const[scope,module]of Object.entries(modules))for(const name of Object.keys(module.definitions)){
  const key=scope+"::"+name,node=scoped.node(scope,name,modules,providers),q=check.originalFunctionChecks(name,module.definitions[name]);sourcePins[key]=identity(module.definitions[name]);structure[key]=q;
  for(const call of node.complete_direct_call_instructions){wholeABI.push({caller:key,line:call.line,target:call.qualified_target,argument_types:call.argument_types,result_types:call.result_types});if(scope==="aggregate"&&call.qualified_target.startsWith("rng03::"))(external[call.target]??=new Set()).add(call.argument_types.length);}
 }
 const externalABI=Object.fromEntries(Object.entries(external).map(([n,a])=>[n,[...a].sort((a,b)=>a-b)]));same(externalABI,config.scoped_support_spec.expected_external_call_arities,"all and only original nine external support ABIs");
 need(scoped.dag(modules,providers)===aggregateProfile.functions+18,"whole pinned core plus18 separate support graph is acyclic");
 const roots=[...plan.private_changed,...plan.private_added],rootClosures=Object.fromEntries(roots.map(n=>[n,scoped.closure([["aggregate",n]],modules,providers)])),reached=[...new Set(Object.values(rootClosures).flat())].sort(),nodes={};
 for(const key of reached){const[scope,name]=key.split("::");nodes[key]=scoped.node(scope,name,modules,providers);}
 const duplicateNames=Object.keys(built.parsed.definitions).filter(n=>Object.hasOwn(support.definitions,n)).sort(),duplicates={};
 for(const name of duplicateNames)duplicates[name]={aggregate:identity(built.parsed.definitions[name]),support:identity(support.definitions[name]),same_complete_bytes:built.parsed.definitions[name]===support.definitions[name],aggregate_resolution:scoped.resolve("aggregate",name,modules,providers).join("::"),support_resolution:scoped.resolve("rng03",name,modules,providers).join("::")};
 const signatures=Object.fromEntries(Object.entries(modules).flatMap(([scope,m])=>Object.entries(m.signatures).map(([n,s])=>[scope+"::"+n,s])));
 return {schema:"heptatorch.complete-caller-pinned-core-and-original-rng03.module-ABI.v1",source:identity(candidate),functions:parsed.functions,separate_support:identity(supportRaw),separate_support_functions:18,whole_source_metrics:{functions:parsed.functions,blocks:parsed.blocks,instructions:parsed.instructions},
  complete_structure_and_slot_checks:structure,maximum_original_slot:Math.max(...Object.values(structure).map(v=>v.highest_slot)),complete_module_qualified_signatures:signatures,
  complete_all_scoped_call_ABIs:wholeABI,exact_external_call_ABI:externalABI,whole_source_and_support_DAG_nodes:parsed.functions+18,
  complete_root_closures:rootClosures,complete_reachable_nodes:nodes,reached_nodes:reached.length,duplicate_module_local_names:duplicates,complete_all_function_body_pins:sourcePins,
  scope:{complete_fixed_aggregate_source_received:true,all_core_and_support_call_parameter_and_result_types_verified:true,all_original_module_resolution_and_external_export_guards_preserved:true,complete_required_root_closures_to_terminal_intrinsics_received:true,original_SSA_slot_limit_unchanged:2047,support_appended_to_core:false,unknown_external_calls_allowed:false,original_Python_full_SSA_checker_executed:false,native_executed:false,numerical_qualification:false,public_qualification:"HOLD"}};
}
