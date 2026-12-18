function reviewActual3394MutationBytes(packet,identity){
"use strict";
const r=packet.complete_report,need=(v,m)=>{if(!v)throw Error("3394 byte review: "+m)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const unhex=h=>{need(typeof h==="string"&&h.length%2===0&&/^[0-9a-f]*$/.test(h),"canonical entire hex");const b=new Uint8Array(h.length/2);for(let i=0;i<b.length;i++)b[i]=parseInt(h.slice(i*2,i*2+2),16);return b;};
const hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");
const q=(b,at)=>{need(Number.isSafeInteger(at)&&at>=0&&at+8<=b.length,"u64 extent");let n=0n;for(let i=7;i>=0;i--)n=n*256n+BigInt(b[at+i]);return n;};
const put=(b,at,n,width=8)=>{n=BigInt(n);for(let i=0;i<width;i++){b[at+i]=Number(n&255n);n>>=8n;}need(n===0n,"whole unsigned word");};
need(r.status==="PASS_COMPLETE_ACTUAL_SAME_STATE_MUTATION_AND_Saved6","actual result");
need(eq(r.source,{bytes:11128797,sha256:"01890199ff35fad722a10f2a169d237a528557966e244493c21b39d7d9d2c103"}),"fixed whole HIA");
const initial=unhex(r.complete_initial_state_hex);need(eq(identity(initial),r.initial)&&initial.length===699024,"whole initial Owner");
const states={};
for(const [sha,row] of Object.entries(r.complete_states)){
 const d=row.complete_delta_from_initial;need(eq(d.base,r.initial)&&eq(d.result,row.identity)&&d.result_length===initial.length&&d.full_bytes_compared===initial.length&&d.truncated_base_tail_hex==="","entire delta extent");
 const b=initial.slice();let end=0;
 for(const change of d.complete_byte_differences){const a=unhex(change.before_hex),z=unhex(change.after_hex),at=change.offset;need(Number.isSafeInteger(at)&&at>=end&&a.length>0&&a.length===z.length&&at+a.length<=b.length,"complete ordered difference");need(hex(initial.slice(at,at+a.length))===change.before_hex,"whole old bytes");need(a.some((x,i)=>x!==z[i]),"actual difference");b.set(z,at);end=at+a.length;}
 need(eq(identity(b),row.identity)&&row.identity.sha256===sha,"whole recovered Owner bytes");states[sha]=b;
}
need(Object.keys(states).length===4,"all four actual Owner states");
const capture=new Function("return ("+packet.complete_models.complete_tensor_capture+"\n);")();
for(const o of r.complete_tensor_observations){const b=states[o.state.sha256];need(b&&eq(identity(b),o.state),"observation state");need(eq(capture(b,4311744513n),o.tensor),"whole84 descriptor/Tensor/Storage/Version/geometry/logical capture");}
need(r.complete_tensor_observations.length===3,"three complete tensor observations");
const first=r.complete_tensor_observations[0].tensor,B=139264,slots=Number(q(initial,B+16)),dataBase=B+144+552*slots;
const addresses=[];for(let i=0;i<6;i++){let rem=i,at=dataBase+Number(first.complete_storage_row[2])+Number(first.offset_bytes);for(let a=first.rank-1;a>=0;a--){at+=(rem%first.shape[a])*first.strides[a]*4;rem=Math.floor(rem/first.shape[a]);}need(rem===0,"whole logical index");addresses.push(at);}
const vtoken=BigInt(first.complete_descriptor_words[28]),vslot=Number(vtoken&0xffffffn),versionAt=B+128+(2*slots+vslot-1)*64+16;
need(eq(addresses,r.actual_write_addresses)&&new Set(addresses).size===6&&versionAt===r.actual_Version_counter_raw_offset,"independently derived physical writes and original Version row");
need(q(initial,versionAt)===0n&&first.requires_grad==="1"&&first.rank===5&&first.dtype===0&&first.numel==="6","actual differentiable high-rank F32 leaf");
const words=[["201","1","1","4311744513","1048576000","1","0","0"],["201","1","1","4311744513","1056964608","1","0","0"],["202","1","2","4311744513","0","0","0","0"],["202","1","3","4311744513","0","0","0","0"],["57","4311744518","4311744516","1","0","0","0","0"],["53","0","0","0","0","0","0","0"],["91","4311744513","0","0","0","0","0","0"],["91","4311744514","0","0","0","0","0","0"],["91","4311744515","0","0","0","0","0","0"]];
need(r.complete_public_histories.length===9&&r.complete_original_entry_attempts.length===9&&r.steps.length===9,"all nine actual commands");
let previous=r.initial;const commands=[];
for(let i=0;i<9;i++){
 const h=r.complete_public_histories[i],step=r.steps[i],status=i===4?"6":"0",request=unhex(h.request_hex),response=unhex(h.response_hex),entry=r.complete_original_entry_attempts[i],a=h.attempts[0];
 need(h.label===step.label&&h.attempts.length===1&&eq(h.request_words,[words[i]])&&eq(identity(request),h.request)&&request.length===96,"entire fixed request");
 need(hex(request.slice(0,8))==="48544f5243483033"&&q(request,8)===1n&&q(request,16)===96n&&q(request,24)===0n,"full request header");for(let k=0;k<8;k++)need(q(request,32+8*k)===BigInt(words[i][k]),"every request word");
 need(eq(h.before,previous)&&eq(step.before,h.before)&&eq(step.after,h.after)&&step.expected===status&&step.actual===status&&h.status===status,"original state/status chain");
 need(eq(entry,{label:h.label,...a})&&eq(a.cloned,h.before)&&a.entry_status===status&&a.hint_slots==="0"&&a.hint_pool==="0"&&a.semantic_error_commit==="0","all original entry metadata");
 const er=unhex(a.entry_response_hex);need(eq(identity(er),a.entry_response)&&String(er.length)===a.entry_returned,"entire original entry response");
 need(eq(identity(response),h.response)&&hex(response.slice(0,8))==="48544f5253503033"&&q(response,8)===3n&&q(response,24)===BigInt(status),"entire session response");
 need(states[h.before.sha256]&&states[h.after.sha256]&&states[a.complete_trial_state.sha256],"all complete before/after/trial states present");
 if(i===4){need(a.discarded_trial===true&&a.committed!==true&&eq(h.before,h.after)&&response.length===32,"Saved6 complete atomic discard");}
 else {need(a.committed===true&&eq(a.complete_trial_state,h.after)&&hex(er)===h.response_hex,"entire success trial committed");}
 previous=h.after;commands.push({label:h.label,request:h.request,response:h.response,entry_response:a.entry_response,before:h.before,after:h.after,trial:a.complete_trial_state,status,committed:i!==4});
}
let expected=initial.slice();
for(let i=0;i<2;i++){const word=i===0?0x3e800000:0x3f000000;for(const at of addresses)put(expected,at,word,4);put(expected,versionAt,i+1);const observed=states[r.steps[i].after.sha256];need(observed.length===expected.length&&observed.every((b,k)=>b===expected[k]),"every Owner byte equals six stores and one Version increment");need(eq(identity(expected),r.steps[i].complete_independently_patched_Owner_identity),"independent full expected identity");const cap=r.complete_tensor_observations[i+1].tensor;need(cap.logical_hex===(i===0?"0000803e":"0000003f").repeat(6)&&cap.complete_Version_row[2]===String(i+1),"complete values and Version counter");}
const snapshot=identity(expected);for(let i=2;i<9;i++)need(eq(r.steps[i].before,snapshot)&&eq(r.steps[i].after,snapshot),"all reads/rejected backward preserve entire Owner");
const finalTensor=r.complete_tensor_observations[2].tensor,query=unhex(r.complete_public_histories[2].response_hex),payload=new Uint8Array(finalTensor.complete_expected_public_query.length*8);
finalTensor.complete_expected_public_query.forEach((w,i)=>put(payload,i*8,w));
need(hex(query.slice(64))===hex(payload)&&r.complete_public_histories[2].value==="4311744513","all query words exactly match complete tensor");
need(r.complete_public_histories[3].response_hex.slice(128)==="0000003f".repeat(6),"all six read elements");need(r.complete_public_histories[5].value==="1","actual whole Owner audit");for(let i=6;i<9;i++)need(r.complete_public_histories[i].value==="0","no gradient published");
need(eq(r.actual_committed,snapshot),"full final Owner");
return {schema:"current3394-root-full-actual-mutation-data-review-v1",status:"PASS_COMPLETE_SAME_STATE_ACTUAL_OUTPUT_BYTES_REVIEW",source:r.source,initial:r.initial,complete_states:Object.values(r.complete_states).map(x=>x.identity),complete_frames:commands,independently_derived_write_addresses:addresses,independently_derived_Version_counter_offset:versionAt,Version_sequence:[0,1,2],all699024bytes_equal_to_independent_expected_each_fill:true,all_read_and_Saved6_committed_states_unchanged:true,all_three_complete_tensor_observations_redecoded:true,final:snapshot,scope:{source_model_actual_outputs_reviewed:true,root_VM_reexecuted:false,fresh_case13_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,full_rewrite_complete:false}};
}
