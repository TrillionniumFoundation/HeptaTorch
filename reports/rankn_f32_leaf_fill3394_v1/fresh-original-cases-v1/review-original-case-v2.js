function reviewOriginal3394Case(input,identity){
"use strict";
const need=(v,m)=>{if(!v)throw Error("root original3394: "+m)},canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v,same=(a,b,m)=>need(JSON.stringify(canon(a))===JSON.stringify(canon(b)),m),ev=s=>new Function("return ("+s+"\n);")();
const rp={bytes:844163,sha256:"8d1521a390f858f8bf63313885ac38d4277792285f2296f8048745205c2c2b69"},op={bytes:753888,sha256:"04317cb69621bb1003960628a0cb4ec8de9d7e3188683d2292b00fa74d825080"};
same(identity(input.runnerRaw),rp,"entire current runner packet");
same(identity(input.originalRunnerRaw),op,"entire original17 runner packet");
const n=JSON.parse(input.runnerRaw),o=JSON.parse(input.originalRunnerRaw),r=JSON.parse(input.raw),e=input.execution,ix=e.case_index;
need(ix>=13&&ix<=16,"only current source finite cases13 through16");
same(identity(input.raw),{bytes:input.reportLocator.bytes,sha256:input.reportLocator.sha256},"complete report");
same({blob:e.report.blob,bytes:e.report.bytes,sha256:e.report.sha256},input.reportLocator,"actual execution frozen report identity");
if(e.report.direct_whole_blob_readback===true){same(e.report,{...input.reportLocator,whole_git_blob_sha1_verified:true,complete_remote_readback:true,direct_whole_blob_readback:true},"actual direct frozen report");}
else{
need(e.report.direct_whole_blob_readback===false&&e.report.complete_remote_readback_via_ordered_parts===true&&e.report.whole_blob_creation_confirmed===true&&e.report.whole_git_blob_sha1_verified===true&&e.report.expected_whole_git_blob_sha1===e.report.blob&&e.report.concatenation==="parts in declared order without separators","complete ordered-part receipt");
need(Array.isArray(input.completePartReadbacks)&&input.completePartReadbacks.length===e.report.parts.length,"every complete fetched part");
let offset=0;for(let i=0;i<e.report.parts.length;i++){const p=e.report.parts[i],q=input.completePartReadbacks[i];need(p.part===i&&p.start===offset&&p.end_exclusive===offset+p.bytes&&p.complete_remote_readback===true&&q.blob===p.blob,"ordered complete part coordinates");same(identity(q.raw),{bytes:p.bytes,sha256:p.sha256},"every complete fetched part pin");offset=p.end_exclusive;}
need(offset===input.reportLocator.bytes&&input.completePartReadbacks.map(x=>x.raw).join("")===input.raw,"entire unseparated concatenation");
}
const preserve=["complete_original_cases","complete_cases","complete_reference_results","complete_tensor_capture","complete_original_engine","complete_original_session","complete_original_byte_delta","complete_original_final_empty_Owner_reader","complete_reverse_reference"];
const preserved=preserve.map(k=>{same(n[k],o[k],"unchanged original "+k);return{name:k,identity:identity(typeof n[k]==="string"?n[k]:JSON.stringify(n[k]))}});
const h=ev(input.wholeEditCode)(identity),der=n.complete_runner_derivation,expectedEdits=[["3392","3394"],["3391","3393"],["11117245","11123221"],["78c473c0f8fc83999300e5925130d80d4b9c9c5393bb17838b7edad0568c7373","d2227485e76ed2a8077490b33231f996a6254da4c4ed603674e28636841c7c94"],["11120421","11128797"],["6de5aee85232dcce0c897e092f9e3a1143e74466201894a283e2b6a3292a901f","01890199ff35fad722a10f2a169d237a528557966e244493c21b39d7d9d2c103"]];
same(der.complete_edits.map(x=>[x.before,x.after]),expectedEdits,"only original runner source labels and identities");
let source=n.complete_original_runner;const edits=[];
for(const row of der.complete_edits){const z=h.makeEdit(source,row.before,row.after,"runner identity binding");same(z.row.positions,row.offsets,"all offsets");same(z.row.input,row.before_identity,"whole before");same(z.row.output,row.after_identity,"whole after");edits.push(z.row);source=z.output;}
need(source===n.complete_runner,"whole exact derived runner");const runnerReview=h.whole(n.complete_original_runner,source,{original:der.original,current:der.derived,edits});
same(r.case,o.complete_cases[ix],"entire original fixture");same(r.expected_finite_reference,ev(o.complete_reverse_reference)(r.case),"reexecuted independent finite reference");
same(r.source,{bytes:11128797,sha256:"01890199ff35fad722a10f2a169d237a528557966e244493c21b39d7d9d2c103"},"current whole HIA source");
need(r.status==="PASS_COMPLETE_FINITE_CURRENT3394_NONRETAINING_PUBLIC_SOURCE_MODEL"&&r.mode==="candidate","actual successful source report");

same(identity(input.decoderCode),{bytes:17782,sha256:"ca0a92715f5fa30bf81d7959a649175927deaa04ed3f6633ab36e55ff46076b2"},"fixed complete data decoder");
h.whole(input.originalDecoderCode,input.decoderCode,input.decoderDerivation.ledger);
const dec=ev(input.decoderCode)(identity,b=>identity(b).sha256),dataAudit=dec.audit(input.raw,{id:r.case.name,bytes:input.reportLocator.bytes,sha256:input.reportLocator.sha256,commands:e.public_commands,attempts:e.original_entry_attempts,states:e.whole_states,tensors:r.complete_tensor_observations.length});
const initial=dec.hex(r.complete_original_initial_state_hex,"initial"),cache=new Map(),state=pin=>{if(pin.sha256===r.original_initial.sha256)return initial;if(!cache.has(pin.sha256)){need(Object.hasOwn(r.complete_states,pin.sha256),"state present");cache.set(pin.sha256,dec.decodeRow(initial,r.original_initial,pin.sha256,r.complete_states[pin.sha256]).bytes);}const b=cache.get(pin.sha256);same(identity(b),pin,"entire state reconstruction");return b;};
const capture=ev(n.complete_tensor_capture),observeEmpty=ev(n.complete_original_final_empty_Owner_reader);
const observations=r.complete_tensor_observations.map((x,i)=>{const actual=capture(state(x.state),x.tensor.handle);same(actual,x.tensor,"all tensor/geometry/Version/value fields "+x.label);return{index:i,label:x.label,state:x.state,whole_tensor:identity(JSON.stringify(actual)),descriptor_words:84,logical_bytes:actual.logical_hex.length/2};});
const finalEmpty=observeEmpty(state(r.final),[]);same(finalEmpty,r.complete_final_empty_Owner,"original whole empty Owner reader");need(finalEmpty.live_nodes.length===0&&Object.keys(finalEmpty.seen).length===0,"no live tensors at end");
const history=new Map();for(const row of r.public_source_histories){need(!history.has(row.label),"unique public stage");history.set(row.label,row);}
const command=(label,opcode,status)=>{const x=history.get(label);need(x&&x.request_words.length===1&&x.request_words[0][0]===String(opcode)&&x.status===String(status),"fixed public command "+label);return x;};
const tensors=new Map(r.complete_tensor_observations.map(x=>[x.label,x.tensor]));
let forwardComparisons=0;for(const op of r.case.operations){if(r.case.forward_refusal?.name===op.name)break;const t=tensors.get("forward-result:"+op.name),ref=r.expected_finite_reference.forward[op.name];need(t&&ref&&t.logical_hex===ref.logical_hex,"every forward value bit "+op.name);same(t.shape,ref.shape,"every forward shape");forwardComparisons++;}
need(!r.public_source_histories.some(x=>x.request_words.some(w=>w[0]==="93")),"nonleaf retention never enabled");
if(ix!==15){same(r.nonleaf_retention_default_query,{status:"0",value:"0",whole_Owner_unchanged:true,enabled:false,setter93_called:false},"original disabled nonleaf94 report");const q=command("current-nonleaf-retention-remains-disabled",94,0);need(q.value==="0","default94 value0");same(q.before,q.after,"default94 entire Owner unchanged");}
let behavior,leafGradientComparisons=0;
if(ix===13){
same(r.cycles,[{expected_error:6,observed_status:"6",whole_Owner_atomic_refusal:true}],"original Saved refusal");
need(r.forward_completed&&r.actual_forward_refusals.length===0,"both forward layers completed");
const mut=r.actual_Version_mutation,before=tensors.get("before-Saved-Version-mutation"),after=tensors.get("after-Saved-Version-mutation");
same(mut,{input:"a",before,after,fill_status:"0"},"full mutation report");
const fill=command("public-inplace-no-grad-fill",201,0);same(fill.request_words[0],["201","1","1",before.handle,"1048576000","1","0","0"],"original exact .25 no-grad public201");
need(BigInt(after.complete_Version_row[2])===BigInt(before.complete_Version_row[2])+1n,"one Version increment");
same(after.complete_descriptor_words,before.complete_descriptor_words,"fill preserves all84 descriptor words");
same(after.complete_storage_row,before.complete_storage_row,"fill preserves storage row");

const a=state(fill.before),b=state(fill.after),expected=a.slice(),base=139264,slots=Number(dec.get(a,base+16,"slots")),start=base+144+552*slots,storage=start+Number(before.complete_storage_row[2]),at=[];
for(let i=0;i<Number(before.numel);i++){let rem=i,offset=0;for(let k=before.shape.length-1;k>=0;k--){offset+=(rem%before.shape[k])*before.strides[k];rem=Math.floor(rem/before.shape[k]);}need(rem===0,"whole linear coordinate");const p=storage+Number(before.offset_bytes)+offset*4;expected.set([0,0,128,62],p);at.push(p);}
const versionToken=BigInt(before.complete_descriptor_words[28]),versionSlot=Number(versionToken&0xffffffn);need((versionToken>>24n&255n)===3n,"typed Version token");const versionAt=base+128+(2*slots+versionSlot-1)*64+16;let v=BigInt(before.complete_Version_row[2])+1n;for(let j=0;j<8;j++){expected[versionAt+j]=Number(v&255n);v>>=8n;}need(v===0n&&dec.equalBytes(expected,b),"every committed byte equals six fill stores plus one Version increment");
need(after.logical_hex==="0000803e".repeat(6),"all six exact F32 .25 values");
const refused=command("backward-first-retained",57,6);same(refused.before,refused.after,"entire Saved refusal committed state");
for(const name of Object.keys(r.case.inputs)){const q=command("refused-backward-zero-gradient:"+name,91,0);need(q.value==="0","no gradient published "+name);}
behavior={original_case13:true,fill_addresses:at,version_counter_offset:versionAt,complete_fill_bytes_compared:a.length,only_six_F32_values_and_Version_changed:true,backward57_Saved6:true,whole_Owner_atomic_refusal:true,leaf_gradients_absent:["a","b","c"]};
}else if(ix===15){
need(!r.forward_completed&&r.case.forward_refusal.error===7&&r.cycles.length===0,"original unsupported third layer boundary");
const q=command("forward:third",32,7);same(q.before,q.after,"third layer atomic refusal");
need(!r.public_source_histories.some(x=>x.request_words.some(w=>w[0]==="57")),"backward not attempted");
behavior={original_case15:true,third_layer_status7_preserved:true,arbitrary_depth_supported:false,functionality_blocker_remains:true};
}else{
need(r.forward_completed&&r.cycles.length===2&&r.cycles[0].retain_graph===1&&r.cycles[1].retain_graph===0&&r.cycles.every(x=>x.backward_status==="0"),"both original successful backward cycles");
for(const cycle of r.cycles)for(const [name,t]of Object.entries(cycle.leaf_gradients)){const ref=r.expected_finite_reference.leaf_gradients[name];need(ref&&t.logical_hex===ref.logical_hex,"every leaf gradient value bit");same(t.shape,ref.shape,"every leaf gradient shape");leafGradientComparisons++;}
need(r.cycles[1].freed_graph_status==="7"&&r.cycles[1].freed_graph_complete_Owner_unchanged===true,"freed graph refusal");
if(ix===14){const q=command("wrong-seed-atomic-refusal",57,2);same(q.before,q.after,"wrong seed complete atomic refusal");}
behavior={both_original_backwards:true,freed_graph7:true,wrong_seed2_before_valid:ix===14,dtype:r.case.dtype};
}
command("initial-complete-Owner-audit",53,0);const last=command("final-complete-Owner-audit",53,0);need(last.value==="1","original final53 audit");
need(r.scope.actual_native===false&&r.scope.actual_Torch===false&&r.scope.production_qualification==="HOLD","execution boundary");
return{schema:"heptatorch.current3394-original-case-root-complete-review.v1",status:"PASS_COMPLETE_ORIGINAL_FINITE_CASE_STATE_AND_VALUE_REVIEW",case_index:ix,case_name:r.case.name,source:r.source,report:input.reportLocator,runner_packet:rp,original17_packet:op,original_preserved_sources:preserved,whole_runner_derivation_review:runnerReview,complete_data_audit:dataAudit,all_tensor_fields_recomputed:observations,all_final_Owner_tables_recomputed:true,forward_value_comparisons:forwardComparisons,leaf_gradient_value_comparisons:leafGradientComparisons,behavior,source_model_reexecuted_by_root:false,native_executed:false,Torch_executed:false,full_pytorch_rewrite_complete:false,qualification:"HOLD"};
}
