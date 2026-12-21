async function reviewOriginal597BoundedSpans(input,readWhole) {
"use strict";
let checks=0;const reads=[];
function need(ok,message){checks++;if(!ok)throw Error("original597 bounded SOURCE: "+message);}
function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
const U=new Function(await readWhole(input.utilities.identity))();
const G=new Function(await readWhole(input.utilities.git)+";return gitBlobSha;")();
const J=new Function(await readWhole(input.utilities.lossless))();
async function get(pin){const raw=await readWhole(pin);need(typeof raw==="string"&&G(raw,U)===pin.blob_sha&&eq(U.identity(raw),{bytes:pin.bytes,sha256:pin.sha256}),"whole pinned input "+pin.blob_sha);reads.push(pin);return raw;}
const proof=JSON.parse(await get(input.proof)), storage=JSON.parse(await get(input.storage));
const receipt=JSON.parse(await get(input.reference_receipt));
need(proof.schema==="heptatorch.original597.complete-verbatim-case-extraction.v1"&&proof.status==="PASS_ALL_597_ORIGINAL_SPEC_BYTES_EXTRACTED_ONLY","fixed original extraction evidence");
need(proof.mapping.length===597&&proof.historical_population_identity_recreated===false&&proof.whole_original_report_inverse_verified===true,"whole earlier extraction and inverse scope");
need(eq(proof.derived_identity,storage.logical_identity)&&storage.logical_blob_created===false,"derived data has no invented aggregate Git object");
need(eq(proof.original_reference,receipt.raw)&&receipt.all_remote_readback_parts_equal_complete_original_ranges===true,"complete original report identity and durable parts");
need(receipt.raw.bytes===22502680&&receipt.raw.sha256==="f300e92e6c3f5e090d34ac87a83b8e677aec99895d797d4c4c9d27b38fe20fcf","actual historical reference");
let fragments=[],at=0;
for(let i=0;i<storage.parts.length;i++){const p=storage.parts[i];need(p.ordinal===i&&p.byte_offset===at&&p.character_offset===at&&p.bytes<=900000,"derived contiguous piece");const raw=await get(p);need(!/[^\x00-\x7f]/.test(raw),"derived original ASCII words");fragments.push(raw);at+=raw.length;}
let derived=fragments.join("");fragments=null;
need(eq(U.identity(derived),{bytes:storage.logical_identity.bytes,sha256:storage.logical_identity.sha256})&&G(derived,U)===storage.logical_identity.blob_sha,"complete derived logical bytes and Git identity");
need(at===7900152&&storage.parts.length===9,"all derived pieces exact EOF");
const parts=receipt.storage_parts;let partAt=0,partOrdinal=0,buffer="",bufferOffset=0,tail="",maxPiece=0;
async function nextPart(){
  need(partOrdinal<parts.length,"original report part available");
  const p=parts[partOrdinal];need(p.ordinal===partOrdinal&&p.byte_offset===partAt&&p.character_offset===partAt&&p.bytes<=900000,"original reference contiguous part");
  tail=(tail+buffer).slice(-256);buffer=await get(p);bufferOffset=partAt;
  need(!/[^\x00-\x7f]/.test(buffer),"original report exact ASCII byte/character ranges");
  partAt+=buffer.length;partOrdinal++;maxPiece=Math.max(maxPiece,buffer.length);
}
async function span(start,bytes){
  while(partOrdinal===0||start>=bufferOffset+buffer.length)await nextPart();
  need(start>=bufferOffset&&bytes>0,"monotone original spec range");
  const pre=(tail+buffer.slice(0,start-bufferOffset)).slice(-256);
  need(/"spec"\s*:\s*$/.test(pre),"literal original row spec field boundary");
  let out="",pos=start,left=bytes;
  while(left){need(pos>=bufferOffset&&pos<bufferOffset+buffer.length,"source span position");const n=Math.min(left,bufferOffset+buffer.length-pos);out+=buffer.slice(pos-bufferOffset,pos-bufferOffset+n);left-=n;pos+=n;if(left)await nextPart();}
  return out;
}
function uint64(x){if(typeof x==="number")return Number.isSafeInteger(x)&&x>=0&&!Object.is(x,-0);return x&&typeof x==="object"&&Object.keys(x).length===1&&typeof x.exact_integer==="string"&&/^(?:0|[1-9][0-9]*)$/.test(x.exact_integer)&&BigInt(x.exact_integer)<=18446744073709551615n;}
const rows=[],groups={},ranks={},ops={};let cursor=proof.prefix.length,previousSourceEnd=0,unsafe=0,elements=0,forward=0;
need(derived.slice(0,cursor)===proof.prefix,"explicit new wrapper prefix");
for(let i=0;i<597;i++){
  const r=proof.mapping[i];if(i){need(derived.slice(cursor,cursor+proof.separator.length)===proof.separator,"explicit new separator");cursor+=proof.separator.length;}
  need(r.index===i&&r.derived_character_offset===cursor&&r.derived_byte_offset===cursor&&r.source_byte_offset===r.source_character_offset&&r.source_byte_offset>=previousSourceEnd,"complete original and derived range order");
  const original=await span(r.source_byte_offset,r.bytes),selected=derived.slice(cursor,cursor+r.bytes);
  need(original===selected&&eq(U.identity(original),r.identity)&&r.identity.bytes===r.bytes,"entire original spec and derived spec byte equality");
  const parsed=J(selected),spec=parsed.value;
  need(Object.keys(spec).sort().join("|")==="dtype|gradient_seeds|index|logical_words|name|operations|origin|requires_grad|retain_each_nonleaf|retain_graph|root_layout|shape","all original fields retained");
  need(spec.index===i&&spec.dtype===4&&spec.requires_grad===true&&spec.retain_each_nonleaf===true&&spec.root_layout==="independent contiguous leaf","original F64 tracked semantics");
  need(Array.isArray(spec.shape)&&spec.shape.length<=4&&spec.shape.every(n=>Number.isSafeInteger(n)&&n>=0),"exact original shape");
  const count=spec.shape.reduce((a,b)=>a*b,1);
  need(Number.isSafeInteger(count)&&spec.logical_words.length===count&&spec.logical_words.every(uint64),"entire original input word population");
  need(eq(spec.retain_graph,[true,true,false])&&spec.gradient_seeds.length===3&&spec.gradient_seeds.every(a=>Array.isArray(a)&&a.length===count&&a.every(uint64)),"all three original exact seed word arrays");
  need(spec.operations.length>=1&&spec.operations.every(n=>[12,13,14,15].includes(n)),"original current unary obligations");
  need(parsed.stats.exact_unsafe_integer_tokens===r.unsafe_integer_tokens,"each original unsafe integer lexeme preserved");
  groups[spec.origin.group]=(groups[spec.origin.group]||0)+1;ranks[spec.shape.length]=(ranks[spec.shape.length]||0)+1;for(const op of spec.operations)ops[op]=(ops[op]||0)+1;
  unsafe+=parsed.stats.exact_unsafe_integer_tokens;elements+=count;forward+=spec.operations.length;
  rows.push({index:i,identity:r.identity,source_byte_offset:r.source_byte_offset,derived_byte_offset:cursor,unsafe_integer_tokens:r.unsafe_integer_tokens,input_elements:count,operations:spec.operations});
  cursor+=r.bytes;previousSourceEnd=r.source_byte_offset+r.bytes;
}
need(derived.slice(cursor)===proof.suffix&&cursor+proof.suffix.length===derived.length,"only complete explicit suffix and EOF");
derived=null;
while(partOrdinal<parts.length)await nextPart();
need(partAt===receipt.raw.bytes&&parts.length===26,"complete original reference pieces consumed without inflation");
buffer="";tail="";
const sort=o=>Object.fromEntries(Object.entries(o).sort(([a],[b])=>a.localeCompare(b)));
const census={cases:597,forward_calls:forward,backward_calls:1791,input_elements:elements,by_rank:sort(ranks),groups:sort(groups)};
need(eq(census,proof.census)&&unsafe===216851&&eq(sort(ops),proof.operation_edge_counts),"all original population and unsafe-token totals");
return {schema:"heptatorch.original597.bounded-spec-span-review.v1",status:"PASS_COMPLETE_ORIGINAL_SPECS_AND_DERIVED_INPUT_ONLY",scope:input.scope,checks,complete_reads:reads,rows,census,unsafe_integer_tokens:unsafe,complete_reference_storage_pieces:26,complete_derived_storage_pieces:9,maximum_reference_piece_bytes:maxPiece,original_reference:receipt.raw,derived_identity:storage.logical_identity,all_original_spec_bytes_equal:true,original_full_parser_and_whole_reference_hash_evidence:input.prior_reference_review,original_full_forward_inverse_evidence:input.proof,prior_g40_147_case_replay_status:"UNKNOWN",prior_scope_restarted:false,decoder_calls:0,original_job_log_calls:0,native_executed:false,Torch_executed:false,original_population_identity_recreated:false,reference_binary_observations_recovered:false,current_native_qualified:false};
}
