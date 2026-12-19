async function replayBool25OriginalCodeAssociationSource(io, inputs) {
 if(!io||typeof io.read_text!=="function")throw Error("whole immutable input reader required");
 const identityRaw=await io.read_text(inputs.identity),U=new Function(identityRaw)(),reads=[];
 const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 if(!same(U.identity(identityRaw),inputs.identity))throw Error("identity source changed");
 async function read(loc){const raw=await io.read_text(loc);if(typeof raw!=="string"||!same(U.identity(raw),loc))throw Error("complete immutable input "+loc.blob_sha);return raw;}
 const order=[["input",inputs.subject],["generator",inputs.generator],["expected",inputs.expected_generation],["reviewer",inputs.reviewer],["expected_review",inputs.expected_review],...inputs.production.map(l=>["production:"+l.path,l])];
 const settled=await Promise.allSettled(order.map(async([key,loc])=>({key,loc,raw:await read(loc)})));
 const raw={};for(const r of settled){if(r.status!=="fulfilled")throw r.reason;raw[r.value.key]=r.value.raw;reads.push({blob_sha:r.value.loc.blob_sha,bytes:r.value.loc.bytes,sha256:r.value.loc.sha256});}
 const subject=JSON.parse(raw.input),expected=JSON.parse(raw.expected),generate=new Function("return ("+raw.generator+");")(),review=new Function("return ("+raw.reviewer+");")();
 const generation=generate(subject,U);
 if(JSON.stringify(generation)+"\n"!==raw.expected)throw Error("whole original generation does not match");
 for(const[path,body]of Object.entries(generation.complete_files))if(raw["production:"+path]!==body)throw Error("entire generated production "+path);
 for(const row of JSON.parse(generation.complete_files["contract.json"]).required_input_files){
   const body=raw["production:"+row.path];if(!same(U.identity(body),row))throw Error("complete source/report input "+row.path);
 }
 const result=review(subject,generation,raw.generator,U);
 if(JSON.stringify(result,null,2)+"\n"!==raw.expected_review)throw Error("entire finite source review differs");
 return {schema:"heptatorch.bool25.code-associations.full-source-replay.v1",status:"PASS_COMPLETE_GENERATION_AND_FINITE_CODE_ASSOCIATION_SOURCE_ONLY",complete_reads:reads,complete_generation:U.identity(raw.expected),complete_finite_source_review:result,complete_output_identities:Object.fromEntries(Object.entries(generation.complete_files).map(([n,v])=>[n,U.identity(v)])),CPython_executed:false,archive_decoded:false,original116_semantics_replayed:false,full_qualification:false};
}