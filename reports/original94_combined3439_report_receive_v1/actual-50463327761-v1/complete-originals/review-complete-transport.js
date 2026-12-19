function reviewOriginal94CompleteTransport(inventoryRaw,received,population,inventoryTransport,producer,U){
 let checks=0;const need=(v,s)=>{if(!v)throw Error("Original94 complete transport: "+s);checks++;};
 const same=(a,b)=>a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256,eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const inv=JSON.parse(inventoryRaw),expectedInventory={bytes:193095,sha256:"5a3c86c4595229091db05ee097f1068afb8608be40274e96c7af0a2aa362ce2d"};
 need(same(U.identity(inventoryRaw),expectedInventory),"complete original export inventory");
 need(inv.file_count===117&&inv.files.length===117&&received.length===117,"all117 original files");
 need(Array.isArray(inv.selected_original_members)&&inv.selected_original_members.length===100&&inv.original_run===50443760887&&inv.original_job===155645922011&&inv.original_head==="c9eec592419bc9cce4ac41c91e16c5513159de6f","original producing tuple and complete selection array");
 const byOrdinal=new Map(received.map(r=>[r.ordinal,r]));
 need(byOrdinal.size===117&&new Set(received.map(r=>r.original_path)).size===117,"unique complete file population");
 let totalBytes=0,totalParts=0,totalChunks=0,totalEncoded=0,selectedBytes=0;
 const storedPaths=new Set(),members=new Set(),exceptions=[],selected=[];
 for(let n=0;n<117;n++){
  const f=inv.files[n],r=byOrdinal.get(n);need(f.ordinal===n&&r&&r.ordinal===n&&r.original_path===f.path,"complete original file position "+n);
  need(same(r.complete_original_identity,f.identity)&&r.complete_original_file_received&&r.whole_SHA256_verified,"whole original file digest "+n);
  need(eq(r.producer_original_physical,f.physical),"entire original producer physical identity "+n);
  need(f.byte_encoding==="raw"&&f.complete_original_bytes_preserved===true&&!r.original_bytes_changed&&!r.archived_code_executed&&!r.native_executed&&!r.Torch_executed,"unchanged byte receipt boundary "+n);
  need(r.part_count===f.part_count&&r.parts.length===f.parts.length&&r.parts.length===f.part_count,"all complete parts "+n);
  let cursor=0,enc=0,ch=0;
  for(let j=0;j<f.parts.length;j++){
   const p=f.parts[j],q=r.parts[j];need(p.index===j&&q.index===j&&p.start===cursor&&p.end===p.start+p.identity.bytes&&p.identity.bytes<=900000,"original part coverage "+n+"/"+j);
   need(q.start===p.start&&q.end===p.end&&q.original_member===p.member&&same(q.original_identity,p.identity),"original part identity "+n+"/"+j);
   need(!members.has(p.member)&&!storedPaths.has(q.stored.path),"unique producer member and published storage path");members.add(p.member);storedPaths.add(q.stored.path);
   need(q.storage_encoding==="strict-utf8"&&same(q.stored,p.identity)&&/^[0-9a-f]{40}$/.test(q.stored.blob),"entire original UTF8 part remote equality "+n+"/"+j);
   const t=q.transport;need(t.member===p.member&&t.role==="original94-complete-byte-part"&&same(t.complete_identity,p.identity)&&same(t.compressed_identity,p.compressed_identity),"full part raw/compressed identity "+n+"/"+j);
   need(t.chunks===p.chunk_count&&q.encoded_characters===p.encoded_characters&&p.encoded_characters===4*Math.ceil(p.compressed_identity.bytes/3),"full part encoded extent "+n+"/"+j);
   need(t.original_chunk_characters===16384&&t.producer_chunk_text_hash_and_roundtrip_fields_present&&t.complete_original_chunk_fields_verified&&t.complete_base64_and_deflate_extent_verified&&t.Adler32_verified&&t.whole_compressed_and_raw_SHA256_verified,"every original chunk and extent predicate "+n+"/"+j);
   cursor=p.end;enc+=p.encoded_characters;ch+=p.chunk_count;
  }
  need(cursor===f.identity.bytes&&enc===r.encoded_characters&&ch===r.chunks,"full original file EOF and counters "+n);
  totalBytes+=cursor;totalParts+=r.part_count;totalChunks+=ch;totalEncoded+=enc;
  if(f.path.startsWith("selected/")){selected.push(f.path.slice(9));selectedBytes+=cursor;if(cursor>inv.limits.maximum_original_member_bytes)exceptions.push({path:f.path.slice(9),...f.identity});}
 }
 need(totalBytes===85106343&&totalBytes===inv.complete_bytes&&totalParts===205&&totalChunks===527,"whole export census");
 need(selected.length===100&&eq(selected,inv.selected_original_members)&&selectedBytes===58186038&&selectedBytes<=inv.limits.maximum_selected_original_bytes&&selected.length<=inv.limits.maximum_selected_file_count,"all100 complete selected paths and original selection limits");
 need(eq(exceptions,[{path:"original94/a/native94/report.json",bytes:21778787,sha256:"783b1841680cf6a543dd483f8aaf826cff44b9593ee4601abdb827e1e34f350a"},{path:"original94/b/native94/report.json",bytes:21778787,sha256:"25dc0bbf34e0edf92f049c25acaf77a0628585feb23d994c207163a51ac044f4"}]),"only two manifest-bound whole member exceptions");
 need(same(inventoryTransport.complete_identity,expectedInventory)&&inventoryTransport.chunks===2&&inventoryTransport.complete_original_chunk_fields_verified&&inventoryTransport.whole_compressed_and_raw_SHA256_verified,"whole original inventory transport");
 const inventoryEncoded=4*Math.ceil(inventoryTransport.compressed_identity.bytes/3),encoded=totalEncoded+inventoryEncoded;
 need(encoded===6113564&&encoded===producer.complete_export.encoded_characters&&encoded<=inv.limits.maximum_encoded_characters,"unchanged whole16MiB encoded cap");
 need(totalBytes+expectedInventory.bytes<=inv.limits.maximum_total_export_bytes&&inv.limits.maximum_total_export_bytes===100663296,"unchanged whole96MiB export cap");
 need(byOrdinal.get(4).complete_original_identity.bytes<=inv.limits.maximum_complete_TAR_proof_bytes&&byOrdinal.get(2).complete_original_identity.bytes<=inv.limits.maximum_manifest_bytes,"entire TAR proof and archive manifest caps");
 need(population.declared_streams===206&&population.received_streams===206&&population.whole_record_count===531&&population.chunk_records===529&&population.all_members_present&&population.no_undeclared_binary_record,"all original log records admitted without hidden binary records");
 need(population.original_complete_log.bytes<=inv.limits.maximum_complete_log_bytes,"unchanged whole log bound");
 need(producer.status==="PASS_COMPLETE_ORIGINAL94_REPORT_BYTES_ONLY"&&producer.complete_export.complete_files===117&&producer.complete_export.complete_parts===205&&producer.complete_export.complete_original_selected_files===100&&same(producer.complete_export.inventory,expectedInventory),"whole producer result binding");
 need(producer.original_qualification_recomputed===false&&producer.actual_native_ELF_bytes_exported===false&&producer.all_original_Owner_payloads_exported===false,"original producer qualification and payload scope retained");
 return {schema:"heptatorch.original94.complete-original-reports.root-transport-review.v1",status:"PASS_ALL117_COMPLETE_ORIGINAL_REPORT_FILES_RECEIVED",checks,
 original_application:{run:50443760887,job:155645922011,head:"c9eec592419bc9cce4ac41c91e16c5513159de6f",artifact:17294009674},
 receiving_workflow:{run:50463327761,job:155707668454,head:"e9fb76c4fdf2c5a401c9dfd4553f4a9684cc350d"},
 complete_export_inventory:expectedInventory,complete_original_files:117,complete_original_bytes:totalBytes,complete_parts:totalParts,complete_encoded_characters:encoded,
 original_selected_files:selected.length,original_selected_bytes:selectedBytes,all_files_whole_SHA256_verified:true,all_parts_whole_remote_byte_equal:true,
 exact_two_original_member_exceptions:exceptions,original_limits:inv.limits,all_original_limits_satisfied_under_explicit_two_member_profile:true,
 entire_original_reports_received:true,full_ZIP_or_TAR_received_here:false,raw_ELF_images_received_here:false,all_original_Owner_payloads_received_here:false,
 original_numerical_qualification_recomputed_here:false,original_reported_bounded_qualification:producer.original_reported_bounded_qualification,
 original_failures_reclassified:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}