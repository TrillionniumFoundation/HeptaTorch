async function prepareWide840ImageContextV2(inputRaw,inputPin,readBlobRaw){
"use strict";
function need(v,m){if(!v)throw Error("wide840 image context v2 preparation: "+m);}
const input=JSON.parse(inputRaw),U=new Function(input.complete_utilities.identity.raw)(),UTF8=new Function(input.complete_utilities.utf8.raw+"\nreturn createStrictUtf8;")()(),Git=new Function("return ("+input.complete_utilities.git_identity.raw+");")()(UTF8);
function checked(raw,p,label){need(typeof raw==="string","whole raw "+label);const q=U.identity(raw);need(q.bytes===p.bytes&&q.sha256===p.sha256&&Git.gitBlob(U.utf8(raw))===p.blob_sha,"entire exact "+label);return raw;}
checked(inputRaw,inputPin,"fixed input");
need(input.schema==="heptatorch.main3870.original840.image-context-v2.fixed-input.v1"&&input.required_authorization==="ROOT_REVIEWED_WIDE840_IMAGE_CONTEXT_ONLY_V2"&&typeof readBlobRaw==="function","fixed source-only metadata preparation interfaces");
for(const[name,x]of Object.entries(input.complete_utilities))checked(x.raw,x.pin,name);
const reads=[],cache=new Map();
async function read(p,label){if(cache.has(p.blob_sha))return checked(cache.get(p.blob_sha),p,label);const raw=checked(await readBlobRaw(p.blob_sha),p,label);cache.set(p.blob_sha,raw);reads.push({label,...p});return raw;}
const fixedRaw=await read(input.original_fixed_input,"unchanged original semantic fixed input"),fixed=JSON.parse(fixedRaw);
need(JSON.stringify(fixed.complete_preparation)===JSON.stringify(input.original_prepare),"same complete original metadata preparation pin");
const prepareRaw=await read(input.original_prepare,"unchanged original metadata preparation"),prepare=new Function(prepareRaw+"\nreturn prepareWide840StoredSemanticAdmission;")();
const E=await prepare(fixedRaw,input.original_fixed_input,readBlobRaw,"prepare-stored-read");
const imageSource=await read(input.corrected_image_reader,"whole corrected image reader"),priorResultRaw=await read(input.prior_semantic_FAIL,"whole unchanged actual semantic FAIL"),entryRaw=await read(input.context_entry,"complete context-only entry");
const selected=input.complete_context_files.map(p=>{const r=E.fixed.files.find(x=>x.path===p.path);need(r&&r.ordinal===p.ordinal&&r.bytes===p.identity.bytes&&r.sha256===p.identity.sha256,"each original context population pin");return p;});
need(selected.length===3&&selected.reduce((n,x)=>n+x.identity.bytes,0)===17003675,"exact three complete contexts only");
const entry=new Function(entryRaw+"\nreturn reviewWide840CorrectedImageContext;")();
return {E,entry,entry_identity:input.context_entry,imageSource,imagePin:input.corrected_image_reader,priorResultRaw,priorResultPin:input.prior_semantic_FAIL,complete_context_files:selected,metadata_preparation:{schema:"heptatorch.main3870.original840.image-context-v2.preparation.v1",status:"PASS_SOURCE_AND_EXISTING_METADATA_ONLY_NO_CONTEXT_READ",fixed_input:inputPin,complete_wrapper_source_reads:reads,complete_original_metadata_preparation:E.preparation,original_file_reads:0,actual_STARTs:0,whole840_decoder_calls:0,old_failure_preserved:true},required_authorization:input.required_authorization,output_namespace:input.output_namespace};
}
