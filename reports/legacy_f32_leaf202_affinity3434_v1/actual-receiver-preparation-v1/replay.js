async function prepareAffinity3434ActualReader(packet,readBlobRawString){
 "use strict";
 if(typeof readBlobRawString!=="function")throw Error("a complete immutable blob reader is required");
 const {identity}=new Function(packet.complete_identity_utility)();
 const expect={bytes:2494,sha256:"df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"};
 const id=identity(packet.complete_identity_utility);if(id.bytes!==expect.bytes||id.sha256!==expect.sha256)throw Error("whole original identity utility changed");
 const results=await Promise.allSettled(packet.dependencies.map(async row=>{
  const raw=await readBlobRawString(row.blob);
  if(typeof raw!=="string")throw Error("whole raw immutable blob text required: "+row.name);
  const got=identity(raw);
  if(got.bytes!==row.bytes||got.sha256!==row.sha256)throw Error("whole dependency identity changed: "+row.name);
  return[row.name,raw];
 }));
 const failures=results.flatMap((r,i)=>r.status==="fulfilled"?[]:[{name:packet.dependencies[i].name,error:String(r.reason&&r.reason.message||r.reason)}]);
 if(failures.length)throw Error("complete original receiving dependencies unavailable: "+JSON.stringify(failures));
 const sources=Object.fromEntries(results.map(r=>r.value));
 const preparationReview=new Function("return ("+packet.complete_preparation_review+");")()(packet,sources);
 const reviewRaw=JSON.stringify(preparationReview,null,2)+"\n";
 if(packet.complete_preparation_review_result_raw!==reviewRaw)throw Error("whole independently replayed preparation review differs");
 const original=JSON.parse(sources["production-packet"]),contractRaw=original.complete_files[original.namespace+"/contract.json"],contract=JSON.parse(contractRaw);
 const approved={profile:packet.profile,contract,contractRaw,workflowRaw:original.complete_files[original.workflow_path],sourceConfig:packet.source_config,nativePlan:JSON.parse(original.complete_files[contract.source_plan_path]),baselinePlan:JSON.parse(sources["baseline-plan"])};
 function freeze(value){if(value&&typeof value==="object"&&!Object.isFrozen(value)){for(const child of Object.values(value))freeze(child);Object.freeze(value);}return value;}
 freeze(approved);
 const parseJSON=new Function(sources["strict-json"])(),utf8=new Function(sources.utf8+"\nreturn createStrictUtf8;")()(),streamSHA=new Function(sources["stream-sha"]+"\nreturn createStreamingSHA256;")()(),codec=new Function(sources.zlib)();
 const transport=new Function("return ("+sources.transport+");")()(identity,codec,parseJSON,streamSHA);
 const population=new Function(packet.complete_binary_population_factory)();
 const sourceReview=new Function("return ("+packet.complete_source_reviewer+");")(),admissionReview=new Function("return ("+packet.complete_affinity_admission_reviewer+");")(),nativeReview=new Function("return ("+packet.complete_native_reviewer+");")();
 const receiver=new Function("return ("+packet.complete_receiver+");")()(approved,identity,parseJSON,utf8,transport,population,sourceReview,admissionReview,nativeReview);
 return Object.freeze({profile:receiver.profile,complete_preparation_review:preparationReview,receive:receiver.receive});
}