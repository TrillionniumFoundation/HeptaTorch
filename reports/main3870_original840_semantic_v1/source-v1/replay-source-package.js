async function replayWide840SemanticSourcePackage(ready,readBlobRaw){
"use strict";
function need(v,m){if(!v)throw Error("wide840 complete source package replay: "+m);}
need(ready&&ready.schema==="heptatorch.main3870.original840.semantic-source-ready.v1"&&typeof readBlobRaw==="function","complete fixed Ready and immutable raw reader");
const U=new Function(ready.complete_utilities.identity.raw)(),UTF8=new Function(ready.complete_utilities.utf8.raw+"\nreturn createStrictUtf8;")()(),Git=new Function("return ("+ready.complete_utilities.git_identity.raw+");")()(UTF8);
const records=[],cache=new Map();
function checked(raw,p,label){need(typeof raw==="string"&&U.identity(raw).bytes===p.bytes&&U.identity(raw).sha256===p.sha256&&Git.gitBlob(U.utf8(raw))===p.blob_sha,"whole immutable source "+label);return raw;}
for(const[name,x]of Object.entries(ready.complete_utilities))checked(x.raw,x.pin,name);
async function read(p,label){if(cache.has(p.blob_sha))return checked(cache.get(p.blob_sha),p,label);const raw=checked(await readBlobRaw(p.blob_sha),p,label);cache.set(p.blob_sha,raw);records.push({label,...p});return raw;}
for(const row of ready.complete_files)await read(row,row.path);
const rawInput=await read(ready.sources.fixed_input,"fixed complete input"),input=JSON.parse(rawInput);
const prepRaw=await read(ready.sources.prepare,"complete source preparation"),prepare=new Function(prepRaw+"\nreturn prepareWide840StoredSemanticAdmission;")();
need(JSON.stringify(input.complete_preparation)===JSON.stringify(ready.sources.prepare),"same complete preparation pin");
const allowed=new Map(Object.values(input.complete_programs).concat([input.complete_source_input,input.complete_source_review]).map(p=>[p.blob_sha,p]));
const sourceResult=await prepare(rawInput,ready.sources.fixed_input,sha=>{need(allowed.has(sha),"source-only preparation cannot fetch payloads or original result");return read(allowed.get(sha),"source-only complete input");},"source-only");
const P=new Function((await read(input.complete_programs["json-types.js"],"exact JSON types"))+"\nreturn createWide840JsonTypes;")()(U);
const sourceResultRaw=P.canonical(sourceResult)+"\n",expectedSource=await read(ready.evidence.source_preparation_result,"whole fixed source-only result");
need(sourceResultRaw===expectedSource,"whole source-only preparation result exactly reproduced");
const interfaceRaw=await read(ready.evidence.complete_interface_input,"whole finite interface source input"),packet=JSON.parse(interfaceRaw);
need(packet.inputRaw===rawInput&&P.valueEqual(packet.input,input),"same whole fixed input in interface capsule");
for(const[name,row]of Object.entries(packet.programs)){const p=input.complete_programs[name]||(name==="prepare.js"?ready.sources.prepare:name==="execute.js"?ready.sources.execute:null);need(p,"fixed complete interface program");checked(row.raw,p,"interface embedded "+name);need(row.raw===await read(p,"interface production "+name),"all complete interface sources equal production");}
const sourceInput=JSON.parse(await read(input.complete_source_input,"all complete original Python sources"));
need(P.valueEqual(packet.complete_source_input,sourceInput),"entire original source input in finite interface capsule");
checked(packet.original_stored_reader.raw,input.unchanged_stored_reader,"unchanged original stored reader");
const reviewerRaw=await read(ready.evidence.interface_reviewer,"complete finite interface reviewer"),reviewer=new Function(reviewerRaw+"\nreturn reviewWide840SemanticInterfaces;")(),interfaceResult=await reviewer(packet);
const interfaceResultRaw=JSON.stringify(interfaceResult,null,2)+"\n";need(interfaceResultRaw===await read(ready.evidence.interface_result,"complete expected finite interface result"),"whole finite interface result exactly reproduced");
const storageRaw=await read(ready.evidence.storage_reviewer,"complete memory-only persistence reviewer"),storage=new Function(storageRaw+"\nreturn reviewWide840CapturedStorageBoundary;")(),storageResult=await storage(rawInput,ready.sources.fixed_input,await read(ready.sources.execute,"complete durable executor"));
const storageResultRaw=JSON.stringify(storageResult,null,2)+"\n";need(storageResultRaw===await read(ready.evidence.storage_result,"whole expected memory-only storage result"),"whole memory-only output failure/recovery result exactly reproduced");
return {schema:"heptatorch.main3870.original840.complete-semantic-source-replay.v1",status:"PASS_COMPLETE_SOURCE_PACKAGE_REPLAY_ONLY",complete_source_reads:records,complete_source_read_count:records.length,complete_source_read_bytes:records.reduce((n,r)=>n+r.bytes,0),source_preparation_result:U.identity(sourceResultRaw),source_checks:sourceResult.complete_source_review_result.checks,complete_interface_result:interfaceResult,complete_storage_result:storageResult,all_complete_expected_results_byte_equal:true,original_stored_reader_unchanged:input.unchanged_stored_reader,actual_original_file_reads:0,actual_decoder_calls:0,actual_STARTs:0,original_payload_streams_inflated:0,real_output_Git_creates:0,native_executed:false,Torch_executed:false,qualification:"HOLD_FOR_ROOT_REVIEW_AND_EXPLICIT_ACTUAL_READ_GO"};
}
