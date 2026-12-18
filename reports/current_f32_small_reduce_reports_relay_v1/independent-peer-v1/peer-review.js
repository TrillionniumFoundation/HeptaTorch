function replayOwner69IndependentPeer(packet,input,fresh,official,log,capture,outputReadback,identity){
 const need=(v,m)=>{if(!v)throw Error("Owner69 independent peer: "+m);};
 const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
 const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 const files=Object.fromEntries(packet.files.map(r=>[r.path,r.content])),sources=input.complete_sources,all={...sources,...files},hostPath="tools/current_f32_small_reduce_reports_relay_host_v1/";
 need(packet.files.length===16&&Object.keys(sources).length===21,"complete16 producer/host and21 input populations");
 for(const row of packet.files)need(same(identity(row.content),row.identity),"whole package file "+row.path);
 for(const[n,raw]of Object.entries(sources)){need(same(identity(raw),input.complete_source_pins[n]),"whole input "+n);if(files[n]!==undefined)need(files[n]===raw,"package/input complete equality "+n);}
 need(fresh.ref==="ca5581945995d3474918eaf7966f487846bf275a"&&fresh.failures.length===0&&fresh.files.length===29&&same(fresh.files.map(r=>r.path).sort(),Object.keys(all).sort()),"all29 fresh complete published sources");
 for(const r of fresh.files)need(r.exact_all_bytes===true&&same(identity(all[r.path]),{bytes:r.bytes,sha256:r.sha256}),"every fresh whole source "+r.path);
 const source=new Function("return ("+files[hostPath+"source-review.js"]+");")()(sources,files[hostPath+"receive.js"],files[hostPath+"workflow-generator.js"],identity);
 need(same(source,packet.complete_author_review)&&same(source,JSON.parse(files[hostPath+"source-review.json"]))&&same(source.host_controls,JSON.parse(files[hostPath+"controls.json"])),"complete51-check source review and3/16 controls identical");
 const fields=[...files[hostPath+"original-qualifier.py"].match(/TENSOR_FIELDS = \(([\s\S]*?)\)\n/)[1].matchAll(/"([^"]+)"/g)].map(m=>m[1]);
 need(same(fields,JSON.parse(files[hostPath+"receive.js"].match(/const FIELDS=(\[[^\n]+\]);/)[1]))&&fields.length===14,"all14 original field names and order");
 for(const[k,v]of Object.entries(official))need(same(identity(v),capture.complete_resources["official-before/"+k+".json"].whole),"complete original official metadata "+k);
 need(same(identity(log),capture.complete_resources["complete-job.log"].whole),"entire actual job log");
 const host=new Function("return ("+files[hostPath+"receive.js"]+");")()(identity),admitted=host.admitSources(sources);
 const result=host.receive(admitted,{expected_head:capture.expected_head,complete_official:official,complete_job_log:log});
 need(result.report.actual_run===50251992202&&result.report.actual_job===154989346675&&result.report.actual_head===fresh.ref&&result.report.actual_run_conclusion==="success","exact actual completed relay");
 need(same(identity(JSON.stringify(result.report,null,2)+"\n"),capture.complete_strict_receipt.whole)&&same(identity(JSON.stringify(result.complete_original_tensor_differences,null,2)+"\n"),capture.complete_difference_report.whole),"entire actual strict receipt and full diagnosis equal original frozen bytes");
 need(same(Object.keys(result.complete_received_file_texts).sort(),Object.keys(capture.complete_files).sort())&&Object.keys(capture.complete_files).length===21,"all21 complete decoded file names");
 const outputs=[];let total=0,parts=0;
 need(outputReadback.failures.length===0&&outputReadback.parts.length===22,"all22 actual output parts freshly fetched");
 for(const[n,raw]of Object.entries(result.complete_received_file_texts)){
  const entry=capture.complete_files[n];need(same(identity(raw),entry.whole),"whole decoded output "+n);
  let byteOffset=0,stringOffset=0,joined="";
  for(let j=0;j<entry.parts.length;j++){
   const p=entry.parts[j];need(p.index===j&&p.byte_offset===byteOffset&&p.utf16_start===stringOffset&&p.utf16_end>p.utf16_start,"complete part coordinates "+n);
   const piece=raw.slice(p.utf16_start,p.utf16_end);need(same(identity(piece),p.identity),"whole decoded part "+n);
   const freshPart=outputReadback.parts.filter(q=>q.member===n&&q.index===j);
   need(freshPart.length===1&&freshPart[0].blob===p.git_blob&&same({bytes:freshPart[0].bytes,sha256:freshPart[0].sha256},p.identity)&&freshPart[0].entire_remote_bytes_equal_independent_log_decode===true,"full remote part equals independent complete decode "+n);
   joined+=piece;byteOffset+=p.identity.bytes;stringOffset=p.utf16_end;parts++;
  }
  need(joined===raw&&stringOffset===raw.length&&byteOffset===entry.whole.bytes,"all original UTF8 bytes and UTF16 intervals accounted "+n);
  total+=entry.whole.bytes;outputs.push({member:n,...entry.whole,parts:entry.parts.map(p=>({index:p.index,blob:p.git_blob,...p.identity}))});
 }
 need(parts===22&&total===4601913,"complete21-stream4601913-byte result");
 return{schema:"heptatorch.owner69.reports-relay.independent-actual-peer.v1",status:"PASS_COMPLETE_SOURCE_REVIEW_AND_ACTUAL21_STREAM_RECEIPT_ONLY",published_head:fresh.ref,whole_host:identity(files[hostPath+"receive.js"]),whole_input_sources:input.complete_source_pins,complete_fresh_source_readback:fresh,complete_source_review:source,complete_original_qualifier:identity(files[hostPath+"original-qualifier.py"]),complete_original_tensor_fields:fields,complete_strict_host_result:result.report,complete_actual_field_diagnosis:result.complete_original_tensor_differences,complete_decoded_file_identities:outputs,complete_remote_output_readback:outputReadback,complete_decoded_files:21,complete_decoded_bytes:total,complete_original_selected_files:10,complete_transport_proofs:10,complete_inventory_files:1,original_CPP_or_HIA_predicates_changed:false,actual_whole_ZIP_bytes_received_by_peer:false,all274_original_report_bytes_received_by_peer:false,full_Owner_CAS_received:false,peer_Python_executed:false,peer_native_or_Torch_reexecuted:false,production_files_or_refs_changed:false,original_numerical_failure_reclassified:false,public_qualification:"HOLD"};
}
