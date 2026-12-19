function reviewRetained57ActualFinal(input) {
"use strict";
const {envelope,preparation,identity}=input,r=envelope.complete_report;
let primitives=0;
const need=(x,m)=>{primitives++;if(!x)throw Error("root retained final: "+m);};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const pin=(raw,p)=>same(identity(raw),{bytes:p.bytes,sha256:p.sha256});
const fromHex=h=>{need(typeof h==="string"&&h.length%2===0&&/^[0-9a-f]*$/.test(h),"complete canonical hex");const a=new Uint8Array(h.length/2);for(let i=0;i<a.length;i++)a[i]=parseInt(h.slice(i*2,i*2+2),16);return a;};
const toHex=a=>Array.from(a,n=>n.toString(16).padStart(2,"0")).join("");
const empty=identity(new Uint8Array(0));
need(r.status==="PASS_FINITE_LITERAL_OWNER_SOURCE_REGRESSION"&&r.error===null&&r.failed_stage===null,"successful actual full source report");
need(same(r.source,{bytes:11299969,sha256:"9e6dc820385807e5a357a23bd912653a3a339d33c03f1c5529ae83beb2d3cf51"}),"exact retained3439 Int64 source");
need(pin(preparation.complete_candidate_Owner,r.Owner_source)&&r.Owner_source.bytes===23247&&r.Owner_source.sha256==="4e0ee386d17eb8fcc08a1549cc14131a666be8dc9aea0fba987eff9e2796119d","literal candidate Owner source");
need(pin(input.preparation_raw,envelope.preparation)&&pin(input.wrapper_raw,envelope.wrapper),"exact frozen V3 and unchanged wrapper");
for(const [key,expected]of Object.entries(preparation.whole_code_identities))need(pin(preparation[key],expected),"complete recorded code "+key);
need(same(r.fixture,preparation.complete_fixture)&&same(identity(JSON.stringify(r.fixture)),preparation.fixture_identity),"entire original frozen fixture and V2 geometry correction");
need(same(r.initial_owner,empty)&&r.scope.Owner_injection===false&&!r.scope.native&&!r.scope.Torch&&!r.scope.Python&&!r.scope.old_JS_Session_used_for_transaction,"empty public source execution only");
need(r.complete_public_histories.length===113&&Object.keys(r.complete_states).length===72&&r.complete_tensor_observations.length===124&&r.complete_retained_boundaries.length===3,"entire final populations");
function decodeState(key){
 const s=r.complete_states[key];need(!!s&&s.identity.sha256===key,"named whole state");
 const d=s.complete_delta_from_empty;
 need(same(d.base,empty)&&same(d.result,s.identity)&&d.result_length===s.identity.bytes&&d.full_bytes_compared===d.result_length&&d.truncated_base_tail_hex==="","delta from true empty is entire state");
 need(Number.isSafeInteger(d.result_length)&&d.result_length>=0&&d.result_length<=1223312,"bounded actual state length");
 const raw=new Uint8Array(d.result_length);let end=-1;
 for(const e of d.complete_byte_differences){
  const b=fromHex(e.before_hex),a=fromHex(e.after_hex);
  need(Number.isSafeInteger(e.offset)&&e.offset>=0&&e.offset>end&&e.offset+a.length<=raw.length&&a.length>0&&b.length===a.length,"complete ordered disjoint maximal differences");
  need(b.every(x=>x===0)&&a.every(x=>x!==0),"empty-base complete unequal-byte interval");
  raw.set(a,e.offset);end=e.offset+a.length;
 }
 return raw;
}
function readABI(raw){
 const v=new DataView(raw.buffer,raw.byteOffset,raw.byteLength),B=139264,TAG=1n<<63n;
 const q=at=>{need(Number.isSafeInteger(at)&&at>=0&&at+8<=raw.length,"bounded exact word");return v.getBigUint64(at,true);};
 const words=(at,n)=>Array.from({length:n},(_,i)=>q(at+8*i));
 const slots=Number(q(B+16)),pool=Number(q(B+24)),base=B+144+slots*552;
 need(q(64)===3616483195992888392n&&q(B)===3616476577615795272n&&q(B+8)===2n&&base+pool===raw.length,"original complete Owner ABI");
 function row(kind,token){token=BigInt(token);const slot=Number(token&0xffffffn);need(Number.isInteger(slot)&&slot>=1&&slot<=slots&&(token>>24n&255n)===BigInt(kind),"typed exact slot");const a=words(B+128+((kind-1)*slots+slot-1)*64,8);need(a[0]===token>>32n&&a[1]===1n,"live exact token generation");return a;}
 function descriptor(node){node=BigInt(node);need(node>0n&&node<q(8),"live node index");const page=q(4096+8*Number(node>>8n));need((page&TAG)!==0n,"descriptor page tag");const at=base+Number(page&(TAG-1n))+672*Number(node&255n);return {at,words:words(at,84)};}
 function checkTensor(t,label){
  const tr=row(1,t.handle),desc=descriptor(tr[6]),d=desc.words,sw=row(2,d[27]),vw=row(3,d[28]);
  need(same(tr.map(String),t.complete_tensor_row)&&same(d.map(String),t.complete_descriptor_words)&&same(sw.map(String),t.complete_storage_row)&&same(vw.map(String),t.complete_Version_row),"all84 descriptor and24 typed row words "+label);
  const rank=Number(d[0]),dtype=Number(d[72]),width=dtype===0?4:dtype===4?8:0;
  need(rank===t.rank&&dtype===t.dtype&&width===t.width&&width===4&&desc.at===t.descriptor_offset&&String(tr[6])===t.node&&d[24]===BigInt(t.handle),"actual complete typed descriptor "+label);
  need(rank>=0&&rank<=64&&d[30]===1n&&d[38]===1n&&d[40]>0n&&tr[7]===BigInt(t.retained_enabled),"whole live and retain fields "+label);
  need(tr[2]===d[27]&&tr[3]===d[28]&&tr[4]===d[29]&&tr[5]===(sw[3]>=d[29]?sw[3]-d[29]:0n),"entire Tensor data relation "+label);
  const at=base+Number(sw[2]),size=Number(sw[3]);
  need(sw[3]<=sw[4]&&sw[5]>0n&&sw[7]===0n&&at>=base&&at+Number(sw[4])<=raw.length&&d[2]===TAG+sw[2]+d[29],"whole actual Storage extent "+label);
  const physical=raw.slice(at,at+size);
  need(toHex(physical)===t.physical_hex&&String(d[29])===t.offset_bytes&&String(d[4])===t.requires_grad&&String(d[1])===t.numel,"full physical data and metadata "+label);
  let shape,strides;
  if(rank<=4){shape=d.slice(12,12+rank);strides=d.slice(16,16+rank);need(t.geometry===null,"inline geometry "+label);}
  else{
   const hr=row(6,d[13]),gs=row(2,hr[2]),ga=base+Number(gs[2]),gb=Number(gs[3]),gwords=words(ga,gb/8);
   need(gb===64+rank*16&&same(hr.map(String),t.geometry.hold_row)&&same(gs.map(String),t.geometry.storage_row)&&String(hr[2])===t.geometry.storage&&String(d[13])===t.geometry.hold,"complete extended geometry rows "+label);
   need(toHex(raw.slice(ga,ga+gb))===t.geometry.complete_bytes_hex,"complete actual geometry bytes "+label);
   need(gwords[0]===5931051888428470065n&&gwords[1]===1n&&gwords[2]===BigInt(rank)&&gwords[3]===tr[6]&&gwords[4]===d[40]&&gwords[5]===d[1]&&gwords[6]===BigInt(gb)&&gwords[7]===0n,"all geometry header fields "+label);
   shape=gwords.slice(8,8+rank);strides=gwords.slice(8+rank);
  }
  need(same(shape.map(Number),t.shape)&&same(strides.map(Number),t.strides)&&shape.reduce((a,b)=>a*b,1n)===d[1],"complete dimensions and strides "+label);
  need(d[1]<=10000n&&d[29]%4n===0n,"finite exact logical materialization "+label);
  const logical=new Uint8Array(Number(d[1])*4);
  for(let n=0;n<Number(d[1]);n++){let rem=BigInt(n),off=d[29];for(let a=rank-1;a>=0;a--){need(shape[a]>0n,"nonempty finite axis");off+=(rem%shape[a])*strides[a]*4n;rem/=shape[a];}need(rem===0n&&off>=0n&&off+4n<=BigInt(size),"whole actual logical element extent");logical.set(physical.subarray(Number(off),Number(off)+4),4*n);}
  need(toHex(logical)===t.logical_hex,"every actual logical byte "+label);
  const query=[1n,BigInt(dtype),BigInt(rank),d[1],d[29]/4n,sw[3]/4n,d[27],d[28],vw[2],d[4],d[51],0n,rank>4?d[13]:0n,rank>4?d[14]:0n,...shape,...strides];
  need(same(query.map(String),t.complete_expected_public_query),"all actual public query fields "+label);
 }
 return {q,row,descriptor,checkTensor,base,slots,pool};
}
const byState=new Map();
for(const o of r.complete_tensor_observations){const list=byState.get(o.state.sha256)||[];list.push({tensor:o.tensor,label:o.label});byState.set(o.state.sha256,list);}
for(const b of r.complete_retained_boundaries){
 for(const [n,t]of Object.entries(b.before_targets)){const l=byState.get(b.before.sha256)||[];l.push({tensor:t,label:"boundary"+b.round+":before:"+n});byState.set(b.before.sha256,l);}
 for(const [n,t]of Object.entries(b.after_unrelated_targets)){const l=byState.get(b.after.sha256)||[];l.push({tensor:t,label:"boundary"+b.round+":after:"+n});byState.set(b.after.sha256,l);}
}
const stateProofs=[];let checkedCaptures=0,emptyObserved=null;
for(const [sha,s]of Object.entries(r.complete_states)){
 const raw=decodeState(sha);need(pin(raw,s.identity),"whole reconstructed state "+sha);
 const obs=byState.get(sha)||[];
 if(obs.length){const reader=readABI(raw);for(const o of obs){reader.checkTensor(o.tensor,o.label);checkedCaptures++;}}
 if(sha===r.final_committed.sha256){
  const reader=new Function("return ("+preparation.complete_final_empty_Owner_reader+");")();
  emptyObserved=reader(raw,[]);
  need(same(emptyObserved,r.complete_final_empty_Owner)&&emptyObserved.live_nodes.length===0,"original all-eight-table empty Owner gate rechecked on actual raw bytes");
  need(Object.keys(emptyObserved.complete_eight_tables["2"]).length===1&&Object.keys(emptyObserved.complete_eight_tables["6"]).length===1&&emptyObserved.complete_page_pairs.length===1,"only permanent descriptor page pair survives");
  need([1,3,4,5,7,8].every(k=>Object.keys(emptyObserved.complete_eight_tables[k]).length===0),"no live Tensor Version Saved or graph object");
 }
 stateProofs.push({identity:s.identity,complete_intervals:s.complete_delta_from_empty.complete_byte_differences.length,captures:obs.length});
}
need(emptyObserved!==null,"actual final Owner found");
const frameProofs=[],byLabel=new Map();
for(let i=0;i<r.complete_public_histories.length;i++){
 const f=r.complete_public_histories[i],a=fromHex(f.request_hex),b=fromHex(f.response_hex),av=new DataView(a.buffer),bv=new DataView(b.buffer);
 const aq=x=>av.getBigUint64(x,true),bq=x=>bv.getBigUint64(x,true);
 need(pin(a,f.request)&&pin(b,f.response)&&a.length>=32&&b.length>=32,"whole public wire pair "+i);
 need(f.returned===String(b.length)&&toHex(a.slice(0,8))==="48544f5243483033"&&toHex(b.slice(0,8))==="48544f5253503033","wire envelope and complete returned length "+i);
 need(aq(8)===BigInt(f.records.length)&&aq(16)===BigInt(a.length)&&aq(24)===0n&&bq(8)===3n&&String(bq(24))===f.status,"entire request/response header "+i);
 for(let j=0;j<f.records.length;j++)for(let k=0;k<8;k++)need(String(aq(32+64*j+8*k))===String(f.records[j][k]),"all wire record words "+i+":"+j+":"+k);
 need(same(f.source,r.source)&&same(f.Owner_source,r.Owner_source)&&same(r.complete_states[f.before.sha256].identity,f.before)&&same(r.complete_states[f.after.sha256].identity,f.after),"wire source and complete state binding "+i);
 if(i)need(same(f.before,r.complete_public_histories[i-1].after),"entire committed frame chain "+i);
 if(f.status!=="0")need(b.length===32&&bq(16)===0n,"exact short error response "+i);
 else {need(bq(16)===BigInt(f.records.length),"all successful response records "+i);if(f.records.length)need(String(bq(48))===f.value,"actual first result "+i);}
 const after=decodeState(f.after.sha256);if(after.length)need(new DataView(after.buffer).getBigUint64(0,true)===0n,"actual committed error header remains zero "+i);
 byLabel.set(f.label,f);frameProofs.push({index:i,label:f.label,status:f.status,before:f.before,after:f.after});
}
const negative=r.complete_public_histories.filter(f=>f.status!=="0");
need(negative.length===6,"all six actual negative frames");
for(const [label,status]of [["before-free-wrong-seed","2"],["nonselected-two-record-freed57","7"],["nonselected-freed-wrong-seed","2"]]){
 const f=byLabel.get(label);need(f.status===status&&same(f.before,f.after),"original refusal whole-state rollback "+label);
 const blocks=r.complete_Owner_execution_trace.slice(f.owner_trace_start,f.owner_trace_end).filter(x=>x.kind==="block").map(x=>x.function+"."+x.block);
 need(blocks.includes("step_impl.retained_decline")&&blocks.includes("step_impl.refusal")&&!blocks.includes("step_impl.semantic_commit"),"literal ordinary refusal control flow "+label);
}
const queryProofs=[];
for(const o of r.complete_tensor_observations){
 const q=byLabel.get(o.label+":query"),read=byLabel.get(o.label+":read");
 if(!q&&!read)continue;
 need(!!q&&!!read&&same(q.before,q.after)&&same(read.before,read.after)&&same(q.before,o.state),"full actual public tensor read state "+o.label);
 const qr=fromHex(q.response_hex),rr=fromHex(read.response_hex),dv=new DataView(qr.buffer);
 need(qr.length===64+8*o.tensor.complete_expected_public_query.length&&same(Array.from({length:(qr.length-64)/8},(_,i)=>String(dv.getBigUint64(64+8*i,true))),o.tensor.complete_expected_public_query)&&toHex(rr.slice(64))===o.tensor.logical_hex,"all public layout and logical response bytes "+o.label);
 queryProofs.push(o.label);
}
const value=t=>({dtype:t.dtype,shape:t.shape,strides:t.strides,offset:t.offset_bytes,physical:t.physical_hex,logical:t.logical_hex,storage:t.complete_descriptor_words[27],Version:t.complete_descriptor_words[28],version:t.complete_Version_row[2]});
const obsNamed=n=>{const a=r.complete_tensor_observations.filter(o=>o.label===n);need(a.length===1,"unique observed "+n);return a[0];};
const seed=fromHex(r.fixture.case.seed.physical_hex),seedView=new DataView(seed.buffer);
function seedTimes(n){const raw=new Uint8Array(seed.length),v=new DataView(raw.buffer);for(let i=0;i<seed.length;i+=4){const x=seedView.getFloat32(i,true);let y=x;for(let j=1;j<n;j++)y=Math.fround(y+x);v.setFloat32(i,y,true);}return toHex(raw);}
const boundaryProofs=[];
for(const b of r.complete_retained_boundaries){
 const f=r.complete_public_histories[b.public_history_index],events=r.complete_core_external_events.slice(f.external_events_start,f.external_events_end),trace=r.complete_Owner_execution_trace.slice(f.owner_trace_start,f.owner_trace_end),blocks=trace.filter(x=>x.kind==="block").map(x=>x.function+"."+x.block);
 need([2,3,4].includes(b.round)&&f.status==="7"&&b.error==="7"&&same(f.before,b.before)&&same(f.after,b.after)&&!same(b.before,b.after),"selected short-error semantic commit "+b.round);
 need(blocks.includes("step_impl.retained_prepare")&&blocks.includes("step_impl.retained_commit")&&blocks.includes("step_impl.semantic_header")&&blocks.includes("step_impl.semantic_commit")&&!events.some(e=>e.target==="entry"),"literal retained path without failing original entry "+b.round);
 need(same(events.filter(e=>e.phase==="after"&&e.target==="retainedfreed57_v1_prepare"),b.complete_prepare_outcomes)&&same(events.filter(e=>e.phase==="after"&&e.target==="clone_state"),b.complete_clone_outcomes),"all actual prepare and original clone outcomes "+b.round);
 const prepares=b.complete_prepare_outcomes,clones=b.complete_clone_outcomes;
 need(prepares.length===(b.round===3?2:1)&&clones.length===prepares.length&&clones.every(x=>same(x.original,b.before)),"every retry clones same committed source "+b.round);
 need(prepares.at(-1).returned==="1"&&prepares.at(-1).error==="0"&&same(prepares.at(-1).trial,b.after),"successful final trial is exact committed after "+b.round);
 if(b.round===3)need(prepares[0].returned==="0"&&prepares[0].error==="3"&&prepares[0].hint_slots==="64"&&prepares[0].hint_pool==="1048576"&&clones[0].pool==="524288"&&clones[1].pool==="1048576"&&blocks.includes("step_impl.retry"),"actual original pool exhaustion and larger retry");
 for(const [n,t]of Object.entries(b.after_unrelated_targets))need(same(t,b.before_targets[n]),"other complete binding unchanged "+b.round+":"+n);
 const published=obsNamed("error-root-gradient-round"+b.round);
 need(same(published.tensor,b.new_root_gradient)&&published.tensor.logical_hex===seedTimes(b.round)&&published.tensor.complete_Version_row[2]==="0","actual public root gradient exact repeated-add F32 bits "+b.round);
 const raw=decodeState(b.after.sha256),reader=readABI(raw),root=reader.descriptor(b.before_targets.third.node).words,grad=reader.descriptor(root[48]).words,pub=b.new_root_gradient.complete_descriptor_words.map(BigInt);
 need(root[45]===1n&&root[49]===grad[40]&&grad[50]>=1n&&grad[25]===0n&&pub[25]===1n,"actual private gradient then original public91 publication "+b.round);
 for(let k=0;k<84;k++)if(k!==24&&k!==25)need(grad[k]===pub[k],"all other82 descriptor words across original public91 "+b.round+":"+k);
 for(const n of ["m","y","third"]){const label="after-error"+b.round+":"+n,occurrences=r.complete_tensor_observations.filter(o=>o.label===label);need(occurrences.length===(n==="third"?1:2),"complete repeated direct-capture population "+label);for(const o of occurrences){const t=o.tensor;need(t.complete_descriptor_words[35]==="0"&&t.complete_descriptor_words[36]==="0"&&t.complete_descriptor_words[41]==="1"&&t.retained_enabled===1,"consumed Saved stays consumed "+label+":"+o.state.sha256);}}
 boundaryProofs.push({round:b.round,frame:b.public_history_index,prepare_count:prepares.length,actual_capacity_retry:b.round===3,logical_hex:published.tensor.logical_hex,private_state:b.after,public_state:published.state});
}
let held=0;
for(const o of r.complete_tensor_observations){
 const m=/^held-after-error([234]):([a-z]+):([1234])$/.exec(o.label);if(!m)continue;
 const original=obsNamed(m[3]==="1"?"original-gradient:"+m[2]:"error-root-gradient-round"+m[3]);
 need(same(value(o.tensor),value(original.tensor)),"old held complete data Storage and Version unchanged "+o.label);held++;
}
need(held===24,"all original and later held observations");
need(same(r.complete_Owner_instruction_mapping,preparation.complete_owner_instruction_mapping),"entire original literal Owner instruction mapping");
const lines=preparation.complete_candidate_Owner.split("\n");
for(const m of r.complete_Owner_instruction_mapping)need(lines[m.line-1]===m.complete_instruction,"whole literal Owner source mapping "+m.index);
const buffers=new Map(),loans=new Map();let live=0,peak=0,allocations=0,drops=0,createdLoans=0;
for(let i=0;i<r.complete_Owner_execution_trace.length;i++){
 const e=r.complete_Owner_execution_trace[i];need(e.event_index===i,"complete ordered literal trace");
 if(e.kind==="instruction")need(Number.isInteger(e.mapping_index)&&!!r.complete_Owner_instruction_mapping[e.mapping_index],"every executed Owner instruction has exact source");
 if(e.kind==="buffer.try_new"){need(e.success===true&&!buffers.has(e.buffer_id)&&BigInt(e.requested_bytes)===BigInt(e.actual_bytes),"actual successful allocation");buffers.set(e.buffer_id,{bytes:e.actual_bytes,active:true,loans:new Set()});live+=e.actual_bytes;peak=Math.max(peak,live);allocations++;need(live===e.live_bytes,"actual allocation live-byte accounting");}
 if(e.kind==="borrow.read"||e.kind==="borrow.mut"){const b=buffers.get(e.buffer_id);need(b&&b.active&&!loans.has(e.loan_id),"live owned buffer fresh loan");need(e.kind==="borrow.mut"?b.loans.size===0:[...b.loans].every(id=>loans.get(id).kind==="borrow.read"),"exclusive mutable or shared read borrow");loans.set(e.loan_id,{buffer:e.buffer_id,kind:e.kind,active:true});b.loans.add(e.loan_id);createdLoans++;}
 if(e.kind==="loan.end"){const l=loans.get(e.loan_id),b=buffers.get(e.buffer_id);need(l&&l.active&&l.buffer===e.buffer_id&&b.active&&b.loans.has(e.loan_id),"exact live loan consumed once");l.active=false;b.loans.delete(e.loan_id);}
 if(e.kind==="owner.drop"){const b=buffers.get(e.buffer_id);need(b&&b.active&&b.loans.size===0&&e.complete_identity.bytes===b.bytes,"owned buffer consumed once with no loans");b.active=false;live-=b.bytes;drops++;need(live===e.live_bytes,"actual drop live-byte accounting");}
}
need(allocations===229&&drops===229&&createdLoans===1020&&live===0&&peak===2451680&&[...loans.values()].every(x=>!x.active),"all229 owned buffers and1020 loans close exactly");
need(r.allocator_statistics.allocations===allocations&&r.allocator_statistics.current_live_bytes===live&&r.allocator_statistics.peak_live_bytes===peak&&r.allocator_statistics.allocation_failures===0&&r.final_close_consumed_all_owned_buffers===true,"reported allocator accounting equals entire raw trace");
for(const e of r.complete_core_external_events){const t=r.complete_Owner_execution_trace[e.owner_trace_event];need(t&&t.site===e.site&&t.target===e.target&&t.kind===(e.phase==="before"?"external-begin":"external-end"),"every original core call bound to literal Owner trace");}
need(r.scope.qualification==="HOLD"&&r.scope.host_allocator_failure_observed===false&&r.scope.downstream_Version_failure_semantics==="OPEN","finite source-only limits preserved");
return {schema:"heptatorch.retained57.actual-final.root-byte-review.v1",status:"PASS_COMPLETE_ACTUAL_SOURCE_BYTES_AND_OWNERSHIP",source:r.source,Owner_source:r.Owner_source,report_whole:input.report_whole,primitive_checks:primitives,complete_state_reviews:stateProofs,whole_state_count:stateProofs.length,complete_capture_reads:checkedCaptures,original_observations:124,complete_public_frames:frameProofs,public_query_read_pairs:queryProofs,complete_retained_boundary_reviews:boundaryProofs,old_held_observations:held,complete_final_empty_Owner:emptyObserved,final_state:r.final_committed,ownership_trace:{events:r.complete_Owner_execution_trace.length,allocations,drops,createdLoans,live_bytes:live,peak_live_bytes:peak,host_allocation_failures:0,complete_external_calls:r.complete_core_external_events.length},source_execution_rerun:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD",scope:"Independent complete delta/hash reconstruction, direct DataView ABI/Tensor/geometry reads, full public wire and commit chain, exact F32 seed accumulation, literal Owner borrow/drop accounting, and replay of the frozen original final empty-Owner reader. The original source VM is not rerun; no native or Torch result inferred."};
}