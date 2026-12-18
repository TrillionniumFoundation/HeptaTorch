function reviewOld17Case5Root(projection,casePacket,audit,readback,envelopes,identity){
 const checks=[];const need=(x,m)=>{if(!x)throw Error("root original17 case5 data review: "+m);checks.push(m);};
 const canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
 const eq=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));const pin=(raw,p,m)=>need(eq(identity(raw),p),m);
 const ledger=projection.complete_single_edit,old=projection.complete_original_reviewer,next=projection.complete_corrected_reviewer;
 pin(old,ledger.input,"full original semantic reader");pin(next,ledger.output,"full corrected semantic reader");
 need(ledger.count===1&&old.split(ledger.before).length===2&&next.split(ledger.after).length===2,"one unique native projection edit");
 need(old.replace(ledger.before,ledger.after)===next&&next.replace(ledger.after,ledger.before)===old,"whole reader forward and inverse");
 need(ledger.before==="const a=trajectory.observations[j].tensor,b=right[j].tensor,"&&ledger.after==="const a=trajectory.observations[j].comparison,b=right[j].tensor,","only original native comparison dictionary corrected");
 const fields=["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset_elements","version","requires_grad","is_leaf","is_view","logical_bytes","logical_bytes_hex","storage_bytes_hex"];
 need(eq(audit.complete_actual_report_field_comparison.original_fourteen_fields,fields),"all original14 fields preserved");
 need(eq(readback.complete_effective_reviewer,ledger.output)&&eq(readback.complete_received_original_reviewer,ledger.input),"actual reader receipts bind both full versions");
 function decode64(s,bytes){
  need(typeof s==="string"&&s.length===4*Math.ceil(bytes/3)&&/^[A-Za-z0-9+/]*={0,2}$/.test(s),"whole canonical base64 extent");
  const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",a=new Map([...alphabet].map((c,i)=>[c,i])),out=new Uint8Array(bytes);let j=0;
  for(let i=0;i<s.length;i+=4){const x=a.get(s[i]),y=a.get(s[i+1]),z=s[i+2]==="="?0:a.get(s[i+2]),w=s[i+3]==="="?0:a.get(s[i+3]);need([x,y,z,w].every(Number.isInteger),"base64 alphabet");const v=x*262144+y*4096+z*64+w;if(j<bytes)out[j++]=(v>>>16)&255;if(j<bytes)out[j++]=(v>>>8)&255;if(j<bytes)out[j++]=v&255;}
  need(j===bytes,"whole decoded length");if(bytes%3===1)need(s.endsWith("==")&&(a.get(s.at(-3))&15)===0,"base64 exact two-padding tail");if(bytes%3===2)need(s.endsWith("=")&&(a.get(s.at(-2))&3)===0,"base64 exact one-padding tail");return out;
 }
 const rawFiles={};
 for(const f of [casePacket.original_native_file,casePacket.original_reference_file]){
  const full=new Uint8Array(f.identity.bytes);let at=0;
  for(const row of f.complete_durable_parts){const e=envelopes[row.index],part=e.complete_original_part;need(e.fixed_original_run===50291728808&&e.encoding==="base64"&&eq(e.original_file.identity,f.identity)&&e.original_file.path===f.path,"exact fixed original file envelope");need(part.index===row.index&&part.offset===at&&eq(part.identity,row.part_identity),"gapless original byte part");const bytes=decode64(e.original_bytes_base64,part.identity.bytes);pin(bytes,part.identity,"complete original raw byte part "+row.index);full.set(bytes,at);at+=bytes.length;}
  need(at===full.length,"whole original file EOF "+f.path);pin(full,f.identity,"whole original file SHA "+f.path);
  need(full.every(x=>x<128),"entire original report is ASCII JSON");let text="";for(let j=0;j<full.length;j+=8192)text+=String.fromCharCode(...full.subarray(j,j+8192));rawFiles[f.path]=JSON.parse(text);
 }
 const native=rawFiles[casePacket.original_native_file.path],refReport=rawFiles[casePacket.original_reference_file.path];
 need(refReport.trajectories.length===17,"whole original seventeen-case reference population");
 const reference=refReport.trajectories[casePacket.reference_case_index];
 need(eq(native,casePacket.complete_original_native_trajectory)&&eq(reference,casePacket.complete_original_reference_case),"both complete case5 objects bind actual complete original bytes");
 need(native.name==="f32-two-inner-nodes-share-required-leaf"&&reference.name===native.name,"fixed actual shared-leaf case");
 need(native.observations.length===23&&reference.observations.length===23,"all23 actual observation pairs");
 const differences=[],history=[];
 for(let i=0;i<native.observations.length;i++){
  const n=native.observations[i],r=reference.observations[i],a=n.comparison,b=r.tensor;
  need(n.label===r.label,"complete actual observation label "+i);
  for(const field of fields){need(Object.hasOwn(a,field)&&Object.hasOwn(b,field),"entire original field "+i+" "+field);if(!eq(a[field],b[field]))differences.push({variant:"a",index:5,name:native.name,observation_index:i,label:n.label,field,actual:a[field],actual_reference:b[field]});}
  if((a.grad_fn!==null)!==(b.grad_fn!==null)||b.device!=="cpu")history.push(i);
  need(Number(n.tensor.complete_Version_row[2])===a.version&&Number(n.tensor.complete_expected_public_query[8])===a.version,"native Version-row and public query agree at "+i);
 }
 need(differences.length===4&&eq(differences,audit.complete_actual_report_field_comparison.complete_field_differences),"same four exact reported Version differences");
 need(history.length===0,"all complete graph-history and CPU checks");
 need(differences.every(x=>x.field==="version"&&x.actual===1&&x.actual_reference===0),"every mismatch is actual1 versus reference0");
 need(eq(differences,casePacket.complete_field_differences.map(x=>x.comparison)),"all complete preserved differing rows bind actual data");
 need(audit.complete_actual_report_field_comparison.complete_compared_tensor_pairs===305&&audit.complete_actual_report_field_comparison.complete_compared_field_values===4270,"full peer actual audit population preserved");
 need(audit.original_application_status==="FAIL_BOUNDED_ACTUAL_APPLICATION"&&audit.original_case15_expected_status===7&&audit.original_observed_error.message==="('forward:third', 'actual transaction status', 9, 7)","original forward case15 failure preserved");
 need(audit.complete_unattempted_original_cases.length===18&&audit.native_application_PASS===false&&audit.original_failure_reclassified===false,"all18 unattempted and failed native qualification preserved");
 need(audit.full_Owner_CAS_bytes_independently_replayed===false,"full Owner replay remains absent");
 return{schema:"HEPTATORCH_OLD17_ROOT_CASE5_AND_PROJECTION_REVIEW_V1",status:"PASS_ORIGINAL_DATA_REVIEW_NATIVE_QUALIFICATION_REMAINS_HOLD",fixed_original_run:50291728808,root_complete_original_files:[casePacket.original_native_file,casePacket.original_reference_file],root_actual_comparisons:{pairs:23,fields:322,differences,other_fields_equal:318,graph_history_and_device_differences:history},peer_complete_population:{files:readback.files_read,parts:readback.parts_read,tensor_pairs:305,fields:4270,differences:4,other_fields_equal:4266},native_row_and_public_query_version_consistent:true,whole_projection_forward_and_inverse:true,unchanged_fourteen_fields:fields,complete_old_failure:audit.original_observed_error,unattempted_processes:18,check_count:checks.length,check_log_identity:identity(JSON.stringify(checks)),qualification:{root_repeated_entire141_file_audit:false,root_received_complete_native_case5_and_entire17case_reference:true,whole_Owner_CAS_bytes_received:false,archived_code_executed:false,native_reexecuted:false,Torch_reexecuted:false,original_qualifier_reexecuted:false,current_native22_failure_cause_inferred:false,original_failure_reclassified:false,full_rewrite_complete:false}};
}
