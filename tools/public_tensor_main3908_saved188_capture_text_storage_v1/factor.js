function createTensor3908CaptureTextStorage(U,UTF8,Git,J,fixedProfile){
"use strict";
const profile=J(JSON.stringify(fixedProfile)).value;
const need=(v,s)=>{if(!v)throw Error("Tensor3908 capture text storage: "+s);};
const id=text=>({blob_sha:Git.gitBlob(UTF8.encode(text)),...U.identity(text)});
const same=(a,b)=>!!a&&!!b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
const bare=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
need(profile.schema==="heptatorch.public.tensor3908.capture-text-storage-profile.v1"&&profile.complete_existing_text_sources.length===8,"eight declared existing sources");
const limits=profile.limits;
need(limits.maximum_literal_text_bytes===65536&&limits.maximum_container_UTF8_bytes===675000&&limits.maximum_capture_text_bytes===268435456&&limits.maximum_segments===8192&&limits.maximum_borrowed_occurrences===4096,"fixed evidence-storage bounds");
const expected=profile.complete_existing_text_sources.map((row,i)=>{need(row.ordinal===i&&row.source_kind==="entire-saved-canonical-Base64-text"&&Number.isSafeInteger(row.complete_existing_raw_text.bytes)&&row.complete_existing_raw_text.bytes>0&&row.complete_existing_raw_text.bytes<=900000,"complete bounded existing text "+i);return row;});
function asciiBase64(text){
 if(text.length===0||text.length%4!==0)return false;
 let end=text.length;if(text[end-1]==="=")end--;if(text[end-1]==="=")end--;
 if(text.length-end>2)return false;
 for(let i=0;i<end;i++){const c=text.charCodeAt(i);if(!((c>=65&&c<=90)||(c>=97&&c<=122)||(c>=48&&c<=57)||c===43||c===47))return false;}
 return end%4!==(text.length-end===0?1:0);
}
function sourceTexts(values){
 need(Array.isArray(values)&&values.length===8,"all eight already-read text arguments");
 const map=new Map();
 for(const row of values){
  need(Number.isSafeInteger(row.ordinal)&&row.ordinal>=0&&row.ordinal<8&&!map.has(row.ordinal)&&typeof row.complete_raw==="string","one complete source text");
  const p=expected[row.ordinal].complete_existing_raw_text,text=row.complete_raw;
  need(same(id(text),p)&&same(row.complete_pin,p),"positive whole existing text identity "+row.ordinal);
  need(text.length===p.bytes&&asciiBase64(text),"unaltered ASCII Base64 text without decoding");
  map.set(row.ordinal,text);
 }return map;
}
function scope(spec){
 need(spec&&typeof spec.storage_scope_id==="string"&&/^[A-Za-z0-9][A-Za-z0-9_.-]{0,119}-capturetext-v1$/.test(spec.storage_scope_id),"new evidence storage scope");
 need(typeof spec.capture_label==="string"&&/^member-[0-9]{4}\/phase-[AB]$/.test(spec.capture_label),"member and phase label");
 need(typeof spec.original_capture_raw==="string"&&spec.original_capture_raw.length>0,"entire original capture text");
 const whole=id(spec.original_capture_raw);
 need(same(whole,spec.complete_original_capture)&&whole.bytes<=limits.maximum_capture_text_bytes,"whole positive capture identity and bound");return whole;
}
function literalEnd(text,start,limit){
 let at=start,bytes=0;while(at<limit){const cp=text.codePointAt(at),width=cp>65535?2:1,n=cp<128?1:cp<2048?2:cp<65536?3:4;if(bytes+n>65536)break;bytes+=n;at+=width;}need(at>start,"positive complete UTF8 interval");return at;
}
function container(spec,whole,s,text){
 const value={schema:profile.new_container_schema,storage_scope_id:spec.storage_scope_id,capture_label:spec.capture_label,complete_original_capture:whole,segment_ordinal:s.ordinal,character_start:s.character_start,character_end_exclusive:s.character_end_exclusive,byte_start:s.byte_start,byte_end_exclusive:s.byte_end_exclusive,complete_literal_identity:s.complete_text_identity,complete_literal_text:text,original_capture_transformed:false,original_runtime_modified:false,old_bare_blob_created:false};
 const raw=JSON.stringify(value)+"\n",pin=id(raw);need(pin.bytes<=675000,"entire new scoped container cap");
 return{path:profile.new_path_prefix+"/"+spec.storage_scope_id+"/"+spec.capture_label+"/literal-"+String(s.ordinal).padStart(5,"0")+".json",pin,complete_raw:raw};
}
function factor(spec,alreadyRead){
 const whole=scope(spec),original=spec.original_capture_raw,sources=sourceTexts(alreadyRead),segments=[],literals=[],counts=Array(8).fill(0);
 let at=0,bytes=0,borrowed=0;
 function literal(end){
  while(at<end){
   const next=literalEnd(original,at,end),text=original.slice(at,next),identity=id(text);
   const s={ordinal:segments.length,kind:"new-scoped-literal-container",character_start:at,character_end_exclusive:next,byte_start:bytes,byte_end_exclusive:bytes+identity.bytes,complete_text_identity:identity,complete_container:null,path:null};
   const c=container(spec,whole,s,text);s.complete_container=c.pin;s.path=c.path;
   literals.push({ordinal:s.ordinal,complete_container:c.pin,path:c.path});segments.push(s);at=next;bytes+=identity.bytes;need(segments.length<=8192,"bounded complete segment table");
  }
 }
 while(at<original.length){
  let best=null;
  for(let i=0;i<8;i++){const text=sources.get(i),offset=original.indexOf(text,at);if(offset<0)continue;if(!best||offset<best.offset||(offset===best.offset&&(text.length>best.text.length||(text.length===best.text.length&&i<best.i))))best={offset,text,i};}
  if(!best){literal(original.length);break;}
  if(best.offset>at)literal(best.offset);
  const p=bare(expected[best.i].complete_existing_raw_text);
  segments.push({ordinal:segments.length,kind:"borrowed-entire-existing-text",character_start:at,character_end_exclusive:at+best.text.length,byte_start:bytes,byte_end_exclusive:bytes+p.bytes,complete_text_identity:p,source_ordinal:best.i,complete_existing_source:p,source_character_start:0,source_character_end_exclusive:best.text.length});
  counts[best.i]++;borrowed++;at+=best.text.length;bytes+=p.bytes;need(segments.length<=8192&&borrowed<=4096,"bounded borrowed occurrences");
 }
 need(at===original.length&&bytes===whole.bytes&&segments.length>0,"complete character/UTF8 interval and EOF coverage");
 const manifest={schema:"heptatorch.public.tensor3908.capture-text-factorization.v1",status:"COMPLETE_POSITIVE_TEXT_FACTORIZATION_NOT_PERSISTED",storage_scope_id:spec.storage_scope_id,capture_label:spec.capture_label,complete_original_capture:whole,complete_original_character_count:original.length,complete_runtime_capture_source:profile.unchanged_runtime_capture,complete_saved_ZIP_join:profile.complete_saved_ZIP_join,complete_existing_text_sources:expected,complete_segments:segments,complete_new_literal_containers:literals,borrowed_occurrences:borrowed,borrowed_occurrences_by_source:counts,borrowed_text_bytes:segments.filter(r=>r.kind==="borrowed-entire-existing-text").reduce((n,r)=>n+r.complete_text_identity.bytes,0),new_literal_text_bytes:segments.filter(r=>r.kind==="new-scoped-literal-container").reduce((n,r)=>n+r.complete_text_identity.bytes,0),complete_original_capture_was_parsed_or_normalized:false,all_original_tool_returns_throws_and_lexemes_preserved:true,old_bare_blob_created:false,original_runtime_modified:false,original_capture_modified:false,actual_payload_decodes:0,actual_member_invocations:0,Git_CREATES:0,refs_written:false,persisted:false};
 const manifestRaw=JSON.stringify(manifest)+"\n",manifestPin=id(manifestRaw);
 function newContainer(ordinal){
  need(Number.isSafeInteger(ordinal)&&ordinal>=0&&ordinal<segments.length,"exact segment ordinal");const s=segments[ordinal];
  need(s.kind==="new-scoped-literal-container","only new scoped containers are write candidates");
  const c=container(spec,whole,s,original.slice(s.character_start,s.character_end_exclusive));
  need(same(c.pin,s.complete_container)&&c.path===s.path,"regenerated complete container identity");return c;
 }
 const rebuilt=segments.map(s=>s.kind==="borrowed-entire-existing-text"?sources.get(s.source_ordinal):original.slice(s.character_start,s.character_end_exclusive)).join("");
 need(rebuilt===original&&same(id(rebuilt),whole),"entire exact original capture reconstructed before storage");
 return Object.freeze({manifestRaw,manifestPin,newContainer,manifest:()=>J(manifestRaw).value,verification:{status:"PASS_COMPLETE_CACHED_TEXT_RECONSTRUCTION_ONLY",complete_original_capture:whole,complete_segments:segments.length,actual_member_invocations:0,Git_CREATES:0}});
}
async function reconstruct(manifestRaw,manifestPin,readWholeText){
 need(typeof manifestRaw==="string"&&same(id(manifestRaw),manifestPin)&&typeof readWholeText==="function","whole factorization manifest identity and text callback");
 const parsed=J(manifestRaw);need(parsed.stats.complete_parse&&parsed.stats.duplicate_keys_rejected&&parsed.stats.all_unsafe_numeric_lexemes_preserved,"complete lossless storage manifest");const m=parsed.value;
 need(m.schema==="heptatorch.public.tensor3908.capture-text-factorization.v1"&&m.status==="COMPLETE_POSITIVE_TEXT_FACTORIZATION_NOT_PERSISTED"&&m.complete_segments.length>0&&m.complete_segments.length<=8192&&m.complete_original_capture.bytes<=268435456,"complete bounded storage manifest");
 need(/^[A-Za-z0-9][A-Za-z0-9_.-]{0,119}-capturetext-v1$/.test(m.storage_scope_id)&&/^member-[0-9]{4}\/phase-[AB]$/.test(m.capture_label),"new scope and exact member phase");
 need(JSON.stringify(m.complete_existing_text_sources)===JSON.stringify(expected)&&JSON.stringify(m.complete_runtime_capture_source)===JSON.stringify(profile.unchanged_runtime_capture)&&JSON.stringify(m.complete_saved_ZIP_join)===JSON.stringify(profile.complete_saved_ZIP_join),"complete unchanged source bindings");
 for(const k of ["original_runtime_modified","original_capture_modified","old_bare_blob_created","complete_original_capture_was_parsed_or_normalized","persisted","refs_written"])need(m[k]===false,"preserved scope "+k);
 for(const k of ["actual_payload_decodes","actual_member_invocations","Git_CREATES"])need(m[k]===0,"zero execution scope "+k);
 need(m.all_original_tool_returns_throws_and_lexemes_preserved===true,"whole capture retention flag");
 const chunks=[],cache=new Map(),reads=[],literalRows=[],counts=Array(8).fill(0);
 let chars=0,bytes=0,borrowed=0,borrowedBytes=0,literalBytes=0;
 async function get(p,role,cap){
  need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&p.bytes<=cap,"bounded immutable requested text pin "+role);
  const text=await readWholeText(p,role);need(typeof text==="string"&&same(id(text),p),"whole immutable text readback "+role);reads.push({role,pin:bare(p)});return text;
 }
 for(let i=0;i<m.complete_segments.length;i++){
  const s=m.complete_segments[i];
  need(s.ordinal===i&&s.character_start===chars&&s.byte_start===bytes&&Number.isSafeInteger(s.character_end_exclusive)&&Number.isSafeInteger(s.byte_end_exclusive)&&s.character_end_exclusive>s.character_start&&s.byte_end_exclusive>s.byte_start,"every contiguous positive interval "+i);
  let text;
  if(s.kind==="borrowed-entire-existing-text"){
   const e=expected[s.source_ordinal];need(e&&same(s.complete_existing_source,e.complete_existing_raw_text)&&same(s.complete_text_identity,e.complete_existing_raw_text)&&s.source_character_start===0&&s.source_character_end_exclusive===e.complete_existing_raw_text.bytes,"entire declared existing source only "+i);
   if(!cache.has(s.source_ordinal))cache.set(s.source_ordinal,await get(s.complete_existing_source,"existing-source/"+s.source_ordinal,900000));
   text=cache.get(s.source_ordinal);borrowed++;counts[s.source_ordinal]++;borrowedBytes+=s.complete_text_identity.bytes;
  }else{
   need(s.kind==="new-scoped-literal-container"&&s.complete_text_identity.bytes<=65536&&s.complete_container.bytes<=675000,"bounded new literal role "+i);
   const containerRaw=await get(s.complete_container,"new-literal/"+i,675000),p=J(containerRaw);need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected,"complete scoped container JSON "+i);const c=p.value;
   need(c.schema===profile.new_container_schema&&c.storage_scope_id===m.storage_scope_id&&c.capture_label===m.capture_label&&same(c.complete_original_capture,m.complete_original_capture)&&c.segment_ordinal===i&&c.character_start===s.character_start&&c.character_end_exclusive===s.character_end_exclusive&&c.byte_start===s.byte_start&&c.byte_end_exclusive===s.byte_end_exclusive&&same(c.complete_literal_identity,s.complete_text_identity)&&typeof c.complete_literal_text==="string"&&c.original_capture_transformed===false&&c.original_runtime_modified===false&&c.old_bare_blob_created===false,"whole scope/interval/identity of new literal "+i);
   text=c.complete_literal_text;const wanted=container({storage_scope_id:m.storage_scope_id,capture_label:m.capture_label},m.complete_original_capture,s,text);
   need(wanted.complete_raw===containerRaw&&wanted.path===s.path&&same(wanted.pin,s.complete_container),"exact complete literal container serialization "+i);
   literalRows.push({ordinal:i,complete_container:s.complete_container,path:s.path});literalBytes+=s.complete_text_identity.bytes;
  }
  need(text.length===s.character_end_exclusive-s.character_start&&same(id(text),s.complete_text_identity)&&U.identity(text).bytes===s.byte_end_exclusive-s.byte_start,"complete segment text and UTF8/Git/SHA "+i);
  chunks.push(text);chars=s.character_end_exclusive;bytes=s.byte_end_exclusive;
 }
 need(chars===m.complete_original_character_count&&bytes===m.complete_original_capture.bytes&&borrowed===m.borrowed_occurrences&&borrowed<=4096&&borrowedBytes===m.borrowed_text_bytes&&literalBytes===m.new_literal_text_bytes&&borrowedBytes+literalBytes===bytes&&JSON.stringify(counts)===JSON.stringify(m.borrowed_occurrences_by_source)&&JSON.stringify(literalRows)===JSON.stringify(m.complete_new_literal_containers),"all segment counts, exact text totals and EOF");
 const original=chunks.join("");need(original.length===chars&&same(id(original),m.complete_original_capture),"complete exact original capture reconstruction");
 return{schema:"heptatorch.public.tensor3908.capture-text-reconstruction.v1",status:"PASS_COMPLETE_ORIGINAL_CAPTURE_TEXT_ONLY",complete_original_capture:m.complete_original_capture,complete_original_capture_raw:original,complete_manifest:bare(manifestPin),complete_verified_text_reads:reads,complete_segments:m.complete_segments.length,canonical_texts_reused:cache.size,canonical_payload_decodes:0,actual_member_invocations:0,Git_CREATES:0,original_runtime_modified:false,original_capture_modified:false,native_or_application_qualified:false};
}
return Object.freeze({factor,reconstruct});
}
