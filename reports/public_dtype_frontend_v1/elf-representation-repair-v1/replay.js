function replayPublicDtypeRepresentationRepairSource(dependencies,readBlob){
"use strict";
return (async()=>{
const records=[];
async function get(pin,label,U){if(!pin||!/^[a-f0-9]{40}$/.test(pin.blob_sha)||typeof readBlob!=="function")throw Error("invalid immutable dependency "+label);const raw=await readBlob(pin.blob_sha);if(typeof raw!=="string")throw Error("whole UTF8 string required "+label);if(U){const got=U.identity(raw);if(got.bytes!==pin.bytes||got.sha256!==pin.sha256)throw Error("whole dependency identity "+label);}records.push({label,...pin});return raw;}
const identityRaw=await get(dependencies.identity,"identity",null),U=new Function(identityRaw)();if(JSON.stringify(U.identity(identityRaw))!==JSON.stringify({bytes:dependencies.identity.bytes,sha256:dependencies.identity.sha256}))throw Error("identity source");
const inputRaw=await get(dependencies.input,"complete original source and official input",U),input=JSON.parse(inputRaw);
const genRaw=await get(dependencies.generator,"complete source derivation",U),expectedDerivation=await get(dependencies.expected_derivation,"complete expected derivation",U);
const derive=new Function("return ("+genRaw.trim()+");")();
const derivation=derive(input,U),derivedRaw=JSON.stringify(derivation,null,2)+"\n";
if(derivedRaw!==expectedDerivation)throw Error("entire derivation not reproduced byte for byte");
const reviewRaw=await get(dependencies.reviewer,"complete source and field-control reviewer",U),expectedReview=await get(dependencies.expected_review,"complete expected review",U);
const review=new Function("return ("+reviewRaw.trim()+");")()(input,derivation,U),reviewOutput=JSON.stringify(review,null,2)+"\n";
if(reviewOutput!==expectedReview)throw Error("entire source review not reproduced byte for byte");
for(const [path,pin] of Object.entries(dependencies.production)){const raw=await get(pin,path,U);if(raw!==derivation.complete_outputs[path])throw Error("entire fresh production source mismatch "+path);}
for(const [name,pin] of Object.entries(dependencies.official)){const raw=await get(pin,"original actual "+name,U);if(raw!==input.official[name].raw)throw Error("entire original official input mismatch "+name);}
return{schema:"heptatorch.public-dtype-ELF-representation-repair-replay.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_AND_FIVE_PRODUCTION_BYTES_ONLY",whole_original_inputs_and_actual_failure_retained:true,complete_fresh_blob_reads:records,complete_derivation:derivation,complete_source_failure_and_control_review:review,all_whole_expected_results_byte_equal:true,all_five_production_files_byte_equal:true,Python_executed:false,HIA_executed:false,native_executed:false,actual_ELF_or_archive_bytes_received:false,old_failure_reclassified:false,new_dtype_or_Tensor_qualification:false};
})();
}
