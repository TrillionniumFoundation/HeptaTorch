function verifyOriginalPublic13CapacityRetry(wholeSource,supportSource,engineCode,initialDocument,packets,identity) {
"use strict";
const need=(v,m)=>{if(!v)throw Error("original setup retry: "+m)},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),hex=s=>Uint8Array.from((s.match(/../g)||[]).map(x=>parseInt(x,16)));
const q=(raw,at)=>{need(Number.isSafeInteger(at)&&at>=0&&at+8<=raw.length,"word extent");let n=0n;for(let i=7;i>=0;i--)n=(n<<8n)|BigInt(raw[at+i]);return n;};
const defs={};for(const [raw,allowExisting]of [[wholeSource,false],[supportSource,true]])for(const m of raw.matchAll(/^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n/gm)){if(defs[m[1]]){need(allowExisting,"unique complete aggregate function");continue;}defs[m[1]]=m[0];}
need(Object.keys(defs).length===2920,"exact whole model function count");
const modelMap=identity(JSON.stringify(Object.entries(defs).sort((a,b)=>a[0].localeCompare(b[0]))));
need(same(modelMap,{bytes:10019064,sha256:"f70dc761c1f884af8423f347706cd5895018276ce899d5a97cbc3c51cb83b8d8"}),"entire original model map");
const vm=new Function("return ("+engineCode+"\n);")()(defs,[]);
const initial=new Uint8Array(Number(139264n+vm.run("so_state_size",[64n,131072n])));
need(vm.run("init_state",[initial,64n,131072n])===1n,"original init_state execution");
const expectedInitial=new Uint8Array(initialDocument.complete_length);for(const r of initialDocument.ordered_maximal_nonzero_runs)expectedInitial.set(hex(r.hex),r.offset);
need(same(identity(initial),initialDocument.identity)&&initial.every((x,i)=>x===expectedInitial[i]),"all original initialized bytes");
const enlarged=new Uint8Array(Number(139264n+vm.run("so_state_size",[64n,524288n])));
need(vm.run("clone_state",[initial,enlarged,64n,524288n])===0n,"original clone_state executes");
need(same(identity(initial),initialDocument.identity),"whole initial unchanged after original migration");
function restore(d) {
need(same(d.base,initialDocument.identity)&&d.base_normalization==="truncate or extend with zero bytes to result_length before applying every recorded difference","exact delta base");
const out=new Uint8Array(d.result_length);out.set(initial.slice(0,out.length));need(d.full_bytes_compared===out.length&&d.truncated_base_tail_hex==="","full retained base");
let end=0;for(const r of d.complete_byte_differences){const before=hex(r.before_hex),after=hex(r.after_hex);need(r.offset>=end&&before.length===after.length&&before.length>0&&r.offset+after.length<=out.length,"complete difference range");for(let i=0;i<before.length;i++){need(out[r.offset+i]===before[i]&&before[i]!==after[i],"every before byte");out[r.offset+i]=after[i];}end=r.offset+after.length;}
need(same(identity(out),d.result),"whole reconstructed trial");return out;
}
const rows=[];
for(const p of packets){
const r=p.report,h=r.complete_public_histories[0],a=h.attempts,trial=r.complete_original_entry_attempts;
need(h.request_words.length===1&&h.request_words[0][0]==="147"&&a.length===2&&same(h.before,initialDocument.identity),"only first input creation with exactly two attempts");
need(a[0].ordinal===0&&a[0].slots==="64"&&a[0].pool==="131072"&&a[0].entry_status==="3"&&a[0].hint_slots==="64"&&a[0].hint_pool==="524288"&&a[0].semantic_error_commit==="0"&&a[0].discarded_trial_retry_from_original_committed===true&&!a[0].committed,"all original first failure fields");
need(a[1].ordinal===1&&a[1].slots==="64"&&a[1].pool==="524288"&&a[1].entry_status==="0"&&a[1].hint_slots==="0"&&a[1].hint_pool==="0"&&a[1].semantic_error_commit==="0"&&a[1].committed===true,"all successful retry fields");
const c0=restore(trial[0].cloned_state),c1=restore(trial[1].cloned_state),failed=restore(trial[0].actual_trial_state),success=restore(trial[1].actual_trial_state);
need(c0.length===initial.length&&c0.every((x,i)=>x===initial[i]),"first complete clone is unchanged original Owner");
need(c1.length===enlarged.length&&c1.every((x,i)=>x===enlarged[i]),"retry whole clone equals fresh original clone_state from initial Owner");
need(q(failed,0)===3n&&q(failed,48)===64n&&q(failed,56)===524288n&&q(success,0)===0n&&q(success,48)===0n&&q(success,56)===0n,"actual full trial error/hint bytes");
const response0=hex(trial[0].response_hex),response1=hex(trial[1].response_hex);
need(response0.length===64&&response1.length===64&&q(response0,24)===3n&&q(response0,32)===147n&&q(response0,40)===3n&&q(response0,48)===0n&&q(response1,24)===0n&&q(response1,32)===147n,"all failure/success response words");
need(same(h.after,identity(success))&&same(h.response,identity(response1))&&h.response_hex===trial[1].response_hex&&h.status==="0","only successful retry state/reply becomes committed");
need(r.public_call.attempts.length===1,"no target matmul allocation retry inferred");
need(r.complete_public_histories.reduce((n,x)=>n+x.attempts.length-1,0)===1,"only original first creation retries in this case");
rows.push({case_index:p.case_index,name:r.case.name,initial:identity(c0),failed_trial:identity(failed),retry_clone:identity(c1),committed_success:identity(success),complete_retry_clone_bytes_equal_original_execution:true,failed_trial_discarded:true,target_matmul_capacity_retry:false});
}
need(rows.length===13,"all thirteen complete source cases");
return{schema:"heptatorch.public32.owner131072.root-original-capacity-retry.v1",status:"PASS_COMPLETE_ORIGINAL_CREATE147_RETRY_SOURCE_EVIDENCE",source:identity(wholeSource),whole_model_function_map:modelMap,engine:identity(engineCode),initial:identity(initial),original_fresh_clone:identity(enlarged),complete_retries:rows,original_init_and_clone_executed:true,all_13_complete_cloned_bytes_compared:true,source_entry_executed_by_root_for_these_cases:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}