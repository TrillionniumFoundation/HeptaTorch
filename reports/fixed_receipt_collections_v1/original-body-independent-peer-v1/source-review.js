function reviewReceiptOriginalBodySource(p,fix,U){
"use strict";
const checks=[],facts=[],norm=x=>x&&typeof x==="object"?Array.isArray(x)?x.map(norm):Object.fromEntries(Object.keys(x).sort().map(k=>[k,norm(x[k])])):x;
const same=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b)),need=(v,l,d)=>{if(!v)throw Error(l);checks.push({label:l,...(d===undefined?{}:{detail:d})});};
const has=(s,t,l)=>need(s.includes(t),l,{whole_source:U.identity(s),clause:t});
const S=p.complete_sources,B=S.original_bindings.raw,A=S.ZIP_admission.raw,Z=fix.raw;
for(const [n,r]of Object.entries({...S,...p.complete_profiles})){const pin=r.pin||r;need(same(U.identity(r.raw),{bytes:pin.bytes,sha256:pin.sha256}),"whole source "+n);}
need(same(U.identity(Z),{bytes:fix.pin.bytes,sha256:fix.pin.sha256}),"whole fixed callback admission");
need(p.actual_received===false&&p.Python_executed===false&&p.qualification==="SOURCE_ONLY","original review packet does not claim actual bytes");
for(const raw of [B,A,Z,S.wrapper.raw])need(typeof new Function("return ("+raw+");")()==="function","complete factory syntax without invoking it");
function py(raw,name){const m=[...raw.matchAll(/^def ([A-Za-z0-9_]+)\(/gm)],i=m.findIndex(x=>x[1]===name);need(i>=0,"complete original definition "+name);return raw.slice(m[i].index,i+1<m.length?m[i+1].index:raw.length);}
for(const profile of ["window2","bool0"]){
 const P=JSON.parse(p.complete_profiles[profile].raw),C=P.complete_relay_contract,O=P.complete_original_body_contract,V=p.complete_original_source_validators[profile],D=V.whole_original_relay_driver,dp=V.whole_driver;
 need(same(U.identity(D),{bytes:dp.bytes,sha256:dp.sha256})&&same(U.identity(D),{bytes:P.source_pins["relay.py"].bytes,sha256:P.source_pins["relay.py"].sha256}),profile+" complete original driver pin");
 need(py(D,"verify_original_inventory")===V.source,profile+" full validator extraction exact");
 need(P.profile_id===profile&&P.actual===null&&P.qualification==="HOLD_ACTUAL_RECEIPT_AND_APPLICATION_SEMANTICS",profile+" inactive fixed profile");
 need(same(P.whole_ZIP,C.windows[0].zip)&&same(P.ZIP_profile.whole,P.whole_ZIP),profile+" whole ZIP identity cross-binding");
 need(P.complete_expected_paths.length===new Set(P.complete_expected_paths).size&&P.complete_export_file_order.length===new Set(P.complete_export_file_order).size,profile+" unique complete member populations");
 const selected=P.complete_export_file_order.filter(n=>n.startsWith("selected/")),metadata=P.complete_export_file_order.filter(n=>!n.startsWith("selected/")),known=P.complete_known_original_member_identities;
 need(same(metadata,C.expected_original_metadata),profile+" complete actual metadata order");
 need(same(P.complete_expected_paths,P.complete_export_file_order.concat(profile==="window2"?["body-export-inventory.json","body-export-inventory-root.json","result.json"]:["export-inventory.json","result.json","workflow-context.json"])),profile+" exact whole ZIP paths and exporter metadata");
 need(P.ZIP_profile.expected_entry_count===P.complete_expected_paths.length&&P.ZIP_profile.limits.maximum_entries===P.complete_expected_paths.length,profile+" strict independent ZIP census");
 need(C.limits.maximum_receipt_member_bytes===67108864&&C.limits.maximum_combined_expanded_bytes===402653184&&C.limits.maximum_total_payload_text_bytes===33554432,profile+" ordinary member/global transfer limits");
 need(O.limits.maximum_part_bytes===900000&&O.limits.maximum_original_stream_bytes===1048576&&O.limits.chunk_characters===16384&&O.limits.maximum_encoded_characters===33554432&&O.limits.maximum_total_export_bytes===402653184,profile+" original export limits exact");
 need(same(C.fixed_receipt_member_exceptions_manifest,O.manifest)&&Object.entries(C.fixed_receipt_member_exceptions).every(([n,v])=>same(v,known[n])&&selected.includes(n)&&v.bytes>67108864),profile+" exceptions only exact original path manifest and whole identity");
 need(P.ZIP_profile.limits.maximum_member_bytes===Math.max(67108864,...Object.values(C.fixed_receipt_member_exceptions).map(v=>v.bytes)),profile+" parser ceiling equals largest fixed exceptional body");
 need(Object.keys(known).every(n=>P.complete_expected_paths.includes(n))&&Object.keys(known).filter(n=>n.startsWith("selected/")).length===selected.length,profile+" all preknown identities and every selected body required");
 const part=py(D,"verify_original_parts"),directory=py(D,"directory_report");
 has(part,'expected=max(1,(len(raw)+limits["maximum_part_bytes"]-1)//limits["maximum_part_bytes"])',profile+" original empty-file part rule");
 has(part,'row["identity"]==identity(raw[offset:end])',profile+" original whole part hash");
 has(part,'offset==len(raw)',profile+" original exact raw EOF");
 has(directory,'complete_final_records_base64=base64.b64encode(raw[geometry["central_end"]:]).decode("ascii")',profile+" original complete final ZIP bytes");
 if(profile==="bool0"){
  const old=P.complete_original_global_inventory,diag=P.complete_original_global_diagnostic;
  need(selected.length===187&&metadata.length===19&&P.complete_export_file_order.length===206&&P.complete_expected_paths.length===209,profile+" 187 original+19 current metadata+3 export metadata");
  need(same(P.complete_export_file_order,old.files.map(v=>v.path))&&same(selected,old.selected_original_members.map(n=>"selected/"+n)),profile+" complete original global order");
  need(P.complete_export_file_order.slice(188).length===18&&P.complete_export_file_order.slice(188).every(n=>n.startsWith("selected/")),profile+" eighteen full original bodies outside first emitted window");
  need(P.complete_export_file_order.slice(0,188).filter(n=>n.startsWith("selected/")).length===169,profile+" 169 selected bodies in original emitted window");
  need(selected.every(n=>same(known[n],old.files.find(v=>v.path===n).identity)),profile+" every187 whole identity matches original inventory");
  need(diag.total_encoded_characters===41244248&&same(diag.failed_bounds,["encoded_characters"])&&same(diag.complete_bounds,{encoded_characters:false,total_export_bytes:true}),profile+" failed global32MiB outcome retained");
  need(C.windows[0].complete_fixed_job.conclusion==="success"&&C.windows[0].job_id===155725689749&&C.windows[0].artifact_id===17303509514,profile+" distinct original window0 success");
 }else{
  need(selected.length===765&&metadata.length===21&&P.complete_export_file_order.length===786&&P.complete_expected_paths.length===789,profile+" 765 original+21 metadata+3 export metadata");
  need(P.complete_original_window.start===4096&&P.complete_original_window.end===4861&&selected.reduce((n,k)=>n+known[k].bytes,0)===218788371,profile+" complete fixed original interval and raw byte sum");
  need(C.windows[0].complete_fixed_job.conclusion==="failure"&&C.windows[0].job_id===155716597130&&C.windows[0].artifact_id===17302203729,profile+" original failed window2 retained");
  has(V.source,'encoded_outcome="FAIL" if raw_pass or lower_proves_encoded_failure else "UNKNOWN"',profile+" original failed conjunction plus exact raw pass inference");
  has(V.source,'exact_original_root_encoded_characters=None,exact_original_total_encoded_characters=None',profile+" original root-compressed totals remain unknown");
 }
 facts.push({profile,source_driver:{blob_sha:dp.blob_sha,...U.identity(D)},whole_ZIP:P.whole_ZIP,selected:selected.length,current_metadata:metadata.length,all_members:P.complete_expected_paths.length,known:Object.keys(known).length,original_failure_preserved:true,actual_ZIP_received:false});
}

const clauses=[
[B,'physicalKeys=["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"]',"seven historical physical fields"],
[B,'ctx.index===ordered.length&&row.ordinal===ctx.index&&row.path===expectedFiles[ctx.index]',"typed sink full ordered inventory"],
[B,'inventory.files===null&&same(ordered,expectedFiles)',"all typed inventory elements consumed"],
[B,'Math.max(1,Math.ceil(bytes.length/B.limits.maximum_part_bytes))',"empty file has one complete part"],
[B,'same(id(value),r.identity)',"full raw part SHA"],
[B,'r.encoded_characters===4*Math.ceil(r.compressed_identity.bytes/3)',"recorded original encoded length"],
[B,'r.chunk_count===Math.ceil(r.encoded_characters/B.limits.chunk_characters)',"recorded original chunk census"],
[B,'need(at===bytes.length&&Number.isSafeInteger(encoded)',"complete raw EOF and exact encoded total"],
[B,'same(result,C.complete_original_failure_result)',"entire original failure object"],
[B,'result.original_XZ_decoded===false&&result.selected_original_report_bodies_received===false',"original before-update failed flags"],
[B,'P.complete_export_file_order.slice(188).includes(receipt.name)',"all eighteen remaining whole originals"],
[B,'R.original_historical_compressed_root_bytes_observed===false&&R.current_reconstruction_not_claimed_original_encoding===true',"current root compression not historical evidence"],
[B,'encodedFailure=rawPass||lower>B.limits.maximum_encoded_characters',"encoded failure exact logical inference"],
[B,'exact_original_root_encoded_characters:null,exact_original_total_encoded_characters:null',"original root compressed totals unknown"],
[B,'same(diagnostic,expected)',"whole producer diagnostic cross-binding"],
[B,'same(proof,intake.complete_original_receipt.original_inventory_proof)',"whole producer inventory proof cross-binding"],
[B,'original_single32MiB_transport_passed:false',"old32MiB transport failure retained"],
[Z,'same(structure.entries.map(x=>x.name).sort(),[...P.complete_expected_paths].sort())',"all exact ZIP paths"],
[Z,'same(C.fixed_receipt_member_exceptions_manifest,P.complete_original_body_contract.manifest)&&same(expected,known)&&expected.bytes===bytes&&(!actual||same(expected,actual))',"exact exception manifest path bytes SHA"],
[Z,'source.complete_central_order===null&&declared.size===structure.entries.length',"full central directory population"],
[Z,'codec.decodeBase64(source.complete_final_records_base64),zip.subarray(geo.central_end)',"final ZIP bytes through EOF"],
[Z,'same(r.expanded,declared.get(r.name))&&memberLimit(r.name,bytes.length,r.expanded)',"actual full expanded identity"],
[Z,'need(same(id(zip),W.zip)',"whole ZIP unchanged after callbacks"],
[Z,'callback_storage_claim_independently_verified:false',"callback durability not inferred"],
[S.zip_core.raw,'codec.crc32(bytes)===row.crc32',"full expanded CRC"],
[S.wrapper.raw,'stage="complete-original-inventory-bindings";original=bindings.finishInventory()',"full inventory close before PASS"],
[S.wrapper.raw,'status:"FAIL_FIXED_RECEIPT_COLLECTION_HOST_ADMISSION"',"first failed stage retained"]
];
for(const [s,t,l]of clauses)has(s,t,l);

const insertion=' async function receive(P,intake,bindings,onMember,onEvent){',helper=Z.slice(Z.indexOf(' function frozenCopy('),Z.indexOf(insertion));
need(helper.startsWith(' function frozenCopy(')&&helper.endsWith('\n'),"one complete frozen-copy helper");
const a=A.indexOf('   const observed='),b=A.indexOf('   total+=bytes.length;',a),c=Z.indexOf('   const expectedMemberBytes='),d=Z.indexOf('   total+=bytes.length;',c);
need(a>=0&&b>a&&c>=0&&d>c,"whole callback block coordinates");
const oldEvent=A.split("\n").find(s=>s.includes('if(onEvent)await onEvent(')),newEvent=Z.split("\n").find(s=>s.includes('if(onEvent)await onEvent('));
const edits=[{before:insertion,after:helper+insertion},{before:A.slice(a,b),after:Z.slice(c,d)},{before:oldEvent,after:newEvent}];
let current=A;const ledger=[];
for(const e of edits){const at=current.indexOf(e.before);need(at>=0&&current.indexOf(e.before,at+e.before.length)<0,"unique full correction before");const before=current;current=current.slice(0,at)+e.after+current.slice(at+e.before.length);ledger.push({...e,at,before_identity:U.identity(before),after_identity:U.identity(current)});}
need(current===Z,"whole three-edit forward equals fixed source");
for(const e of [...ledger].reverse()){need(current.slice(e.at,e.at+e.after.length)===e.after,"exact coordinate reverse");current=current.slice(0,e.at)+e.before+current.slice(e.at+e.after.length);need(same(U.identity(current),e.before_identity),"whole source inverse stage");}
need(current===A,"original source fully preserved");
for(const [t,l]of [
['const copy=Array.isArray(value)?value.map(frozenCopy):Object.fromEntries(Object.entries(value).map(([key,item])=>[key,frozenCopy(item)]));return Object.freeze(copy);',"recursive copied and frozen metadata"],
['const expectedMemberBytes=r.expanded.bytes,expectedMemberSHA256=r.expanded.sha256;',"independent pre-await primitive snapshot"],
['const observed=frozenCopy({profile_id:P.profile_id,window:W.index,...r,expanded:{bytes:expectedMemberBytes,sha256:expectedMemberSHA256}});',"internal independent frozen metadata"],
['await onMember(frozenCopy(observed),bytes);',"callback receives separate frozen metadata"],
['need(bytes.length===expectedMemberBytes&&U.digest(bytes)===expectedMemberSHA256',"complete post-callback bytes use independent saved scalars"],
['identity:frozenCopy(observed.expanded)',"event receives independent frozen identity"]
])has(Z,t,l);
need(Z.indexOf('const expectedMemberBytes=')<Z.indexOf('bindings.onMember(observed,bytes)')&&Z.indexOf('bindings.onMember(observed,bytes)')<Z.indexOf('await onMember(frozenCopy(observed),bytes)')&&Z.indexOf('await onMember(frozenCopy(observed),bytes)')<Z.indexOf('need(bytes.length===expectedMemberBytes'),"snapshot internal callback recheck exact order");


const delta=fix.complete_delta_packet,I=delta.complete_input,newPin={blob_sha:fix.pin.blob_sha,bytes:fix.pin.bytes,sha256:fix.pin.sha256};
need(I.complete_old_sources["ZIP-admission.js"]===A&&I.complete_old_sources["receive.js"]===S.wrapper.raw,"four-file delta begins with original complete reviewed admission and wrapper");
for(const [name,raw]of Object.entries(I.complete_old_sources)){const p=I.old_pins[name];need(same(U.identity(raw),{bytes:p.bytes,sha256:p.sha256}),"complete old pin consumer "+name);}
need(same(I.fixed_new_ZIP_admission_pin,newPin)&&delta.complete_expected_result.complete_corrected_files["ZIP-admission.js"]===Z,"delta exact corrected source pin and whole source");
const oldPin=I.old_pins["ZIP-admission.js"],needle=JSON.stringify({blob_sha:oldPin.blob_sha,bytes:oldPin.bytes,sha256:oldPin.sha256}),replacement=JSON.stringify(newPin),nw=fix.complete_consumers["receive.js"];
need(same(U.identity(nw.raw),{bytes:nw.pin.bytes,sha256:nw.pin.sha256})&&nw.raw===delta.complete_expected_result.complete_corrected_files["receive.js"],"entire fresh corrected wrapper identity");
need(S.wrapper.raw.split(needle).length===2&&S.wrapper.raw.replace(needle,replacement)===nw.raw&&nw.raw.replace(replacement,needle)===S.wrapper.raw,"one complete wrapper pin edit and whole inverse");
for(const name of ["window2-execution-inputs.json","bool0-execution-inputs.json"]){
 const r=fix.complete_consumers[name],before=I.complete_old_sources[name],value=JSON.parse(before),after=JSON.parse(r.raw),profile=name.startsWith("window2")?"window2":"bool0";
 need(same(U.identity(r.raw),{bytes:r.pin.bytes,sha256:r.pin.sha256})&&r.raw===delta.complete_expected_result.complete_corrected_files[name],"fresh exact complete execution input "+profile);
 need(same(value.dependencies.ZIP_admission,JSON.parse(needle))&&same(after.dependencies.ZIP_admission,newPin),"exact old/new admission dependency "+profile);
 value.dependencies.ZIP_admission=newPin;need(JSON.stringify(value,null,2)+"\n"===r.raw,"only complete dependency field changes "+profile);
 value.dependencies.ZIP_admission=JSON.parse(needle);need(JSON.stringify(value,null,2)+"\n"===before,"complete execution input inverse "+profile);
 need(after.profile_id===profile&&after.actual===null&&after.actual_archive_received===false&&after.qualification==="HOLD_ACTUAL_COLLECTION","actual tuple stays absent "+profile);
 const q=p.complete_profiles[profile];need(after.dependencies.profile.blob_sha===q.blob_sha&&same({bytes:after.dependencies.profile.bytes,sha256:after.dependencies.profile.sha256},U.identity(q.raw)),"original complete fixed profile remains exact "+profile);
}
return{schema:"heptatorch.fixed-receipt-body-bindings.limited-independent-source-peer.v1",status:"PASS_LIMITED_ORIGINAL_BODY_AND_CORRECTED_CALLBACK_SOURCE_ONLY",checks:checks.length,complete_checks:checks,complete_profile_facts:facts,complete_callback_correction_ledger:ledger,original_source_finding:{classification:"callback metadata baseline shared nested identity",original_admission:U.identity(A),corrected_admission:U.identity(Z),actual_reproduction_performed:false,old_source_preserved:true},reviewed_scope:["whole fixed original ZIP/member path and SHA interface","complete inventory/raw parts/recorded compressed metadata","Saved6 original failed combined bounds versus current root compression","Bool187 originals/19 current metadata/18 outside-window bodies","independent callback metadata and full-byte after-check"],not_reviewed:["collection intake and official custody owned by separate peer","actual archive decoding/storage receipt","application numerical qualification"],actual_ZIP_received:false,receiver_invoked:false,Python_executed:false,native_executed:false,Torch_executed:false,codec_controls_repeated:false,qualification:"SOURCE_ONLY"};
}
