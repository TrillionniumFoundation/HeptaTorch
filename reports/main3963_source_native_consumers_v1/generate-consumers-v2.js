async function deriveUnified3963Consumers(F, interfacePin, readRaw, capture) {
 const records=[], raws={};
 async function read(role,pin) {
  if(["ee383a01ad5f69d47df090f5bc39b551de6aefba","6e8e933cd48c8355a26d8bc92a2d501148deccd8","2154679673ac6544e3f83129a3b7a49d5645b408","0f71788d1e8ff08830607ff7501a30311708c803"].includes(pin.blob_sha))throw Error("logical object GET forbidden");
  const raw=await readRaw(pin);raws[role]=raw;
  records.push({role,pin,bytes:raw.length});
  return raw;
 }
 const uRaw=await read("identity",F.identity),gRaw=await read("git",F.git);
 const U=new Function(uRaw)(),G=new Function(gRaw+";return gitBlobSha;")();
 const id=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 function check(raw,p){const q=id(raw);for(const k of ["blob_sha","bytes","sha256"])if(p[k]!==undefined&&q[k]!==p[k])throw Error("complete input "+k+" "+p.blob_sha);}
 check(uRaw,F.identity);check(gRaw,F.git);
 const oldRead=read;
 async function bound(role,pin){const raw=await oldRead(role,pin);check(raw,pin);return raw;}
 const util=await bound("derive_utils",F.derive_utils),D=new Function(util+";return createUnified3963Derivation;")()(U,G);
 const R=JSON.parse(await bound("new_interface",interfacePin));
 D.need(R.source.bytes===13100707&&R.source.sha256==="7729af053de2f949baa366ad06850ef50208f27b7327e7d95d3f674c2413a008","only exact Root101 successor source");
 for(const[key,p]of Object.entries(F.expected_root))for(const field of ["blob_sha","bytes","sha256"])D.need(R[key][field]===p[field],"exact Root101 "+key+"/"+field);
 const rosterRaw=await bound("new_roster",R.source_roster),pm=JSON.parse(await bound("new_plan_manifest",R.complete_plan_storage_manifest));
 let planRaw="",offset=0;
 for(const p of pm.complete_ordered_parts){D.need(p.ordinal===records.filter(r=>r.role.startsWith("new_plan_part/")).length&&p.start===offset&&p.end_exclusive===offset+p.bytes,"complete plan part order");planRaw+=await bound("new_plan_part/"+p.ordinal,p);offset+=p.bytes;}
 check(planRaw,pm.whole);D.need(pm.complete_ordered_parts.length===7&&offset===pm.whole.bytes,"all seven whole plan parts");
 const parentRaw=await bound("parent_source_contract",F.parent_source_contract),parentCheckerRaw=await bound("parent_source_checker",F.parent_source_checker);
 const sourceContractGenerator=await bound("source_contract_generator",F.source_contract_generator);
 const parentNativeRaw=await bound("parent_native_contract",F.parent_native_contract),parentConsumerRaw=await bound("parent_consumer_checker",F.parent_consumer_checker);
 const helpers=await bound("source_extension",F.source_extension),sourceInsertions=await bound("source_insertions",F.source_insertions);
 const sourceCheckerGenerator=await bound("source_checker_generator",F.source_checker_generator);
 const nativeContractGenerator=await bound("native_contract_generator",F.native_contract_generator),consumerCheckerGenerator=await bound("consumer_checker_generator",F.consumer_checker_generator);
 const nativeInputRaw=await bound("native_programs_input",F.native_programs_input),nativeGeneratorRaw=await bound("native_programs_generator",F.native_programs_generator);
 const nativeInput=JSON.parse(nativeInputRaw);
 D.need(nativeInput.parent_contract_raw===parentNativeRaw,"published repaired native parent consistent");
 const nativePrograms=new Function(nativeGeneratorRaw+";return deriveUnified3963NativePrograms;")()(nativeInput,U,G,D);
 await capture("native-programs-complete-derivation",JSON.stringify(nativePrograms,null,2)+"\n");
 const componentRaw=await bound("component",F.component);
 await bound("new_model",R.model);await bound("new_manifest",R.manifest);await bound("new_aggregate_manifest",R.aggregate_storage_manifest);
 const scInput={parent_raw:parentRaw,parent_pin:F.parent_source_contract,interface_raw:raws.new_interface,interface_pin:interfacePin,roster_raw:rosterRaw,roster_pin:R.source_roster,plan_raw:planRaw,plan_pin:pm.whole,parent_checker_pin:F.parent_source_checker,component_pin:F.component};
 const SC=new Function(sourceContractGenerator+";return deriveUnified3963SourceContract;")()(scInput,U,G,D);
 await capture("source-contract-complete-derivation",JSON.stringify(SC,null,2)+"\n");
 const scPin={path:SC.path,...SC.after};
 const sourceInput={before:parentCheckerRaw,before_pin:F.parent_source_checker,contract_raw:SC.complete_after,contract_pin:scPin,helpers,helpers_pin:F.source_extension,snippets_raw:sourceInsertions,snippets_pin:F.source_insertions};
 const checker=new Function(sourceCheckerGenerator+";return deriveUnified3963SourceChecker;")()(sourceInput,U,G,D);
 await capture("source-checker-complete-derivation",JSON.stringify(checker,null,2)+"\n");
 const checkerPin={path:checker.path,...checker.after},programPins=nativePrograms.programs.map(x=>({path:x.path,...x.after}));
 const nativeContractInput={parent_raw:parentNativeRaw,parent_pin:F.parent_native_contract,source_contract_raw:SC.complete_after,source_contract_pin:scPin,source_checker_raw:checker.complete_after,source_checker_pin:checkerPin,programs:programPins};
 const NC=new Function(nativeContractGenerator+";return deriveUnified3963NativeContract;")()(nativeContractInput,U,G,D);
 await capture("native-contract-complete-derivation",JSON.stringify(NC,null,2)+"\n");
 const ncPin={path:NC.path,...NC.after};
 const ccInput={before:parentConsumerRaw,before_pin:F.parent_consumer_checker,native_contract_raw:NC.complete_after,native_contract_pin:ncPin,source_contract_raw:SC.complete_after,source_contract_pin:scPin,source_checker_raw:checker.complete_after,source_checker_pin:checkerPin};
 const CC=new Function(consumerCheckerGenerator+";return deriveUnified3963ConsumerChecker;")()(ccInput,U,G,D);
 await capture("consumer-checker-complete-derivation",JSON.stringify(CC,null,2)+"\n");
 const productions=[...nativePrograms.programs,SC,checker,NC,CC].map(r=>({path:r.path,pin:{path:r.path,...r.after},complete_raw:r.complete_after,before:null}));
 const parent=JSON.parse(parentRaw);
 for(const[role,file]of[["original_builder","build_portable.py"],["structure","checkers/structure.py"],["SSA","checkers/ssa.py"],["typed_calls","typed_calls.py"]]){
  const raw=await bound("unchanged_source_tool/"+role,parent[role]),path="tools/current_runtime/main3908_unified_f64_cumsum_v1/"+file;
  productions.push({path,pin:{path,...id(raw)},complete_raw:raw,before:null,unchanged_source:parent[role]});
 }
 D.need(productions.length===22&&new Set(productions.map(x=>x.path)).size===22,"complete unique22 source/native production paths");
 for(const row of productions)await capture("production/"+row.path,row.complete_raw);
 return {schema:"heptatorch.unified3963.source-native-consumer-generation.v1",status:"SOURCE_ONLY_NO_ACTUAL_EXECUTION",source_interface:interfacePin,source:JSON.parse(SC.complete_after).source,complete_reads:records,productions,source_contract:scPin,source_checker:checkerPin,native_contract:ncPin,consumer_checker:{path:CC.path,...CC.after},exact_old_new_derivations:[SC,checker,NC,CC],native_program_derivation:nativePrograms,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,refs_changed:false,qualification_inherited:false};
}
