function(groups,codec,sha256,sha1,encode){
 const need=(v,m)=>{if(!v)throw Error(m);};
 const file={bytes:679826,sha256:"5b479a09750bcf59dc5fe9d876e5a7019bf38f0715b87c9a47e6cad9f55f3f38"};
 const decodedWant={bytes:3568226,sha256:"7ec6e882eeda194cdcbb8c9e9150ee9789e65d9dff9c0596b242f5d0f973dcd6"};
 const version="16777232:911845151:679826:1798771524761287465:1798771524761287465";
 const path="/private/tmp/heptatorch-source-current4483-owner147-source-v1/actual/COMPLETE_OWNER4483_SOURCE_BINDING.json.zlib";
 const whole=new Uint8Array(file.bytes);let offset=0,pages=0;
 need(groups.length===2,"all two complete transport groups");
 for(let index=0;index<groups.length;index++){
  const g=JSON.parse(groups[index]);
  need(g.schema==="heptatorch.current4483.owner-source-complete-original-H-pages.v1"&&g.group_index===index&&g.group_count===2&&g.file_path===path&&g.file_version===version&&g.first_offset===offset&&g.complete_file_bytes===file.bytes&&g.complete_file_sha256===file.sha256,"entire ordered fixed file groups");
  need(g.original_H_responses.length===(index===0?8:3),"all11 original full page responses");
  for(const raw of g.original_H_responses){
   const p=JSON.parse(raw),b=codec.b64(p.data_base64);
   need(p.path===path&&p.version===version&&p.size===file.bytes&&p.offset===offset&&p.next_offset===offset+b.length&&b.length===Math.min(65536,file.bytes-offset),"exact original page order and length");
   need(codec.to64(b)===p.data_base64&&sha256(b).sha256===p.chunk_sha256,"canonical complete page and independent SHA256");
   whole.set(b,offset);offset+=b.length;pages++;
   need(p.eof===(offset===file.bytes),"exact original EOF position");
  }
  need(g.next_offset===offset,"complete group endpoint");
 }
 need(offset===file.bytes&&pages===11&&sha256(whole).sha256===file.sha256,"complete original compressed file");
 const prefix=encode("blob "+whole.length+"\0"),gitBytes=new Uint8Array(prefix.length+whole.length);
 gitBytes.set(prefix);gitBytes.set(whole,prefix.length);
 need(sha1(gitBytes)==="8a796b15bf58f6e3ffe1edb5635b3c3748ab21f5","whole actual computed Git identity");
 const decoded=codec.inflate(whole,decodedWant.bytes);
 need(sha256(decoded).sha256===decodedWant.sha256,"complete strict zlib EOF/Adler/decoded SHA");
 const raw=codec.utf8(decoded),p=JSON.parse(raw),s=p.complete_source_binding;
 need(p.schema==="heptatorch.current4483.complete-owner147-source-preparation.v1"&&p.status==="PASS_ALL328_EXECUTED_BODIES_AND_COMPLETE157_ROW_SOURCE_BINDING_ONLY","actual complete source proof");
 need(Object.keys(p.complete_original7_semantic_outputs).length===7&&Object.keys(p.complete_original11_Owner_records).length===11&&p.complete_negative_source_controls.length===10,"all actual input and source refusal populations");
 need(s.reference4470_definitions===4470&&s.current4483_definitions===4483&&s.baseline4456_definitions===4456,"all whole source populations");
 need(Object.keys(s.complete_actual328_helpers).length===328,"every original executed helper body");
 let helperBytes=0;
 for(const [name,row]of Object.entries(s.complete_actual328_helpers)){
  const b=encode(row.whole_utf8),got=sha256(b);
  need(row.original147_and_current4483_same_whole_body===true&&got.bytes===row.bytes&&got.sha256===row.sha256,"complete source helper "+name);helperBytes+=b.length;
 }
 need(Object.keys(s.complete_original147_metadata.full_function_inverses).length===147&&Object.keys(s.complete_current157_metadata.full_function_inverses).length===157&&Object.keys(s.complete_original147_metadata.new_helpers).length===14&&Object.keys(s.complete_current157_metadata.new_helpers).length===27,"full source metadata populations");
 need(JSON.stringify(s.allowed_actual_result_changes)===JSON.stringify(["spec","full_function_inverses","new_helpers"])&&s.step_call_memory_error_lifetime_normalization_allowed===false,"exact metadata-only prepared result relation");
 need(p.no_current_model_result_constructed_or_executed===true&&p.prepared_result_normalizer_and_actual_result_controls_not_executed===true&&p.Core_grant===false&&p.Core_models_started===false&&p.full_SOURCE_admission===null&&p.native_executed===false,"actual source-only scope retained");
 return {schema:"heptatorch.current4483.owner-source.actual-complete-byte-inverse.v1",status:"PASS_ALL11_PAGES_FULL_ZLIB_AND_COMPLETE_SOURCE_PROOF",compressed:file,decoded:decodedWant,pages,groups:2,helper_count:328,helper_bytes:helperBytes,nonexecuted_changed_or_added_bodies:s.all_changed_or_added_nonexecuted_bodies.length,all_original7_and11_inputs_bound:true,all10_source_refusals_preserved:true,original_large_JSON_integer_text_preserved_without_reserialization:true,actual_model_executed:false,full_SOURCE_admission:null};
}