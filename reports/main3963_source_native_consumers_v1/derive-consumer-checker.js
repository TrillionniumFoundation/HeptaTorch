function deriveUnified3963ConsumerChecker(I,U,G,D) {
 for(const [r,p,n]of [[I.before,I.before_pin,"original complete consumer checker"],[I.native_contract_raw,I.native_contract_pin,"new native contract"],[I.source_contract_raw,I.source_contract_pin,"new source contract"],[I.source_checker_raw,I.source_checker_pin,"new whole source checker"]])D.check(r,p,n);
 const N=JSON.parse(I.native_contract_raw),S=JSON.parse(I.source_contract_raw);
 const E=D.editor(I.before,I.before_pin);
 E.population({"3960":"3963","3988":"3991","3971":"3974","44405":"44529","31812":"31933","3989":"3992","3972":"3975","44413":"44537","31819":"31940"});
 E.once("tools/current_runtime/main3908_unified_training_native_v1","tools/current_runtime/main3908_unified_f64_cumsum_native_v1","independent native source directory");
 for(const [name,pin]of [["COMMON",N.local_inputs["common.py"]],["NATIVE_CONTRACT",I.native_contract_pin],["SOURCE_CONTRACT",I.source_contract_pin],["SOURCE_CHECKER",I.source_checker_pin]]){
  const line=E.get().split("\n").filter(l=>l.startsWith(name+" = "));D.need(line.length===1,"one exact consumer constant "+name);
  E.once(line[0],name+" = "+JSON.stringify(D.simple(pin)),"complete consumer identity "+name);
 }
 E.once('"observer.py","state_copy_reference.py","state_copy_join.py"):\n            C.need(COMMON',
        '"observer.py","state_copy_reference.py","state_copy_join.py","elf.py"):\n            C.need(COMMON',
        "ELF importer retains the same complete common binding");
 E.once('("old-source-schema",True,{"schema":"heptatorch.linear3940.actual-source-qualification.v1"})):',
        '("old-source-schema",True,{"schema":"heptatorch.linear3940.actual-source-qualification.v1"}),\n                                 ("prior3960-source-schema",True,{"schema":"heptatorch.unified3960.actual-source-qualification.v1"})):',
        "explicit prior3960 SOURCE cannot authorize new native execution");
 E.once("len(controls) == 12 and len(rejected) == 4","len(controls) == 12 and len(rejected) == 5","original controls plus exact new parent-scope refusal");
 D.need(N.native_execution_enabled===false&&N.actual_source_qualification===null&&N.actual_native_image===null&&N.native_qualification===null,"SOURCE checker generation is unactivated");
 D.need(JSON.stringify(N.candidate_source)===JSON.stringify(S.source),"one full native/source candidate identity");
 D.need(E.get().includes('"additional_joint_preparation_processes":2')&&E.get().includes('"complete_cross_execution_comparisons":82'),"original complete numerical and process census");
 return E.finish("tools/current_runtime/main3908_unified_f64_cumsum_v1/check_consumers.py");
}
