async function buildRelocationDiagnosticSuccessor(cfg,H,IO){
 const J=x=>JSON.stringify(x,null,2)+"\n",copy=x=>JSON.parse(JSON.stringify(x)),pin=x=>({path:x.path,blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256});
 const code=await IO.read(cfg.builder),oldInputRaw=await IO.read(cfg.before_input),oldReturnRaw=await IO.read(cfg.before_return),oldInput=JSON.parse(oldInputRaw);
 const api=Function(code+";return {fixed:FIXED,run:"+cfg.entry+"}")();
 async function execute(input){const fixed=api.fixed,bodies={},pins=[...Object.values(input.roles),...fixed.production,...(fixed.function_components||[]),fixed.component,fixed.function_successor,fixed.population_plan,fixed.reference_profile_parent,...input.units].filter(Boolean);
  const rr=await Promise.allSettled(pins.map(async p=>{const raw=await IO.read(p);if(Object.hasOwn(bodies,p.path)&&bodies[p.path]!==raw)throw Error("conflicting path "+p.path);bodies[p.path]=raw;}));for(const r of rr)if(r.status!=="fulfilled")throw r.reason;
  return api.run(input,bodies,H);
 }
 const previous=await execute(oldInput);if(J(previous)!==oldReturnRaw)throw Error("whole original published generator return not reproduced");
 const input=copy(oldInput);for(const k of ["public","source","native","typed","binding"])input.roles[k]=pin(cfg.roles[k]);
 if(input.source_publication_commit!=="0f65949fafdec90976b30d1bce92a4d6ad5b9f9d"||cfg.source_publication_commit!=="c52e2e1a55dc26df7d2c602d773eb749d81df249")throw Error("exact before and after published SOURCE anchors required");
 input.source_publication_commit=cfg.source_publication_commit;
 const inputPin=await IO.json(cfg.prefix+"complete-original-builder-input.json",input),result=await execute(input);
 const resultPin=await IO.json(cfg.prefix+"complete-original-builder-return.json",result);
 if(result.status!=="GENERATED_BOUND_SOURCE_ONLY"||result.actual_CPython!==false||result.actual_native!==false||result.actual_Torch!==false||result.check_count!==previous.check_count)throw Error("original strict SOURCE scope/check count");
 const diagnostic=await IO.put(result.diagnostic.path,result.complete_diagnostic_utf8);
 for(const k of ["blob_sha","bytes","sha256"])if(diagnostic[k]!==result.diagnostic[k])throw Error("whole diagnostic identity");
 const receipt={schema:"heptatorch.consumer-census.diagnostic-successor.v1",status:"SOURCE_ONLY_FULL_ORIGINAL_GENERATOR_REPLAY",builder:cfg.builder,before_input:cfg.before_input,before_return:cfg.before_return,whole_previous_return_reproduced:true,input:inputPin,complete_original_return:resultPin,before_diagnostic:previous.diagnostic,diagnostic,checks:result.check_count,source_publication_commit:input.source_publication_commit,actual_CPython:false,actual_native:false,actual_Torch:false};
 const receiptPin=await IO.json(cfg.prefix+"complete-generation-receipt.json",receipt);
 return {receipt:receiptPin,production:{before:previous.diagnostic,after:diagnostic},files:[inputPin,resultPin,receiptPin],checks:result.check_count};
}