async function replaySaved6Prefix3445Partition(manifest,readBlobRawString,identity){
"use strict";
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),need=(ok,m)=>{if(!ok)throw Error("Saved6prefix3445 replay: "+m);};
need(manifest.schema==="heptatorch.saved6-prefix-3445.partition-fixed-inputs.v1"&&manifest.repository==="TrillionniumFoundation/HeptaTorch","fixed manifest schema/repository");
need(typeof readBlobRawString==="function"&&typeof identity==="function","complete read and independently bound identity functions");
const reads=[];
async function read(pin,label){
 need(pin&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[0-9a-f]{64}$/.test(pin.sha256),"complete input locator "+label);
 const raw=await readBlobRawString(pin.blob_sha);
 need(typeof raw==="string"&&same(identity(raw),{bytes:pin.bytes,sha256:pin.sha256}),"complete immutable input bytes "+label);
 reads.push({label,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256,complete_bytes_verified:true});
 return raw;
}
const identityRaw=await read(manifest.identity_program,"original identity program");
need(identityRaw.length===2494&&identity(identityRaw).sha256==="df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565","original independent identity source");
need(manifest.generator.blob_sha==="38bc2861724c0b2f79ddd29919d5905e4936bf08"&&manifest.generator.bytes===26515&&manifest.generator.sha256==="a9b4ae9b7eda42387e2c66c9d30865d53fe954cbe99288ea2da3b8b55fcc3e89","fixed exact complete generator");
const generatorRaw=await read(manifest.generator,"complete source-plan generator");
const expectedFields=["complete_original_plan","complete_original_plan_program","complete_original_partitioner","complete_original_builder","complete_original_replay","complete_rng","complete_parent_index","complete_draft"];
need(Array.isArray(manifest.inputs)&&same(manifest.inputs.map(r=>r.field),expectedFields),"all eight ordered complete original inputs");
const input={};for(const row of manifest.inputs)input[row.field]=await read(row,row.field);
const literalHelpers=await read(manifest.candidate_helpers,"complete standalone helper fragment");
const literalOwner=await read(manifest.candidate_Owner,"complete standalone Owner");
const parts=[];let offset=0;
need(Array.isArray(manifest.parent_parts)&&manifest.parent_parts.length===4,"all four original source parts");
for(const[ordinal,row]of manifest.parent_parts.entries()){need(row.ordinal===ordinal&&row.offset===offset,"complete part order/offset "+ordinal);parts.push(await read(row,"parent part "+ordinal));offset+=row.bytes;}
let parent=parts.join("");parts.length=0;
need(same(identity(parent),manifest.whole_parent)&&offset===parent.length,"entire original parent source");
const generate=new Function("return ("+generatorRaw+");")();
const out=generate(parent,input,identity);parent=null;
need(same(out.plan.source,manifest.whole_candidate)&&out.plan.units_planned===63&&out.plan.complete_function_count===3445,"complete new63 plan and3445 source");
need(out.complete_Owner===literalOwner&&out.complete_helpers===literalHelpers,"exact full Owner and helpers");
return{schema:"heptatorch.saved6-prefix-3445.complete-replay.v1",status:"PASS_COMPLETE_SOURCE_ONLY",complete_verified_inputs:reads,output:out,qualification:"HOLD",Python_executed:false,HIA_VM_executed:false,compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false};
}
