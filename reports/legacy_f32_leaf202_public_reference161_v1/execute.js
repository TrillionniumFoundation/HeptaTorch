function executeCanonical91Owned141FrozenCase(inputRaw, wholeSource, onProgress) {
  const p=JSON.parse(inputRaw),identity=new Function(p.complete_identity_utility)().identity,eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),need=(x,m)=>{if(!x)throw Error("canonical91 frozen execution: "+m);};
  need(eq(identity(inputRaw),{bytes:362838,sha256:"a58854a4f3f3de40890b06cee1c63f73a7ae7f050225fa1f567389c2769d7bec"}),"entire immutable complete161 input");
  need(eq(identity(wholeSource),{bytes:11274792,sha256:"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"}),"entire immutable original3434 HIA");
  need(eq(identity(p.complete_executor),{bytes:1839,sha256:"070ab44cb22014433ba45c2ab37da8f721333783a673ad603dd4cfae3870935e"}),"unchanged original complete3434 executor");
  const run=new Function("return ("+p.complete_executor+");")();
  const report=run({packet:p,complete_source:wholeSource,onProgress});
  need(report&&/^heptatorch\.current3434\.canonical91-owned141\.normal-public-source-case\.v1$/.test(report.schema),"complete named success or failure result");
  return {schema:"heptatorch.current3434.canonical91-owned141.complete-execution-envelope.v1",input:identity(inputRaw),source:identity(wholeSource),complete_report:report,report_identity:identity(JSON.stringify(report)),original_source_code_unchanged:true,original_native_and_Torch_not_run:true,qualification:"SOURCE_EXECUTION_RESULT_REQUIRES_FULL_INDEPENDENT_DATA_REVIEW"};
}