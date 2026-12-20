function createTensor3908IndependentMemberStorage(U,UTF8,git,parseJSON,C){
"use strict";
const PART="heptatorch.public.tensor3908.independent-saved188-part.v1",INTENT="heptatorch.public.tensor3908.independent-saved188-intent.v1",INDEX="heptatorch.public.tensor3908.independent-saved188-index.v1",CHECKPOINT="heptatorch.public.tensor3908.independent-saved188-root-checkpoint.v1";
const bounds=Object.freeze({raw_part_bytes:675000,canonical_base64_bytes:900000,container_bytes:1048576,member_bytes:16777216,total_expanded_bytes:67108864,maximum_parts_per_member:25});
function need(v,s){if(!v)throw Error("Tensor3908 independent storage: "+s);}
function eq(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const aa=Object.keys(a).sort(),bb=Object.keys(b).sort();return aa.length===bb.length&&aa.every((k,i)=>k===bb[i]&&eq(a[k],b[k]));}
function pin(p){need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),"entire immutable identity");return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function id(p){return{bytes:p.bytes,sha256:p.sha256};}
function render(v){return JSON.stringify(v,null,2)+"\n";}
function frozen(v){if(v&&typeof v==="object"&&!Object.isFrozen(v)){for(const x of Object.values(v))frozen(x);Object.freeze(v);}return v;}
function output(value){const raw=render(value),identity={blob_sha:git(raw),...U.identity(raw)};need(identity.bytes<=bounds.container_bytes,"new container/index/intent fits1MiB");return{value:frozen(value),raw,pin:identity};}
function parse(raw,p,label){need(typeof raw==="string"&&eq(U.identity(raw),id(p))&&git(raw)===p.blob_sha,"entire original stored text "+label);const r=parseJSON(raw);need(r.stats.complete_parse&&r.stats.duplicate_keys_rejected&&r.stats.all_unsafe_numeric_lexemes_preserved,"lossless entire stored JSON "+label);return r.value;}
function provenance(p){
 need(p&&p.schema==="heptatorch.public.tensor3908.independent-saved188-provenance.v1"&&/^[A-Za-z0-9][A-Za-z0-9._-]{0,95}$/.test(p.scope_id)&&/^[A-Za-z0-9][A-Za-z0-9._-]{0,95}$/.test(p.batch_id)&&Number.isSafeInteger(p.member_ordinal)&&p.member_ordinal>=0&&p.member_ordinal<188,"one explicit new independent member provenance");
 for(const k of ["root_GO","batch_START","source_manifest","complete_original_plan"])pin(p[k]);
 need(p.root_GO.blob_sha!=="c709d0dffb372a22ba652c872351d84f1536a9cd"&&p.batch_START.blob_sha!=="f08393a825a495ce276544060e19c25d00df2e0b","old GO/START cannot authorize new reception");
 need(p.original_execution_id==="tensor3908-saved188-root-once-01"&&p.original_execution_status==="UNKNOWN"&&p.original_scope_reclassified===false&&p.independent_saved_ZIP_read===true&&p.old_guard_reused===false&&p.nested_archives_decoded===false&&p.archived_code_executed===false,"explicit original UNKNOWN and new independent scope");
 need(p.original_ZIP.bytes===4757234&&p.original_ZIP.sha256==="4ccce90ed48f5520421e80c3e20c99c03337863e3950ee0b83f2c7151f3d2fe7","one unchanged saved ZIP");
 if(p.member_ordinal===0)need(p.prior_checkpoint===null&&p.prior_publication===null,"new independent scope starts at member zero");
 else{pin(p.prior_checkpoint);need(/^[0-9a-f]{40}$/.test(p.prior_publication),"previous Root-published checkpoint required");}
 return p;
}
function member(m,p){provenance(p);need(m&&m.ordinal===p.member_ordinal&&typeof m.name==="string"&&m.name.length>0&&m.expected_identity&&Number.isSafeInteger(m.expected_identity.bytes)&&m.expected_identity.bytes>=0&&m.expected_identity.bytes<=bounds.member_bytes&&/^[0-9a-f]{64}$/.test(m.expected_identity.sha256),"exact bounded member metadata");need(m.storage_parts.length===Math.max(1,Math.ceil(m.expected_identity.bytes/675000))&&m.storage_parts.length<=25,"all original intervals including empty");return m;}
function makePart(p,m,interval,bytes){
 member(m,p);need(bytes instanceof Uint8Array&&Number.isSafeInteger(interval.index)&&interval.index>=0&&interval.index<m.storage_parts.length&&eq(interval,m.storage_parts[interval.index]),"one complete original part interval");
 need(interval.start===interval.index*675000&&interval.end===Math.min(interval.start+675000,m.expected_identity.bytes)&&bytes.length===interval.end-interval.start&&bytes.length<=675000,"original interval, size and EOF unchanged");
 const rawIdentity=U.identity(bytes);if(interval.raw_identity!==null)need(eq(rawIdentity,interval.raw_identity),"original inventory part identity unchanged");
 const encoded=C.encodeBase64(bytes);need(encoded.length===4*Math.ceil(bytes.length/3)&&encoded.length===interval.canonical_base64_bytes&&encoded.length<=900000&&eq(U.identity(C.decodeBase64(encoded)),rawIdentity),"canonical original Base64 preserves every byte");
 const value={schema:PART,status:"NEW_INDEPENDENT_ORIGINAL_BYTES_CONTAINER",independent_provenance:p,original_member:{ordinal:m.ordinal,name:m.name,name_hex:m.name_hex,complete_identity:m.expected_identity},complete_original_interval:interval,complete_raw_identity:rawIdentity,canonical_base64_identity:U.identity(encoded),canonical_base64:encoded,canonical_base64_stored_verbatim:true,old_raw_blob_or_old_member_receipt_created:false,nested_archive_decoded:false,native_or_Torch_executed:false,public_tensor_qualified:false};
 return output(value);
}
function inspectPart(raw,expected,p,m,interval){
 const v=parse(raw,expected,"new part container");need(v.schema===PART&&eq(v.independent_provenance,p)&&typeof v.canonical_base64==="string","new provenance, schema and untouched canonical text");const bytes=C.decodeBase64(v.canonical_base64,v.complete_raw_identity),rebuilt=makePart(p,m,interval,bytes);need(rebuilt.raw===raw&&eq(rebuilt.pin,pin(expected)),"all original fields and exact entire container representation");return{bytes,complete_container:pin(expected),complete_raw_identity:v.complete_raw_identity,canonical_base64_identity:v.canonical_base64_identity,index:interval.index,start:interval.start,end:interval.end};
}
function makeIntent(p,m,originalReceipt,parts,readJournal){
 member(m,p);need(originalReceipt&&originalReceipt.ordinal===m.ordinal&&originalReceipt.name===m.name&&eq(originalReceipt.expanded,m.expected_identity)&&parts.length===m.storage_parts.length,"complete newly observed member receipt and every container");
 const q=m.complete_producer_ZIP_metadata;
 need(originalReceipt.compressed.bytes===q.compressed&&/^[0-9a-f]{64}$/.test(originalReceipt.compressed.sha256)&&originalReceipt.crc32===q.crc32&&originalReceipt.whole_raw_DEFLATE_consumed_bytes===q.compressed&&Number.isSafeInteger(originalReceipt.whole_raw_DEFLATE_consumed_bits)&&Math.ceil(originalReceipt.whole_raw_DEFLATE_consumed_bits/8)===q.compressed,"original compressed identity and full deflate/CRC boundary");
 const rows=parts.map((r,i)=>{need(r.value.schema===PART&&eq(r.value.independent_provenance,p)&&eq(r.value.complete_original_interval,m.storage_parts[i])&&eq(r.pin,{blob_sha:git(r.raw),...U.identity(r.raw)}),"whole prepared part "+i);return{index:i,complete_original_interval:m.storage_parts[i],container:pin(r.pin),raw_identity:r.value.complete_raw_identity,canonical_base64_identity:r.value.canonical_base64_identity};});
 return output({schema:INTENT,status:"PREPARED_ONE_MEMBER_PUBLICATION_NOT_COMPLETE",independent_provenance:p,complete_original_member:m,complete_newly_observed_ZIP_receipt:originalReceipt,complete_part_containers:rows,complete_read_journal:readJournal,container_count:rows.length,complete_original_member_bytes:m.expected_identity.bytes,all_container_publications_complete:false,all_member_receipts_complete:false,old_execution_status:"UNKNOWN",original_failure_reclassified:false,public_tensor_qualified:false});
}
function inspectIntent(raw,expected,p,m){
 const v=parse(raw,expected,"Root-published intent");member(m,p);
 need(v.schema===INTENT&&v.status==="PREPARED_ONE_MEMBER_PUBLICATION_NOT_COMPLETE"&&eq(v.independent_provenance,p)&&eq(v.complete_original_member,m)&&v.container_count===m.storage_parts.length&&v.complete_part_containers.length===m.storage_parts.length&&v.all_container_publications_complete===false&&v.old_execution_status==="UNKNOWN"&&v.original_failure_reclassified===false&&v.public_tensor_qualified===false,"entire prepared intent and original scope");
 let at=0;v.complete_part_containers.forEach((r,i)=>{pin(r.container);need(r.index===i&&eq(r.complete_original_interval,m.storage_parts[i])&&r.complete_original_interval.start===at&&r.raw_identity.bytes===r.complete_original_interval.end-at&&r.canonical_base64_identity.bytes===m.storage_parts[i].canonical_base64_bytes,"every intent part identity and interval");at=r.complete_original_interval.end;});
 need(at===m.expected_identity.bytes&&render(v)===raw,"intent whole member EOF and exact representation");return v;
}
function makeIndex(p,intentPin,intent,m,publicationStart,verified,wholeIdentity,crc32){
 member(m,p);pin(intentPin);pin(publicationStart);need(intent.schema===INTENT&&eq(intent.independent_provenance,p)&&eq(intent.complete_original_member,m),"original intent bound");
 need(verified.length===m.storage_parts.length&&eq(wholeIdentity,m.expected_identity)&&crc32===m.complete_producer_ZIP_metadata.crc32,"all newly readback raw bytes, full member SHA and CRC");
 let offset=0;verified.forEach((v,i)=>{const r=intent.complete_part_containers[i];need(v.index===i&&v.start===offset&&v.end===m.storage_parts[i].end&&eq(v.complete_container,r.container)&&eq(v.complete_raw_identity,r.raw_identity)&&eq(v.canonical_base64_identity,r.canonical_base64_identity)&&v.complete_container_remote_readback===true,"complete actual new container readback "+i);offset=v.end;});
 need(offset===m.expected_identity.bytes,"member readback through complete original EOF");
 return output({schema:INDEX,status:"PASS_NEW_INDEPENDENT_MEMBER_BYTES_ONLY",independent_provenance:p,complete_durable_intent:intentPin,publication_START:publicationStart,complete_original_member:m,complete_newly_observed_ZIP_receipt:intent.complete_newly_observed_ZIP_receipt,complete_verified_container_readbacks:verified,complete_readback_identity:wholeIdentity,complete_readback_crc32:crc32,all_original_member_bytes_and_EOF_verified:true,all_new_container_texts_read_back:true,old_raw_blob_or_old_member_receipt_created:false,original_execution_status:"UNKNOWN",nested_archives_decoded:false,archived_code_executed:false,native_or_Torch_executed:false,public_tensor_qualified:false});
}
function makeCheckpoint(indexRaw,indexPin,publicationReceipt,previous,completePlan){
 const index=parse(indexRaw,indexPin,"new index");need(index.schema===INDEX&&index.status==="PASS_NEW_INDEPENDENT_MEMBER_BYTES_ONLY"&&publicationReceipt.complete_remote_readback_verified===true&&eq(pin(publicationReceipt),pin(indexPin)),"Root has the entire published and readback-verified new index");
 const p=index.independent_provenance,m=completePlan.complete_original_members[p.member_ordinal];member(m,p);need(eq(index.complete_original_member,m),"fixed complete original plan member");
 if(p.member_ordinal===0)need(previous===null,"first new Root checkpoint");
 else need(previous&&previous.member_ordinal===p.member_ordinal-1&&previous.scope_id===p.scope_id&&eq(previous.root_GO,p.root_GO)&&eq(previous.complete_original_plan,p.complete_original_plan)&&eq(previous.checkpoint_identity,p.prior_checkpoint),"immediately preceding real Root checkpoint");
 return output({schema:CHECKPOINT,status:"PASS_NEW_INDEPENDENT_BATCH_ROOT_CHECKPOINT",scope_id:p.scope_id,member_ordinal:p.member_ordinal,root_GO:p.root_GO,complete_original_plan:p.complete_original_plan,source_manifest:p.source_manifest,batch_START:p.batch_START,publication_START:index.publication_START,complete_durable_intent:index.complete_durable_intent,complete_member_index:pin(indexPin),prior_checkpoint:p.prior_checkpoint,prior_publication:p.prior_publication,cumulative_members:p.member_ordinal+1,cumulative_expanded_bytes:completePlan.complete_original_members.slice(0,p.member_ordinal+1).reduce((n,r)=>n+r.expected_identity.bytes,0),original_execution_status:"UNKNOWN",old_guard_reused:false,all_new_batch_outputs_durably_published:true,public_tensor_qualified:false});
}
return Object.freeze({bounds,schemas:{PART,INTENT,INDEX,CHECKPOINT},pin,id,eq,render,parse,output,provenance,makePart,inspectPart,makeIntent,inspectIntent,makeIndex,makeCheckpoint});
}
