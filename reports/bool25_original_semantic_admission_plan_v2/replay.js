async function replayBool25OriginalV3AdmissionPlan(M,readWholeBlob,U){
"use strict";
const receipts=[],need=(v,m)=>{if(!v)throw Error("Bool25 plan replay: "+m);};
async function get(p,role){need(p&&/^[a-f0-9]{40}$/.test(p.blob)&&Number.isSafeInteger(p.bytes)&&/^[a-f0-9]{64}$/.test(p.sha256),"complete input pin "+role);const raw=await readWholeBlob(p.blob);need(typeof raw==="string","whole UTF8 "+role);const id=U.identity(raw);need(id.bytes===p.bytes&&id.sha256===p.sha256,"whole identity "+role);receipts.push({role,...p});return raw;}
need(M.schema==="heptatorch.bool25.original-v3-admission-plan-replay-inputs.v1"&&M.new_ZIP_decoding_permitted===false&&M.refs_writes_permitted===false,"plan-only fixed boundary");
const program=await get(M.program,"program"),raw={};
for(const [role,pin]of Object.entries(M.complete_inputs))raw[role]=await get(pin,role);
const result=new Function("return ("+program+");")()(raw,U),resultRaw=JSON.stringify(result,null,2)+"\n",expected=await get(M.expected,"complete expected planning output");
need(resultRaw===expected&&result.check_count===M.expected_checks,"entire metadata/source planning output byte equal");
need(result.actual_application_semantics_recomputed===false&&result.new_ZIP_or_member_decoding_executed===false&&result.qualification==="HOLD_COMPLETE_APPLICATION_SEMANTIC_REVIEW","no inherited semantic qualification");
return {schema:"heptatorch.bool25.original-v3-admission-plan-replay.v1",status:"PASS_WHOLE_SOURCE_AND_RECEIPT_METADATA_PLAN_REPLAY_ONLY",checks:result.check_count,complete_result_identity:U.identity(resultRaw),complete_readbacks:receipts,complete_result:result,archived_code_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,new_ZIP_decoding_executed:false,refs_written:false,qualification:result.qualification};
}