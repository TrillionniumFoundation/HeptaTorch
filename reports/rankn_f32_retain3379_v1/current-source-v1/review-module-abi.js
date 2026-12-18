function verifyCompleteCurrentNativeABI(parent,candidate,receiverPacket,identity,makePrimitives) {
 const need=(x,m)=>{if(!x)throw Error("current3408 native interface review: "+m)},p=makePrimitives(identity),same=p.eq;
 need(same(identity(parent),{bytes:11077742,sha256:"c9214eef78282883663fe8b186f5ca98e7905f7ce94ab52ae62365729e40ef2f"}),"whole fixed parent");
 need(same(identity(candidate),{bytes:11114946,sha256:"f4539917249bb2449ceeda894c4b279ffd68af88a96025bac85f30e4a72022d0"}),"whole fixed candidate");
 const namespace="tools/current_runtime/private_training3379_source_host_v1",semantics=receiverPacket.current_sources[namespace+"/semantics.js"],configRaw=receiverPacket.current_sources[namespace+"/source-contract.json"];
 need(same(identity(semantics),{bytes:31169,sha256:"8dcfe6a65b38c264a4eeb652400b9114bdc2586ea053f3a27c26466c2644ae05"}),"whole published original scoped checker");
 need(same(identity(configRaw),{bytes:26014,sha256:"15bb39027f2101e976999b77fb58ad974b165f4beaf455933be0f6b2fbe2e010"}),"whole original support contract");
 const config=JSON.parse(configRaw),spec=config.scoped_support_spec,raw=receiverPacket.complete_fixed_constructor_and_support_sources[spec.source_path],scope=new Function(semantics+";return createScopedSupportReview;")()(identity);
 const core=scope.parse(candidate),old=scope.parse(parent),support=scope.validateSupport(raw,spec.source_identity,spec),modules={aggregate:core,rng03:support},providers=Object.fromEntries(support.exports.map(n=>[n,"rng03"]));
 need(core.functions===3390&&old.functions===3379&&support.functions===18,"complete module populations");
 need(!support.exports.some(n=>Object.hasOwn(core.definitions,n)),"native export names remain external to core");
 need(Object.keys(old.definitions).every(n=>same(old.signatures[n],core.signatures[n])),"all original public and internal ABI preserved");
 const calls=[],signatures={},bodyPins={},structure={},external={};
 for(const [module,m]of Object.entries(modules))for(const [name,body]of Object.entries(m.definitions)){
  const key=module+"::"+name,node=scope.node(module,name,modules,providers);
  structure[key]=p.originalFunctionChecks(name,body);signatures[key]=m.signatures[name];bodyPins[key]=identity(body);
  for(const c of node.complete_direct_call_instructions){
   calls.push({caller:key,line:c.line,instruction:c.instruction,target:c.qualified_target,argument_types:c.argument_types,result_types:c.result_types,callee_signature:c.callee_signature});
   if(module==="aggregate"&&c.qualified_target.startsWith("rng03::"))(external[c.target]??=new Set()).add(c.argument_types.length);
  }
 }
 const externalABI=Object.fromEntries(Object.keys(external).sort().map(n=>[n,[...external[n]].sort((a,b)=>a-b)]));
 need(same(externalABI,spec.expected_external_call_arities),"all and only original nine external native ABIs");
 const dag=scope.dag(modules,providers);need(dag===3408,"complete native module DAG has no cycle");
 const changed=Object.keys(old.definitions).filter(n=>old.definitions[n]!==core.definitions[n]),added=Object.keys(core.definitions).filter(n=>!Object.hasOwn(old.definitions,n));
 need(changed.length===21&&added.length===11,"exact whole current source changes");
 const roots=[...changed,...added],closures=Object.fromEntries(roots.map(n=>[n,scope.closure([["aggregate",n]],modules,providers)]));
 const target=scope.closure([["aggregate","ranknretain_v1_target"]],modules,providers);
 need(!target.includes("aggregate::ranknshared3230_binding_count")&&!target.includes("aggregate::ranknshared3230_census"),"retained validator does not enter shared census");
 const duplicates=Object.keys(core.definitions).filter(n=>Object.hasOwn(support.definitions,n)).map(n=>({name:n,core:bodyPins["aggregate::"+n],support:bodyPins["rng03::"+n],core_resolution:scope.resolve("aggregate",n,modules,providers),support_resolution:scope.resolve("rng03",n,modules,providers)}));
 return {schema:"heptatorch.current3390.complete-native-module-ABI-root-review.v1",status:"PASS_COMPLETE_CURRENT3390_AND_ORIGINAL18_SUPPORT_SOURCE_INTERFACES",parent:identity(parent),candidate:identity(candidate),scoped_checker:identity(semantics),support_contract:identity(configRaw),support:identity(raw),core_functions:3390,support_functions:18,total_functions:3408,whole_call_sites:calls.length,complete_all_call_instructions_and_ABIs:calls,complete_all_signatures:signatures,complete_all_body_identities:bodyPins,complete_all_structure_and_slots:structure,maximum_slot:Math.max(...Object.values(structure).map(r=>r.highest_slot)),external_ABI:externalABI,all_original_ABIs_unchanged:true,all_original_unchanged_bodies:3379-changed.length,changed,added,complete_changed_and_added_closures:closures,complete_retained_target_closure:target,target_validation_does_not_reenter_shared_census:true,complete_module_local_duplicates:duplicates,module_DAG_nodes:dag,all_calls_validated_in_original_scoped_checker:true,source_checker_rewritten:false,original_Python_executed:false,native_executed:false,Torch_executed:false,qualification:"SOURCE_ONLY_HOLD"};
}