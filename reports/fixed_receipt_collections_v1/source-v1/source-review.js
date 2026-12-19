function reviewFixedReceiptCollectionHostSources(I,U){
 "use strict";
 const checks=[],need=(x,l)=>{if(!x)throw Error(l);checks.push({label:l,pass:true});},norm=x=>x&&typeof x==="object"?Array.isArray(x)?x.map(norm):Object.fromEntries(Object.keys(x).sort().map(k=>[k,norm(x[k])])):x,same=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b));
 for(const [key,row]of Object.entries(I.complete_sources))need(typeof row.raw==="string"&&same(U.identity(row.raw),{bytes:row.bytes,sha256:row.sha256}),"full immutable host source "+key);
 function dictFields(raw,needle){
  const at=raw.indexOf(needle);need(at>=0&&raw.indexOf(needle,at+needle.length)<0,"one exact full constructor "+needle);
  const start=at+needle.length;let quote=null,esc=false,depth=1,comment=false,field="",out=[];
  function consume(){const value=field.trim();if(value){const m=/^([A-Za-z_][A-Za-z0-9_]*)\s*=/.exec(value);need(!!m,"one explicit top-level Python keyword "+needle);out.push({name:m[1],value:value.slice(m[0].length).trim()});}field="";}
  for(let i=start;i<raw.length;i++){const c=raw[i];
   if(comment){if(c==="\n"){comment=false;field+=c;}continue;}
   if(quote){field+=c;if(esc)esc=false;else if(c==="\\")esc=true;else if(c===quote)quote=null;continue;}
   if(c==="'"||c==='"'){quote=c;field+=c;continue;}if(c==="#"){comment=true;continue;}
   if("([{".includes(c)){depth++;field+=c;continue;}
   if(")]}".includes(c)){depth--;if(depth===0){consume();need(c===")"&&new Set(out.map(x=>x.name)).size===out.length,"complete unique closed Python constructor");return out;}field+=c;continue;}
   if(c===","&&depth===1){consume();continue;}field+=c;
  }throw Error("unclosed source constructor");
 }
 const profileGen=new Function(I.complete_sources["profile-generator.js"].raw+"\nreturn deriveFixedReceiptHostProfile;")();
 const metadataFacts=[];
 for(const key of ["window2","bool0"]){
  const input=JSON.parse(I.complete_sources[key+"-profile-input.json"].raw),generated=profileGen(input,U),P=JSON.parse(I.complete_sources[key+"-profile.json"].raw),C=P.complete_relay_contract;
  need(generated.complete_profile===I.complete_sources[key+"-profile.json"].raw,"entire exact source profile regeneration "+key);
  need(same(generated.result,JSON.parse(I.complete_sources[key+"-profile-review.json"].raw)),"complete source profile review regeneration "+key);
  const raw=input.complete_sources["relay.py"].raw;
  const col=dictFields(raw,"collection=dict("),part=dictFields(raw,"index=dict(");
  const dynamicCollection=["complete_executing_source_lock","complete_executing_workflow","current_context","complete_transport_indexes","complete_combined_receipt_expanded_bytes"];
  const dynamicPartition=["current_context","complete_executing_source_lock","complete_executing_workflow","transport_partition","complete_receipt","complete_payloads","complete_payload_count","complete_receipt_expanded_bytes","payload_text_bytes_excluding_indexes"];
  need(same(col.map(x=>x.name).sort(),[...Object.keys(P.complete_collection_constant_fields),...dynamicCollection].sort()),"all exact final collection fields "+key);
  need(same(part.map(x=>x.name).sort(),[...Object.keys(P.complete_partition_constant_fields),...dynamicPartition].sort()),"all exact partition fields "+key);
  for(const [kind,rows,obj]of [["collection",col,P.complete_collection_constant_fields],["partition",part,P.complete_partition_constant_fields]]){
   for(const r of rows){
    if(!(r.name in obj))continue;let literal;
    if(r.value==="False")literal=false;else if(r.value==="True")literal=true;else if(r.value==="None")literal=null;else if(/^[0-9]+$/.test(r.value))literal=Number(r.value);else if(/^"(?:[^"\\]|\\.)*"$/.test(r.value))literal=JSON.parse(r.value);else continue;
    need(same(obj[r.name],literal),"exact source literal "+key+"/"+kind+"/"+r.name);
   }
  }
  const receipt=dictFields(raw,"receipt=dict("),special=key==="bool0"?["original_global_export_failure_preserved","original_window1_received"]:["original_receipt_failure_preserved"];
  need(same(receipt.map(x=>x.name).sort(),["window_index","artifact_id","job_id","whole_ZIP","original_download_physical_before","original_download_physical_after","complete_parts","complete_member_count","complete_expanded_bytes","complete_original_metadata","original_inventory_proof","original_member_physical_is_historical_only","qualification",...special].sort()),"complete original receipt full field set "+key);
  const planned=P.complete_partition_payload_plans,all=planned.flatMap(x=>x.payload_names);
  need(planned.length===2&&new Set(all).size===all.length&&all.length===P.complete_raw_ZIP_parts.length+P.complete_metadata_payload_order.length,"every payload exactly one partition "+key);
  need(P.complete_raw_ZIP_parts.length===(key==="bool0"?46:52)&&P.complete_expected_paths.length===(key==="bool0"?209:789),"all current fixed parts and members "+key);
  for(const p of planned)need(p.payload_names.length===p.raw_part_ordinals.length+(p.spec.index===0?P.complete_metadata_payload_order.length:0),"all metadata only first partition "+key+"/"+p.spec.index);
  need(C.limits.maximum_total_payload_text_bytes===33554432&&C.limits.maximum_combined_expanded_bytes===402653184&&C.limits.maximum_receipt_member_bytes===67108864&&C.limits.raw_zip_part_bytes===675000,"all original independent receipt limits "+key);
  need(P.ZIP_profile.limits.maximum_member_bytes===Math.max(67108864,...Object.values(C.fixed_receipt_member_exceptions).map(x=>x.bytes))&&Object.keys(C.fixed_receipt_member_exceptions).length===(key==="bool0"?1:2),"only bounded exact member exception ceiling "+key);
  for(const [name,p]of Object.entries(C.fixed_receipt_member_exceptions))need(same(p,P.complete_known_original_member_identities[name])&&same(C.fixed_receipt_member_exceptions_manifest,P.complete_original_body_contract.manifest),"manifest/path/full-identity exception "+key+"/"+name);
  metadataFacts.push({profile_id:key,full_profile:U.identity(I.complete_sources[key+"-profile.json"].raw),source_checks:generated.result.checks,whole_ZIP:P.whole_ZIP,raw_parts:P.complete_raw_ZIP_parts.length,metadata_payloads:P.complete_metadata_payload_order.length,expected_members:P.complete_expected_paths.length,complete_partition_payload_names:planned.map(x=>x.payload_names)});
 }
 for(const [name,entry]of [["collection-intake.js","createFixedReceiptCollectionIntake"],["official-custody.js","reviewFixedReceiptCollectionOfficialCustody"],["original-body-bindings.js","createFixedReceiptOriginalBodyBindings"],["ZIP-admission.js","createFixedReceiptCollectionZIPAdmission"],["receive.js","receiveFixedReceiptCollectionPackage"]]){
  const raw=I.complete_sources[name].raw;need(raw.startsWith((name==="receive.js"?"async function ":"function ")+entry+"("),"explicit complete host entry "+name);new Function("return ("+raw+");");need(true,"whole hosted JS syntax "+name);
 }
 const intake=I.complete_sources["collection-intake.js"].raw,zip=I.complete_sources["ZIP-admission.js"].raw,bind=I.complete_sources["original-body-bindings.js"].raw,wrapper=I.complete_sources["receive.js"].raw,official=I.complete_sources["official-custody.js"].raw;
 for(const text of ["collectionOrigin.bytes<=C.limits.maximum_index_bytes","amount<=C.limits.maximum_total_payload_text_bytes","t===1?collectionOrigin.bytes:0","same(I.complete_receipt,fullReceipt)","zip.set(decoded,part.start)","same(id(zip),W.zip)","Git.gitBlob(bytes)===blob","actual context cannot be null or predicted"])need(intake.includes(text),"concrete complete intake predicate "+text);
 for(const text of ["memberLimit(e.name,e.uncompressed_bytes,null)","memberLimit(r.name,bytes.length,r.expanded)","same(expected,known)","same(C.fixed_receipt_member_exceptions_manifest,P.complete_original_body_contract.manifest)","same(id(bytes),r.expanded)","same(id(zip),W.zip)","all_original_central_local_name_extra_comment_descriptor_and_final_bytes_equal:true"])need(zip.includes(text),"complete ZIP/member predicate "+text);
 need(zip.indexOf("memberLimit(e.name,e.uncompressed_bytes,null)")<zip.indexOf("reader.member("),"per-name exception check precedes every actual inflate");
 need(zip.includes('arrayPaths:[["complete_central_order"]]')&&bind.includes('arrayPaths:[["files"]]'),"two explicit lossless array-sink typed paths");
 need(zip.includes('offset_unit:"UTF16_characters_not_bytes"')&&bind.includes('offset_unit:"UTF16_characters_not_bytes"'),"sink offsets not misrepresented as byte coordinates");
 for(const text of ["same(result,C.complete_original_failure_result)","exact_original_root_encoded_characters:null","exact_original_total_encoded_characters:null","encodedFailure?\"FAIL\":\"UNKNOWN\"","original_historical_compressed_root_bytes_observed:false","original_Bool_window1_own_receipt_received:false","entire current Bool producer proof independently reconstructed","all18 complete originals outside first emitted window preserved"])need(bind.includes(text),"original failure and body boundary "+text);
 need(official.includes("same(job,W.complete_fixed_job)&&same(artifact,W.complete_fixed_artifact)")&&official.includes('job.conclusion==="failure"')&&official.includes('job.conclusion==="success"'),"full fixed success and failed original official jobs independently preserved");
 need(wrapper.indexOf("actual complete collection origin/context required")<wrapper.indexOf("await readBlobRawString"),"pending source guard before any immutable blob acquisition");
 need(wrapper.includes('status:"FAIL_FIXED_RECEIPT_COLLECTION_HOST_ADMISSION"')&&wrapper.includes("failed_stage:stage")&&wrapper.includes("complete_progress_events:progress"),"complete first actual failure and progress retained");
 need(!/\b(fetch|XMLHttpRequest|require)\s*\(/.test(intake+zip+bind+wrapper+official),"host code uses only explicit supplied immutable reader");
 need(!intake.includes("create_blob")&&!wrapper.includes("update_ref"),"host admission never mutates remote refs or starts a workflow");
 return{schema:"heptatorch.fixed-receipt-collection.complete-host-source-review.v1",status:"PASS_EXACT_TWO_HOST_PROFILES_SOURCE_ONLY",checks:checks.length,complete_checks:checks,complete_profile_metadata_facts:metadataFacts,actual_ZIP_received:false,archive_decoded:false,application_semantics_recomputed:false,old_codec_controls_repeated:false,Python_executed:false,native_executed:false,Torch_executed:false,refs_written:false,qualification:"HOLD_ACTUAL_COMPLETE_RECEIPT"};
}
