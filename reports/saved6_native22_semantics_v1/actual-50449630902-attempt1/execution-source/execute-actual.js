async function executeSaved6FrozenActualSemanticReception(input,readRaw,persist,notice,U){
"use strict";
const need=(v,l)=>{if(!v)throw Error(l);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
need(input&&input.schema==="heptatorch.saved622.actual-semantic-execution-inputs.v1"&&typeof readRaw==="function"&&typeof persist==="function"&&(notice===undefined||typeof notice==="function"),"complete actual input and byte/persistence callbacks");
const sourceReadbacks=[],progress=[];let phase="fixed-program-inputs",transport=null,semantic=null,result=null;
async function get(p,role){need(p&&/^[0-9a-f]{40}$/.test(p.blob)&&Number.isSafeInteger(p.bytes)&&/^[0-9a-f]{64}$/.test(p.sha256),"complete pinned source "+role);const raw=await readRaw(p.blob);need(typeof raw==="string"&&same(U.identity(raw),{bytes:p.bytes,sha256:p.sha256}),"entire actual source "+role);sourceReadbacks.push({role,...p});return raw;}
async function event(v){progress.push(v);if(notice)await notice(v);}
async function save(name,value){const raw=JSON.stringify(value,null,2)+"\n",pin=U.identity(raw);return await persist(name,raw,pin);}
try{
 need(same(input.transport.program,{blob:"821c602d77aa23ad82bec2211892b454d54b75ba",bytes:20831,sha256:"e81c4e8340b691c61be250363fd06922f33a6f6724b9d451c6d00ff88faf619a"})&&same(input.transport.input,{blob:"9ea2784e8155118150f14197178226d34fd8a461",bytes:3604,sha256:"485faf49fa842c0c0184923cb222c8d20e5796f950c35edb71f09fc08d2446fd"}),"only fixed actual three-ZIP adapter and exact prior receipts");
 need(input.semantics.prepare.blob==="cfdb47dbe05a66d826aed502cb37e4989d29917f"&&input.semantics.prepare.bytes===4345&&input.semantics.prepare.sha256==="087223ef324d2587c1fed51d626aab35bb2e01a663e8eb3ff18132731a2352e2","unchanged frozen semantic prepare");
 need(input.semantics.manifest.blob==="7d314b96f1522cb49d308d4dba54aee0493e319e"&&input.semantics.manifest.bytes===21484&&input.semantics.manifest.sha256==="394771282847aab99cf7026ec6e26e82b340f570facc15a3e1dc0f5ed2427334","unchanged complete56-source semantic manifest");
 const adapterRaw=await get(input.transport.program,"actual-transport-adapter"),spec=JSON.parse(await get(input.transport.input,"actual-transport-input")),sources={};
 for(const [key,p]of Object.entries(input.transport.dependencies))sources[key]=await get(p,"transport:"+key);
 const prepareRaw=await get(input.semantics.prepare,"semantic-prepare"),manifestRaw=await get(input.semantics.manifest,"complete-semantic-input-manifest");
 phase="complete-original-ZIP-and-prior-actual-admissions";
 await event({phase,actual_semantic_execution_started:false});
 transport=await new Function(adapterRaw)()(spec,readRaw,sources,U,event);
 await save("complete-actual-transport-preparation.json",transport.transportProvenance);
 phase="unchanged-semantic-runtime-source-admission";
 semantic=await new Function(prepareRaw)()(manifestRaw,readRaw,U,async row=>{const r=JSON.parse(row);await event({phase:"complete-original-semantic-source",role:r.role,blob:r.blob,bytes:r.bytes,sha256:r.sha256});});
 need(semantic.requirements(transport.available).all4861_original_members_available===true,"all4861 actual full original files available before semantic execution");
 await save("complete-actual-execution-inputs.json",{schema:input.schema,complete_input:input,complete_program_readbacks:sourceReadbacks,complete_semantic_input_readbacks:semantic.input_receipts,original_semantic_API_unchanged:true,archived_application_code_executed:false});
 phase="complete-original4861-semantic-read";
 await event({phase,actual_semantic_execution_started:true,VM_or_native_execution_started:false});
 result=await semantic.receive({available:transport.available,readOriginal:transport.readOriginal,persist,onProgress:async raw=>event(JSON.parse(raw)),transportProvenance:transport.transportProvenance});
 phase="final-complete-ZIP-rehash";
 const finalTransport=transport.finish();await save("complete-final-original-ZIP-and-member-custody.json",finalTransport);
 const final={schema:"heptatorch.saved622.complete-actual-semantic-driver-result.v1",status:result.status,complete_semantic_result:result,complete_final_transport_custody:finalTransport,complete_program_readbacks:sourceReadbacks,complete_progress:progress,old_application_and_failed_receipt_conclusions_not_reclassified:true,archived_code_executed:false,Python_executed:false,VM_executed:false,native_executed:false,Torch_executed:false,refs_written:false};
 await save("complete-actual-semantic-driver-result.json",final);return final;
}catch(error){
 const failure={schema:"heptatorch.saved622.complete-actual-semantic-driver-failure.v1",status:"FAIL_ACTUAL_PURE_DATA_RECEPTION_PRESERVED",phase,error:{name:String(error?.name||"Error"),message:String(error?.message||error),stack:String(error?.stack||"")},complete_program_readbacks:sourceReadbacks,complete_progress:progress,complete_semantic_result_if_returned:result,actual_qualification:"HOLD",old_application_and_failed_receipt_conclusions_not_reclassified:true,archived_code_executed:false,Python_executed:false,VM_executed:false,native_executed:false,Torch_executed:false,refs_written:false};
 try{failure.complete_failure_persistence=await save("first-actual-semantic-driver-failure.json",failure);}catch(storageError){failure.persistence_error={name:String(storageError?.name||"Error"),message:String(storageError?.message||storageError)};}
 return failure;
}
}
return executeSaved6FrozenActualSemanticReception;
