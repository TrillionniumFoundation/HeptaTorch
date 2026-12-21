function deriveHalfAcceptance(input,U,G){
 const out=['"""Original full CI acceptance blocks; only explicit extra predecessor F64 session changes 7 to8."""\n'];
 const ledger=[];
 for(const family of ["half_tanh","half_sigmoid","half_exp"]){
  const v=input[family],raw=v.raw;
  if(G(raw,U)!==v.pin.blob_sha||JSON.stringify(U.identity(raw))!==JSON.stringify({bytes:v.pin.bytes,sha256:v.pin.sha256}))throw Error("entire original CI identity");
  const a=raw.indexOf('    if (result["status"] != "SCOPED_PASS"');
  const b=raw.indexOf('    for path, digest in watched.items():',a);
  if(a<0||b<=a||raw.indexOf('    if (result["status"] != "SCOPED_PASS"',a+1)>=0)throw Error("whole original acceptance range");
  const before=raw.slice(a,b),needle='len(result["transports"]) != 7';
  if(before.split(needle).length!==2)throw Error("exact original transport condition");
  const after=before.replace(needle,'len(result["transports"]) != 8');
  if(after.replace('len(result["transports"]) != 8',needle)!==before)throw Error("complete acceptance inverse");
  out.push('def '+family+'(result):\n'+after+'\n');
  ledger.push({family,original:v,range:{start:a,end:b},complete_original_acceptance:before,
   complete_derived_acceptance:after,edit:{before:needle,after:'len(result["transports"]) != 8'},
   whole_acceptance_inverse_exact:true,all_numerical_population_resource_and_census_predicates_unchanged:true});
 }
 out.push('CHECKS={"tanh":half_tanh,"sigmoid":half_sigmoid,"exp":half_exp}\n');
 const result=out.join("\n");
 return {schema:"heptatorch.half.complete-acceptance-derivation.v1",source:result,identity:U.identity(result),
         blob_sha:G(result,U),ledger,CPython_executed:false,native_executed:false};
}