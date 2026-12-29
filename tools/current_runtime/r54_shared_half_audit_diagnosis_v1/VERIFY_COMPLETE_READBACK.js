function verifySharedWire(x,B,decode){
const need=(c,m)=>{if(!c)throw Error(m)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const events=x.events_original_utf8.trim().split("\n").map(t=>JSON.parse(t)),result={stream_pins:{},frames:[]},decoded={};
need(events.length===69,"events");
for(const side of ["request","response"]){
 const raw=decode(x.streams[side].data_base64);need(eq(B.pin(raw),{bytes:x.streams[side].bytes,sha256:x.streams[side].sha256}),side+" stream");
 let at=0;const out=[],rows=x.all69_complete_envelopes_and_events_and_u64_words[side];
 for(let i=0;i<69;i++){
  need(at+16<=raw.length,"header");const v=new DataView(raw.buffer,raw.byteOffset+at,raw.length-at);
  need(String.fromCharCode(...raw.slice(at,at+8))===(side==="request"?"HTOWNR01":"HTOWNS01"),"magic");
  const size=v.getBigUint64(8,true);need(size<=BigInt(Number.MAX_SAFE_INTEGER),"size exact");const n=Number(size),end=at+16+n;
  need(end<=raw.length,"bounds");const env=raw.slice(at,end),body=raw.slice(at+16,end),e=rows[i];
  need(e.ordinal===i+1&&e.body_bytes===n,"ordinal/size");need(eq(B.pin(env),e.envelope_pin),"envelope");
  const expected=decode(e.body_base64);need(expected.length===body.length&&expected.every((v,j)=>v===body[j]),"whole body");
  const dv=new DataView(body.buffer,body.byteOffset,body.byteLength),words=[];
  for(let j=0;j+8<=body.length;j+=8)words.push(dv.getBigUint64(j,true).toString());
  const tail=Array.from(body.slice(words.length*8)).map(v=>v.toString(16).padStart(2,"0")).join("");
  need(eq(words,e.complete_words_le)&&tail===e.tail_hex,"whole words/tail");
  need(events[i].frame===i+1&&eq(events[i][side],B.pin(env)),"event");
  out.push({ordinal:i+1,words,envelope_pin:B.pin(env)});at=end;
 }
 need(at===raw.length&&rows.length===69,"EOF");decoded[side]=out;result.stream_pins[side]=B.pin(raw);
}
for(let i=0;i<69;i++){
 const q=decoded.request[i],r=decoded.response[i],status=Number(r.words[3]);need(events[i].status===status,"status");
 result.frames.push({ordinal:i+1,first_opcode:q.words[4],request_words:q.words,status,response_words:r.words,request_envelope:q.envelope_pin,response_envelope:r.envelope_pin});
}
result.error_frames=result.frames.filter(r=>r.status!==0).map(r=>({ordinal:r.ordinal,status:r.status,first_opcode:r.first_opcode}));
return result;
}

function verifySharedCensusReview(input,wire,B,decode){
const need=(c,m)=>{if(!c)throw Error(m)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
need(input.function_count===25&&Object.keys(input.functions).length===25,"complete25");
for(const [n,r] of Object.entries(input.functions)){
 need(eq(B.pin(r.text),{bytes:r.bytes,sha256:r.sha256}),"whole function "+n);
 need(r.text.startsWith("fn "+n+"(")&&r.text.endsWith("end\n"),"whole boundaries "+n);
 const calls=[...new Set([...r.text.matchAll(/"function":"([^"]+)"/g)].map(m=>m[1]))].sort();
 need(eq(calls,r.calls),"whole call list "+n);
}
const f=n=>input.functions[n].text;
need(f("rankn_half_binding_count_r54_v1").includes('accepted:bool = bool.and(original_accepted,r54_same_type)'),"same dtype");
need(f("rankn_half_binding_census_r54_v1").includes("equal:bool = compare.eq(expected,ltotal)"),"whole count equality");
need(f("scanad3845_gradient").includes("v14:bool = compare.eq(v10,v13)"),"208==400");
need(f("scanad3845_gradient_incoming").includes("a46:bool = compare.le(a45,owner_refs)")&&f("scanad3845_gradient_incoming").includes("a50:bool = compare.eq(done_refs,done_count)"),"incoming exact count");
need(f("ranknshared3230_assign_finish").indexOf('"function":"finish_command"')<f("ranknshared3230_assign_finish").indexOf('"function":"ranknshared3230_census"'),"census after finish");
const b=f("scanad3845_basic");
for(const s of ['scb_loop_first:u64 = const() {"value":408}','scb_600:u64 = const() {"value":600}','scb_or_word:u64 = select(scb_is600,scb_zero,scb_word)','scb_next_acc:u64 = bit.or(scb_acc,scb_or_word)','scb_last:u64 = const() {"value":664}','scb_before_gap:u64 = const() {"value":568}','scb_after_gap:u64 = const() {"value":584}'])need(b.includes(s),"metadata statement");
need(b.includes("v203:bool = compare.eq(sca_acc,sca_zero)")&&b.includes("v257:bool = bool.and(v203,v212)"),"zero union required");
need(b.includes("shared_high:bool = compare.gt(sca_rank,sca_four)")&&b.includes("v248:u64 = select(shared_high,v236,sca_one)")&&b.includes("v249:bool = compare.le(v247,v248)"),"high-rank shared u32 limit");
const offsets=[];for(let i=408;i<=664;i=i===568?584:i+8)offsets.push(i);
need(offsets.length===32&&offsets[1]===416&&offsets[23]===600&&!offsets.includes(576),"exact ordered metadata offsets");
const wire_result=verifySharedWire(wire,B,decode);
need(eq(wire_result.error_frames,[{ordinal:63,status:9,first_opcode:"53"}]),"actual sole wire error");
return {schema:"r54.shared-half-census.readonly-code-check.v1",status:"PASS_WHOLE_SOURCE_AND_ORIGINAL_WIRE_READBACK_ONLY",whole_functions:25,whole_function_bytes:Object.values(input.functions).reduce((s,r)=>s+r.bytes,0),metadata_offsets:offsets,metadata416_in_zero_union:true,wire_result,additional_hia_execution:false,additional_native_execution:false,source_or_native_qualification:null};
}
