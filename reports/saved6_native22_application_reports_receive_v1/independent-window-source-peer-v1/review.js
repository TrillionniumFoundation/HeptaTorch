function reviewSaved6WindowReceiverFinite(input,U){
 const checks=[];const need=(ok,label,detail=null)=>{checks.push({label,ok:!!ok,detail});if(!ok)throw Error(label);};
 const pin=v=>U.identity(v);const can=v=>v&&typeof v==="object"?(Array.isArray(v)?v.map(can):Object.fromEntries(Object.keys(v).sort().map(k=>[k,can(v[k])]))):v;
 const eq=(a,b)=>JSON.stringify(can(a))===JSON.stringify(can(b));
 const d=JSON.parse(input.subject_raw),c=JSON.parse(d.complete_contract),o=JSON.parse(d.complete_original_contract),r=d.complete_driver,actual=JSON.parse(input.selection_raw);
 const at=(raw,s,label)=>{const i=raw.indexOf(s);need(i>=0,label,{complete_clause:s,offset:i});return i;};
 need(eq(pin(input.subject_raw),{bytes:324443,sha256:"1745fac1071b07cecf99bcc7572a0dc1b7d45d994cda297240f8eb62d204f232"}),"whole fixed source draft packet");
 need(eq(pin(r),{bytes:41798,sha256:"1e341f00dff58ce5f88ca8352ac0a560a886c386e09fa9436dbf57f0a2381f2c"}),"whole corrected production driver");
 need(eq(pin(input.selection_raw),c.fixed_actual_selection)&&eq(pin(input.selection_raw),{bytes:1279365,sha256:"51022b459d68f032f00e31102262b17e326a20bca3f825eef262a966e2a1833c"}),"whole actual received selection source");
 need(eq(c.limits,o.limits),"all old numeric limits remain exact",c.limits);
 const expectedLimits={maximum_outer_member_bytes:703404032,maximum_manifest_bytes:32459489,maximum_original_file_count:63024,maximum_tar_bytes:8589934592,maximum_selected_file_count:2048,maximum_original_member_bytes:67108864,maximum_selected_original_bytes:268435456,maximum_total_export_bytes:402653184,maximum_encoded_characters:33554432,maximum_part_bytes:900000,maximum_original_stream_bytes:1048576,chunk_characters:16384};
 need(eq(c.limits,expectedLimits),"all exact preexisting report/transport limits");
 const changed=Object.keys(c).filter(k=>!eq(c[k],o[k]));
 const permitted=["schema","current_workflow","mode","limits_scope","fixed_actual_selection","fixed_actual_selection_path","fixed_actual_manifest_receiving","complete_body_windows","fixed_oversized_original_members_manifest","fixed_oversized_original_members","body_windows_executed"];
 need(eq(changed,permitted),"contract only declares new fixed windows and measured member exceptions",changed);
 for(const k of ["zip","manifest","archive","checksums","complete_original_archive_readback","expected_staged_inputs","original_source","original_Owner","original_planned_population","original_reference_contract","original_supervision","required_original_members","required_per_native_process_files","additional_original_selection","original_snapshot_pins","complete_original_steps","complete_fixed_artifact","complete_fixed_artifacts"])need(eq(c[k],o[k]),"unchanged complete original source/custody "+k);
 need(c.run_id===50449630902&&c.job_id===155664561455&&c.artifact_id===17296064646&&c.run_head==="7dfa15c1b3d11448c3221cfacfe5c265e054f6a1","exact original execution identity");
 const forwardInverse=(original,current,edits,label)=>{
  let value=original;const steps=[];
  for(let i=0;i<edits.length;i++){
   const e=edits[i];need(typeof e.before==="string"&&e.before.length>0&&value.indexOf(e.before)===e.offset&&value.split(e.before).length-1===1,label+" exact forward context "+i);
   const before=pin(value);value=value.slice(0,e.offset)+e.after+value.slice(e.offset+e.before.length);steps.push({ordinal:i,before,after:pin(value),offset:e.offset,deleted:e.after.length===0});
  }
  need(value===current,label+" complete forward");
  for(let i=edits.length-1;i>=0;i--){const e=edits[i];need(value.slice(e.offset,e.offset+e.after.length)===e.after,label+" exact inverse interval "+i);value=value.slice(0,e.offset)+e.before+value.slice(e.offset+e.after.length);need(eq(pin(value),steps[i].before),label+" complete inverse intermediate "+i);}
  need(value===original,label+" whole original restored");
  return steps;
 };
 const driverSteps=forwardInverse(d.complete_original_driver,r,d.complete_driver_edits,"entire driver");
 const sourceSteps=forwardInverse(d.complete_original_source_admission,d.complete_source_admission,d.complete_source_admission_edits,"source admission");
 let archiveBeforeDiagnostic=d.complete_archive_function;
 const extra=d.complete_archive_diagnostic_edit;
 need(archiveBeforeDiagnostic.slice(extra.offset,extra.offset+extra.after.length)===extra.after,"additional exact select_window D argument");
 archiveBeforeDiagnostic=archiveBeforeDiagnostic.slice(0,extra.offset)+extra.before+archiveBeforeDiagnostic.slice(extra.offset+extra.after.length);
 const archiveSteps=forwardInverse(d.complete_original_archive_function,archiveBeforeDiagnostic,d.complete_archive_edits,"whole original Bool archive transport adaptation");
 need(d.complete_original_Bool_basis_driver.includes(d.complete_original_archive_function),"whole original archive function bound to complete Bool basis");
 need(r.includes(d.complete_archive_function)&&r.includes(d.complete_source_admission),"complete actual called functions are exact derived functions");
 const extract=(raw,name)=>{const st=raw.indexOf("def "+name+"(");if(st<0)return null;const stop=raw.indexOf("\ndef ",st+4);return raw.slice(st,stop<0?raw.length:stop);};
 const unchanged=["identity","pairs","parse","stable","dump","write","module","metadata","official","selection_plan","verify_sources"];
 for(const name of unchanged)need(extract(r,name)===extract(d.complete_original_driver,name),"entire original function unchanged "+name);
 const names=[...r.matchAll(/^def (\w+)\(/gm)].map(m=>m[1]);need(names.length===23&&new Set(names).size===23,"all23 unique complete top-level driver functions");
 const invalid=d.host_preparation_failures.find(x=>Array.isArray(x.preserved_invalid_draft));
 need(!!invalid&&eq(invalid.complete_corrected_driver,pin(r))&&!eq(invalid.complete_old_driver,pin(r))&&invalid.Python_execution_or_compilation_attempted===false,"first invalid source draft remains separate and unexecuted");
 const correction=invalid.complete_correction, priorInvalid=r.slice(0,correction.offset)+correction.before+r.slice(correction.offset+correction.after.length);
 need(r.slice(correction.offset,correction.offset+correction.after.length)===correction.after&&eq(pin(priorInvalid),invalid.complete_old_driver)&&priorInvalid.replace(correction.before,correction.after)===r,"single diagnostic quote correction exact");
 const records=actual.chosen_files;
 need(actual.original_run===c.run_id&&actual.original_job===c.job_id&&actual.original_artifact===c.artifact_id&&eq(actual.original_manifest,c.manifest)&&eq(actual.whole_original_ZIP,c.zip),"actual selection original immutable provenance");
 need(eq(actual.unchanged_limits,c.limits)&&eq(actual.failed_bounds,["original_member_bytes","selected_file_count"])&&actual.missing_required_members.length===0,"both real original bound refusals retained");
 need(records.length===actual.chosen_file_count&&records.length===4861&&records.reduce((a,v)=>a+v.identity.bytes,0)===247561021&&actual.chosen_total_bytes===247561021,"all complete actual4861 member identities and247561021 bytes");
 const paths=records.map(x=>x.path);
 need(eq(paths,[...new Set(paths)].sort()),"actual original selection paths strictly sorted and unique");
 need(c.manifest.bytes===32459489&&c.manifest.sha256==="cac43aea6b73d510d5f08d840c2d1a8814d571f2266eedd29fdbe6c28d83e629"&&eq(c.manifest,c.fixed_oversized_original_members_manifest),"one exact measured manifest identity");
 const oversized=Object.fromEntries(records.filter(x=>x.identity.bytes>c.limits.maximum_original_member_bytes).map(x=>[x.path,x.identity]));
 need(eq(oversized,c.fixed_oversized_original_members)&&eq(oversized,{"application/qualification/report.json":{bytes:69992367,sha256:"3509617d03d438894d55d96b104d9c303920beada069fe229028652cb85216ff"},"application/report.json":{bytes:74382769,sha256:"4978b56cce255736549542e1a54137c5b4267f20a778121a8c33e452417ab562"}}),"only two actual complete oversized member exceptions");
 const windows=[];let cursor=0;
 for(let i=0;i<c.complete_body_windows.length;i++){
  const w=c.complete_body_windows[i],slice=records.slice(w.start,w.end);
  need(w.index===i&&w.start===cursor&&w.end>w.start&&w.end<=records.length,"exact window contiguous interval "+i);
  const raw=JSON.stringify(can(slice),null,2)+"\n";
  need(slice.length===w.file_count&&w.file_count<=(c.limits.maximum_selected_file_count)&&eq(pin(raw),w.complete_selected_records),"complete sorted window rows and exact source pin "+i);
  const bytes=slice.reduce((a,x)=>a+x.identity.bytes,0);
  need(bytes===w.file_bytes&&bytes<=c.limits.maximum_selected_original_bytes,"whole window total remains bounded "+i);
  need(slice.every(x=>x.identity.bytes<=c.limits.maximum_original_member_bytes||(eq(c.manifest,c.fixed_oversized_original_members_manifest)&&Object.hasOwn(oversized,x.path)&&eq(x.identity,oversized[x.path]))),"every actual window member default or unique fixed exception "+i);
  windows.push({index:i,start:w.start,end:w.end,file_count:slice.length,file_bytes:bytes,complete_selected_records:pin(raw)});cursor=w.end;
 }
 need(cursor===4861&&eq(windows.map(x=>x.file_count),[2048,2048,765]),"three windows exhaust original selection exactly once");
 const ex=extract(r,"original_member_within_limit");
 for(const x of ['if fact["bytes"] <= contract["limits"]["maximum_original_member_bytes"]:', 'contract["manifest"] == contract["fixed_oversized_original_members_manifest"]','and isinstance(original_name,str)','and original_name in contract["fixed_oversized_original_members"]','and fact == contract["fixed_oversized_original_members"][original_name]'])at(ex,x,"shared exact exception predicate");
 const a=extract(r,"archive");
 for(const x of ['stable(zip_path,contract["zip"])','Z.whole_zip(raw,contract["zip_members"],known,','stable(outer/"manifest.json",contract["manifest"])','manifest["root"]==contract["original_application_root"]','rows=X.validate_manifest(manifest,contract["original_file_count"],contract["original_file_bytes"])','readback==contract["complete_original_archive_readback"]','chosen,window=select_window(contract,rows,output,window_index,D)','X.inflate_xz(source,destination,contract["archive"],contract["limits"]["maximum_tar_bytes"])','tar=X.consume_tar(source,manifest,contract["original_file_count"],contract["original_file_bytes"],','stable(output/"selected"/name,rows[name]["identity"])','identity(saved)==tar["selected_original_rows"][name]["identity"]','dict(bytes=tar_count,sha256=tar_hash.hexdigest())==xz["expanded"]','every_original_member_SHA256_recomputed=True','source_and_Owner_bytes_received_in_this_profile=False','actual_native_ELF_bytes_received_in_this_profile=False'])at(a,x,"whole original archive and exact selected receipt");
 need(!a.includes("reconstructed-source/aggregate.hepta")&&!a.includes('application["original_failure_reclassified"]'),"no Bool-only source copies or nonexistent original application field imposed");
 for(const x of ['application["schema"]=="heptatorch.rankn-f32-dag22-saved6-native3445.application.v1"','application["bounded_declared22_finite_matmul_qualified"] is True','if "application/report.json" in chosen:'])at(a,x,"Saved6 exact application schema when selected");
 at(input.original_application_run,'schema="heptatorch.rankn-f32-dag22-saved6-native3445.application.v1"',"original application writer schema");
 at(input.original_application_run,'bounded_declared22_finite_matmul_qualified=True',"original application writer bounded field");
 for(const x of ['actual_raw,_=stable(output/"complete-selection-diagnostic.json",contract["fixed_actual_selection"])','parse(actual_raw)==original==actual','original["chosen_files"][window["start"]:window["end"]]'])at(extract(r,"select_window"),x,"recompute complete actual manifest selection before slicing");
 const e=extract(r,"export_paths");
 for(const x of ['original_name=name[len("selected/"):]', 'raw,physical=stable(output/name,original["identity"])','original["current_transport_physical"]','original_name=None','original_member_within_limit(contract,original_name,identity(raw))','inventory_raw,inventory_physical=stable(output/inventory_name)','inventory_parts,inventory_encoded=planned_parts(D,inventory_raw,prefix+"/inventory",inventory_role,limits)','inventory=identity(inventory_raw)','part_count=len(inventory_parts),parts=inventory_parts','len(root_raw)<=limits["maximum_part_bytes"]','total+len(inventory_raw)+len(root_raw)<=limits["maximum_total_export_bytes"]','encoded<=limits["maximum_encoded_characters"]','observed+=emit_planned_parts(D,inventory_raw,inventory_parts,inventory_role)','stable(output/inventory_name,identity(inventory_raw))==(inventory_raw,inventory_physical)','observed+=emit_planned_parts(D,raw,record["parts"],role)','stable(output/record["path"],record["identity"])==(raw,physical)','observed==encoded and stable(output/root_name,identity(root_raw))==(root_raw,root_physical)'])at(e,x,"inventory-root and whole original file export");
 need(e.indexOf('encoded<=limits["maximum_encoded_characters"]')<e.indexOf("for row in initial:\n        print("),"all raw/encoded total gates dominate first emitted root");
 const p=extract(r,"planned_parts"),emit=extract(r,"emit_planned_parts");
 for(const x of ['range(0,max(1,len(raw)),limits["maximum_part_bytes"])','len(part)<=limits["maximum_original_stream_bytes"]','all(len(row["encoded"])<=limits["chunk_characters"]','compressed_identity=chunks[0]["compressed_identity"]'])at(p,x,"original bounded binary intervals including empty file");
 for(const x of ['part["start"]==cursor and identity(value)==part["identity"]','len(chunks)==part["chunk_count"]','chunks[0]["compressed_identity"]==part["compressed_identity"]','cursor==len(raw)'])at(emit,x,"complete emitted chunks identities and EOF");
 const m=extract(r,"main");
 for(const x of ['type=int,choices=(0,1,2),required=True','before==after and before_proof==after_proof','transferred=export_window(D,contract,selected,output,window)','selected_original_report_bodies_received=True','actual_native_ELF_bytes_exported=False','all_original_report_windows_received=False'])at(m,x,"honest individual window completion");
 need(m.indexOf("transferred=export_window")<m.indexOf('result.update(status="PASS_'),"only complete successful export promotes individual window");
 need(!r.includes("subprocess.")&&!r.includes("Popen(")&&!r.includes("qualify("),"new receiver driver does not execute archived application computations");
 return {schema:"heptatorch.saved6-native22.window-receiver-independent-finite-source-peer.v1",status:"PASS_FINITE_SOURCE_AND_ACTUAL_SELECTION_METADATA_REVIEW",subject:pin(input.subject_raw),driver:pin(r),contract:pin(d.complete_contract),actual_received_selection:pin(input.selection_raw),checks:checks.length,complete_checks:checks,complete_driver_derivation:driverSteps,complete_source_admission_derivation:sourceSteps,complete_archive_derivation:archiveSteps,complete_actual_window_metrics:windows,limits_unchanged:c.limits,scope:"Source and already received complete selection metadata only; no Python, controls, original archive, report bodies or runtime execution.",future_boundary:{workflow_lock_not_in_this_draft:true,actual_encoded_total_unknown:true,original_report_bodies_not_received_here:true,three_window_outputs_require_complete_independent_reassembly:true},Python_executed:false,receiver_executed:false,archive_downloaded:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}