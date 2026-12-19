function deriveSaved6ReceiptZIPProfiles(writer,selectionRaw,U) {
 const c=JSON.parse(writer.complete_contract),selection=JSON.parse(selectionRaw);
 const need=(v,s)=>{if(!v)throw Error(s);};
 const pin=(s,p)=>{const v=U.identity(s);need(v.bytes===p.bytes&&v.sha256===p.sha256,"whole original input identity");};
 pin(selectionRaw,c.fixed_actual_selection);
 need(selection.chosen_file_count===4861&&selection.chosen_files.length===4861&&selection.chosen_total_bytes===247561021,"complete fixed original selection population");
 need(writer.receipt_run===50466134902&&writer.receipt_attempt===1&&writer.source_publication==="db4ea7d0f3695ec7448681a309d3b50885901c42","fixed receipt run/source/attempt");
 const original=['source-admission/report.json','source-admission/controls.json','complete-original-manifest.json','original-archive-readback.json','original-checksums.json','complete-ZIP-readback.json','complete-XZ-readback.json','complete-TAR-readback.json','complete-original-source-binding.json','complete-selected-file-readback.json','complete-selection-diagnostic.json','complete-window-selection.json','complete-official-custody.json'];
 const driver=writer.complete_driver;
 for(const name of original)need(driver.includes('"'+name+'"'),"complete original metadata path "+name);
 for(const phase of ["before","after"])for(const name of ["run","jobs","artifacts","artifact"])original.push("official/"+phase+"/"+name+".json");
 need(driver.includes('paths+=["official/"+phase+"/"+name+".json" for phase in ("before","after")')&&driver.includes('for name in ("run","jobs","artifacts","artifact")]'),"complete original eight official paths");
 need(driver.includes('inventory_name=scope+"-export-inventory.json"')&&driver.includes('root_name=scope+"-export-inventory-root.json"')&&driver.includes('return export_paths(D,contract,paths,selected,selected_readback,output,window,"body")')&&driver.includes('dump(output/"result.json",result)'),"three original final saved metadata files");
 const metadata=[...original,"body-export-inventory.json","body-export-inventory-root.json","result.json"];
 const fixed=[
  {window:0,artifact_id:17301292183,whole:{bytes:9209235,sha256:"e334c8daab0c1ca3e920225d0da01c3bf966ae02ec128f4a98bdb3ff1cb01c9c"}},
  {window:1,artifact_id:17301208625,whole:{bytes:7706927,sha256:"027ea34b42f648ac387721b7e0662927a7cafc1fcc702460fd049a71d9f6027b"}}
 ];
 const profiles=fixed.map(row=>{
  const w=c.complete_body_windows[row.window],chosen=selection.chosen_files.slice(w.start,w.end);
  need(chosen.length===2048&&chosen.reduce((s,r)=>s+r.identity.bytes,0)===w.file_bytes,"whole fixed window selection");
  pin(JSON.stringify(chosen,null,2)+"\n",w.complete_selected_records);
  need(chosen.every(r=>r.identity.bytes<=c.limits.maximum_original_member_bytes),"these two windows need no oversized original member exception");
  const known={"complete-original-manifest.json":c.manifest,"original-checksums.json":c.checksums,"complete-selection-diagnostic.json":c.fixed_actual_selection};
  for(const r of chosen)known["selected/"+r.path]=r.identity;
  const names=[...metadata,...chosen.map(r=>"selected/"+r.path)];
  need(names.length===2072&&new Set(names).size===2072,"exact source-derived regular file names");
  return{schema:"heptatorch.saved6.fixed-receipt-ZIP.profile.v1",window:row.window,artifact_id:row.artifact_id,receipt_run:writer.receipt_run,receipt_attempt:1,receipt_source_head:writer.source_publication,whole:row.whole,
   expected_entry_count:2072,expected_regular_file_count:2072,expected_directories:0,
   limits:{maximum_entries:2072,maximum_member_bytes:c.limits.maximum_original_member_bytes,maximum_total_expanded_bytes:c.limits.maximum_total_export_bytes,allow_directory_entries:false,allowed_opaque_extra_ids:[]},
   expected_original_window:w,expected_metadata_files:metadata,complete_expected_paths:names,complete_fixed_uncompressed_identities:known,
   original_application_run:c.run_id,original_application_head:c.run_head,original_manifest:c.manifest,original_selection:c.fixed_actual_selection,
   raw_binary_part_bytes:675000,base64_part_characters:900000,
   source_only:true,actual_ZIP_structure_received:false,actual_ZIP_member_bytes_decoded:false,qualification:"HOLD"};
 });
 return{schema:"heptatorch.saved6.fixed-two-receipt-ZIP.profiles.v1",profiles,maximum_combined_expanded_bytes:c.limits.maximum_total_export_bytes,maximum_total_base64_part_characters:33554432,combined_limit_note:"Explicit relay/host intake bound; each producer window retains its original complete export bounds. Actual sum must be checked from both full directories; no source-only pass is inferred.",writer_source:writer.identities,original_selection:U.identity(selectionRaw),actual_ZIP_received:false,archived_code_executed:false,native_executed:false,qualification:"HOLD"};
}